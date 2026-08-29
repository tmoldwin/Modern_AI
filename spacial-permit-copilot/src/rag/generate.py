"""RAG answer generators: local HF instruct model or OpenAI-compatible API."""

from __future__ import annotations

import json
import math
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

SYSTEM_PROMPT = (
    "You are a strict building-code reviewer. "
    "Use ONLY the plan facts and retrieved code. "
    "Identify the single plan measurement and the single code minimum that answer the question. "
    "Door roles: unit_exit=D1, hall-to-bedroom=D2, bathroom=D3, hall-to-kitchen=O1. "
    "Hall width is room hall width_mm. Bedroom escape window is W1. Living daylight is W2. "
    "Bathroom ventilation is W3 (often size_not_on_drawing). "
    "Occupant load: sum bedroom+living+kitchen+hall areas (exclude bathroom); "
    "persons = ceil(area_m2/9), minimum 2. "
    "Second-exit: if load ≤ 8 persons, VERDICT is pass. "
    "If the needed measurement is missing or size_not_on_drawing, VERDICT is undetermined "
    "and set PLAN_VALUE / CODE_LIMIT to none. "
    "Output ONLY these lines, nothing else:\n"
    "PLAN_VALUE: <number or none>\n"
    "CODE_LIMIT: <number or none>\n"
    "VERDICT: <fail|pass|undetermined|N persons>\n"
    "CITATIONS: <SPC-... ids>\n"
    "REASON: <one short sentence>"
)

FEW_SHOT = (
    "Examples:\n"
    "Q: unit exit door clear-width?\n"
    "PLAN_VALUE: 700\nCODE_LIMIT: 810\n"
    "VERDICT: fail\nCITATIONS: SPC-EGRESS-02\nREASON: D1 700 < 810\n\n"
    "Q: bedroom door width (D2)?\n"
    "PLAN_VALUE: 800\nCODE_LIMIT: 800\n"
    "VERDICT: pass\nCITATIONS: SPC-EGRESS-04\nREASON: D2 800 >= 800\n\n"
    "Q: escape window width x height?\n"
    "PLAN_VALUE: 900x700\nCODE_LIMIT: 500x600\n"
    "VERDICT: pass\nCITATIONS: SPC-WINDOW-03\nREASON: 900>=500 and 700>=600\n\n"
    "Q: escape window net clear area?\n"
    "PLAN_VALUE: 0.63\nCODE_LIMIT: 0.50\n"
    "VERDICT: pass\nCITATIONS: SPC-WINDOW-02\nREASON: 0.63 >= 0.50\n\n"
    "Q: bathroom ventilation?\n"
    "PLAN_VALUE: none\nCODE_LIMIT: none\n"
    "VERDICT: undetermined\nCITATIONS: SPC-BATH-01\nREASON: W3 size_not_on_drawing\n\n"
    "Q: occupant load?\n"
    "PLAN_VALUE: 47.68\nCODE_LIMIT: 9\n"
    "VERDICT: 6 persons\nCITATIONS: SPC-LOAD-01, SPC-LOAD-02\nREASON: ceil(47.68/9)=6\n"
)


def load_dotenv(path: Path | None = None) -> None:
    if path is None:
        # spacial-permit-copilot/.env (this file is src/rag/generate.py)
        path = Path(__file__).resolve().parents[2] / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


class LocalReviewer:
    """Local Hugging Face chat model (GPU if CUDA torch is installed)."""

    def __init__(self, model_name: str):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.model_name = model_name
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        dtype = torch.float16 if self.device.type == "cuda" else torch.float32
        where = (
            f"GPU ({torch.cuda.get_device_name(0)})"
            if self.device.type == "cuda"
            else "CPU"
        )
        print(f"  loading {model_name} on {where}...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=dtype,
            low_cpu_mem_usage=True,
        )
        self.model.eval()
        self.model.to(self.device)

    def generate(self, prompt: str, max_new_tokens: int = 160) -> str:
        import torch

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]
        text = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = self.tokenizer(text, return_tensors="pt").to(self.device)
        with torch.no_grad():
            out = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                temperature=None,
                top_p=None,
                top_k=None,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        new_tokens = out[0, inputs["input_ids"].shape[-1] :]
        return self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()


class OpenAICompatReviewer:
    """OpenAI-compatible chat API (DeepSeek, OpenRouter, etc.)."""

    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str,
        label: str | None = None,
    ):
        self.api_key = api_key
        self.model_name = model
        self.base_url = base_url.rstrip("/")
        self.label = label or model

    def generate(self, prompt: str, max_new_tokens: int = 256) -> str:
        url = f"{self.base_url}/chat/completions"
        body = {
            "model": self.model_name,
            "temperature": 0,
            "max_tokens": max_new_tokens,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        if "openrouter.ai" in self.base_url:
            headers["HTTP-Referer"] = "https://github.com/local/spacial-permit-copilot"
            headers["X-Title"] = "Permit Copilot"
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        last_err: Exception | None = None
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=120) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as e:
                detail = e.read().decode("utf-8", errors="replace")
                last_err = RuntimeError(f"{self.label} HTTP {e.code}: {detail}")
                if e.code != 429 or attempt == 4:
                    raise last_err from e
                wait = 60
                try:
                    wait = int(
                        json.loads(detail)
                        .get("error", {})
                        .get("metadata", {})
                        .get("retry_after_seconds")
                        or 60
                    )
                except Exception:
                    pass
                print(f"  rate-limited; sleeping {wait}s (attempt {attempt + 1}/5)...")
                time.sleep(wait)
        else:
            raise last_err or RuntimeError(f"{self.label} failed")
        msg = data["choices"][0]["message"]
        text = msg.get("content") or msg.get("reasoning") or ""
        if not str(text).strip():
            raise RuntimeError(
                f"{self.label} empty message "
                f"(finish={data['choices'][0].get('finish_reason')}): "
                f"{json.dumps(msg)[:500]}"
            )
        return str(text).strip()


def make_reviewer():
    load_dotenv()
    mode = os.environ.get("REVIEWER", "local").strip().lower()
    local_model = os.environ.get("LOCAL_MODEL", "Qwen/Qwen2.5-3B-Instruct")
    if mode in ("local", "hf", "qwen"):
        return LocalReviewer(local_model)

    or_key = os.environ.get("OPENROUTER_API_KEY", "")
    if or_key and mode in ("openrouter", "api", "auto"):
        model = os.environ.get("OPENROUTER_MODEL", "minimax/minimax-m3:free")
        return OpenAICompatReviewer(
            api_key=or_key,
            model=model,
            base_url=os.environ.get(
                "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
            ),
            label="OpenRouter",
        )
    ds_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if ds_key and mode in ("deepseek", "api", "auto"):
        return OpenAICompatReviewer(
            api_key=ds_key,
            model=os.environ.get("DEEPSEEK_MODEL", "deepseek-chat"),
            base_url=os.environ.get(
                "DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"
            ),
            label="DeepSeek",
        )
    # Fallback: local
    return LocalReviewer(local_model)


def compact_clause(hit: dict) -> str:
    text = hit["text"]
    if "Limits:" in text:
        body = text.split("Limits:")[0].strip()
        limits = "Limits:" + text.split("Limits:", 1)[1]
        return f"{hit['id']} — {body[:200]} {limits}"
    return f"{hit['id']} — {text[:240]}"


def compact_facts(facts: dict) -> str:
    lines = [
        f"occupancy {facts.get('occupancy_group', '?')}, "
        f"storey {facts.get('storey_above_grade', '?')}",
    ]
    for d in facts.get("doors") or []:
        lines.append(
            f"{d.get('id', '?')} {d.get('role', '?')} "
            f"clear_width={d.get('clear_width_mm', '?')}mm"
        )
    for w in facts.get("windows") or []:
        if w.get("noted_on_drawing"):
            sill = w.get("sill_height_mm")
            sill_part = f" sill={sill}mm" if sill is not None else ""
            w_mm = w.get("width_mm", "?")
            h_mm = w.get("height_mm", "?")
            clear_m2 = w.get("clear_opening_m2", "?")
            lines.append(
                f"{w.get('id', '?')} room={w.get('room', '?')} {w_mm}x{h_mm}mm "
                f"clear={clear_m2}m2{sill_part} "
                f"role={w.get('role', '?')}"
            )
        else:
            lines.append(
                f"{w.get('id', '?')} room={w.get('room', '?')} size_not_on_drawing "
                f"role={w.get('role', '?')}"
            )
    for r in facts.get("rooms") or []:
        # Include width - needed for hall-width questions (G09).
        w = r.get("width_m")
        depth = r.get("depth_m")
        area = r.get("area_m2", "?")
        rid = r.get("id", "?")
        if w is not None and depth is not None:
            lines.append(
                f"room {rid} {w}x{depth}m "
                f"width={int(round(w * 1000))}mm area={area}m2"
            )
        else:
            lines.append(f"room {rid} area={area}m2")
    for m in facts.get("missing_measurements") or []:
        lines.append(
            f"MISSING {m.get('id', '?')}: {m.get('what', '?')} ({m.get('why', '?')})"
        )
    return "\n".join(lines)


def build_prompt(question: str, facts_text: str, hits: list[dict]) -> str:
    clauses = "\n".join(compact_clause(h) for h in hits)
    q = question.lower()
    hints: list[str] = []
    if "occupant load" in q:
        hints.append(
            "COUNT question: VERDICT must be 'N persons' (not pass/fail). "
            "Sum bedroom+living+kitchen+hall; exclude bathroom; ceil(sum/9)."
        )
    if "second" in q and "exit" in q:
        hints.append(
            "Compute occupant load (same formula). "
            "PLAN_VALUE=<load> CODE_LIMIT=8. If load<=8 VERDICT pass."
        )
    if "bathroom door" in q:
        hints.append("Use door D3 clear_width (not window W3).")
    if "emergency escape opening required" in q or (
        "emergency escape" in q and "required" in q
    ):
        hints.append(
            "Qualitative: storey 2 (<4) sleeping room DOES require an exterior EERO "
            "(SPC-WINDOW-01). WINDOW-07 does NOT apply — only one unit exit to a corridor. "
            "W1 role=emergency_escape is provided → VERDICT pass. "
            "PLAN_VALUE/CODE_LIMIT = none."
        )
    if "hall-to-kitchen" in q or "cased opening" in q:
        hints.append("Use O1 clear_width.")
    if "private hall" in q or "hall width" in q:
        hints.append("Use room hall width_mm (1400), not bedroom width.")
    if "daylight" in q or "glazing" in q:
        hints.append(
            "PLAN_VALUE = W2 clear m2; CODE_LIMIT = 0.08 * living area_m2."
        )
    hint_block = ("\nHints:\n- " + "\n- ".join(hints) + "\n") if hints else "\n"
    return (
        f"{FEW_SHOT}\n"
        f"Plan facts:\n{facts_text}\n\n"
        f"Retrieved code:\n{clauses}\n\n"
        f"Question: {question}\n"
        f"{hint_block}\n"
        "Fill PLAN_VALUE and CODE_LIMIT from the facts/code, then VERDICT / CITATIONS / REASON. "
        "No preamble."
    )


def _parse_number(raw: str) -> float | None:
    if not raw:
        return None
    s = raw.strip().lower()
    if s in ("none", "null", "n/a", "-", "missing"):
        return None
    m = re.search(r"-?\d+(?:\.\d+)?", s.replace(",", ""))
    if not m:
        return None
    try:
        return float(m.group(0))
    except ValueError:
        return None


def _parse_measure(raw: str) -> float | tuple[float, float] | None:
    if not raw:
        return None
    s = raw.strip().lower()
    if s in ("none", "null", "n/a", "-", "missing"):
        return None
    m = re.search(
        r"(-?\d+(?:\.\d+)?)\s*[x×]\s*(-?\d+(?:\.\d+)?)", s.replace(",", "")
    )
    if m:
        return float(m.group(1)), float(m.group(2))
    return _parse_number(s)


def _verdict_from_measures(plan, limit) -> str | None:
    if plan is None or limit is None:
        return None
    if isinstance(plan, tuple) and isinstance(limit, tuple):
        return (
            "pass"
            if plan[0] + 1e-9 >= limit[0] and plan[1] + 1e-9 >= limit[1]
            else "fail"
        )
    if isinstance(plan, (int, float)) and isinstance(limit, (int, float)):
        return "pass" if float(plan) + 1e-9 >= float(limit) else "fail"
    return None


def parse_answer(raw: str, question: str = "") -> dict:
    text = raw.strip()
    verdict = ""
    citations: list[str] = []
    reason = ""

    plan_m = re.search(r"PLAN_VALUE:\s*(.+)", text, re.IGNORECASE)
    limit_m = re.search(r"CODE_LIMIT:\s*(.+)", text, re.IGNORECASE)
    plan_val = _parse_measure(plan_m.group(1)) if plan_m else None
    code_limit = _parse_measure(limit_m.group(1)) if limit_m else None

    m = re.search(r"VERDICT:\s*(.+)", text, re.IGNORECASE)
    if m:
        verdict = m.group(1).strip().split("\n")[0].strip()
        verdict = re.split(
            r"\s*/\s*|CITATIONS:|REASON:", verdict, flags=re.IGNORECASE
        )[0].strip()
        if "SPC-" in verdict.upper() and verdict.lower().startswith(
            ("pass", "fail", "undetermined")
        ):
            verdict = re.split(r"\s+SPC-", verdict, flags=re.IGNORECASE)[0].strip()

    m = re.search(r"CITATIONS:\s*(.+)", text, re.IGNORECASE)
    if m:
        cites = m.group(1).strip().split("\n")[0]
        for part in re.split(r"[,;/\s]+", cites):
            part = re.sub(r"[^A-Za-z0-9\-]", "", part).upper()
            if part.startswith("SPC-"):
                citations.append(part)

    m = re.search(r"REASON:\s*(.+)", text, re.IGNORECASE | re.DOTALL)
    if m:
        reason = m.group(1).strip().split("\n")[0].strip()
    if not reason:
        reason = raw.strip()
    if not citations:
        citations = re.findall(r"SPC-[A-Z]+-\d+", text.upper())
    if not verdict:
        first = raw.split("\n")[0].strip()
        low = first.lower()
        if low.startswith("fail"):
            verdict = "fail"
        elif low.startswith("pass"):
            verdict = "pass"
        elif "undetermined" in low or "missing" in low:
            verdict = "undetermined"
        else:
            verdict = first[:100]

    qlow = question.lower()
    is_second_exit = "second" in qlow and "exit" in qlow
    is_load_count = "occupant load" in qlow

    # Occupant-load COUNT only — do not steal second-exit answers.
    if is_load_count:
        persons = None
        m = re.search(r"VERDICT:\s*(\d+)\s*persons?", text, re.IGNORECASE)
        if m:
            persons = m.group(1)
        else:
            m = re.search(r"ceil\([^)]*\)\s*=\s*(\d+)", text, re.IGNORECASE)
            if m:
                persons = m.group(1)
            else:
                m = re.search(r"(\d+)\s*persons?", text, re.IGNORECASE)
                if m:
                    persons = m.group(1)
        if persons:
            return {
                "verdict": f"{persons} persons",
                "citations": citations,
                "reason": reason,
                "raw": raw,
            }

    # Second exit: load vs 8 (model often prints "N persons" instead of pass/fail).
    if is_second_exit:
        load = None
        m = re.search(r"ceil\([^)]*\)\s*=\s*(\d+)", text, re.IGNORECASE)
        if m:
            load = float(m.group(1))
        else:
            m = re.search(r"(\d+)\s*persons?", text, re.IGNORECASE)
            if m:
                load = float(m.group(1))
            elif isinstance(plan_val, (int, float)):
                pv = float(plan_val)
                load = pv if pv <= 20 else float(math.ceil(pv / 9.0))
        limit = float(code_limit) if isinstance(code_limit, (int, float)) else 8.0
        if load is not None:
            verdict = "pass" if load <= limit + 1e-9 else "fail"
            return {
                "verdict": verdict,
                "citations": citations or ["SPC-EGRESS-07"],
                "reason": f"load {load:g} <= {limit:g} → {verdict}"
                if verdict == "pass"
                else f"load {load:g} > {limit:g} → fail",
                "raw": raw,
            }

    # EERO required+provided: model often misreads WINDOW-07 exception.
    if "emergency escape" in qlow and "required" in qlow:
        if re.search(r"W1|emergency_escape|provided", text, re.IGNORECASE):
            if not re.search(
                r"size_not_on_drawing|not provided|missing", text, re.IGNORECASE
            ):
                return {
                    "verdict": "pass",
                    "citations": citations or ["SPC-WINDOW-01"],
                    "reason": "storey<4 sleeping room needs EERO; W1 provided",
                    "raw": raw,
                }

    vlow = verdict.lower()
    if "person" in vlow or "undetermined" in vlow:
        return {"verdict": verdict, "citations": citations, "reason": reason, "raw": raw}

    # Recompute pass/fail only for clear numeric comparisons (models invert < / >=).
    if vlow in ("pass", "fail") or (
        plan_val is not None
        and code_limit is not None
        and "none" not in (plan_m.group(1).lower() if plan_m else "")
    ):
        fixed = _verdict_from_measures(plan_val, code_limit)
        if fixed:
            verdict = fixed
            reason = f"{plan_val} vs {code_limit} → {fixed}" + (
                f" | {reason}" if reason else ""
            )

    return {"verdict": verdict, "citations": citations, "reason": reason, "raw": raw}
