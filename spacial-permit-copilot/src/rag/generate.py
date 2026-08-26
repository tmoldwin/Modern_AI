"""Local instruct model for RAG answers. No API key."""

from __future__ import annotations

import re

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

GEN_MODEL = "Qwen/Qwen2.5-0.5B-Instruct"


class LocalReviewer:
    def __init__(self, model_name: str = GEN_MODEL):
        self.model_name = model_name
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name)
        self.model.eval()
        self.device = torch.device("cpu")
        self.model.to(self.device)

    def generate(self, prompt: str, max_new_tokens: int = 128) -> str:
        messages = [
            {
                "role": "system",
                "content": (
                    "You review building plans against code. "
                    "Compare the plan measurement to the code limit. "
                    "If plan value < required minimum, VERDICT is fail. "
                    "If equal or greater, VERDICT is pass. "
                    "If the needed measurement is missing or 'size_not_on_drawing', VERDICT is undetermined. "
                    "For occupant-load questions, compute the number of persons. "
                    "Output exactly three lines starting with VERDICT: CITATIONS: REASON:"
                ),
            },
            {"role": "user", "content": prompt},
        ]
        text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
        tokens = self.tokenizer(text, return_tensors="pt")
        tokens = {k: v.to(self.device) for k, v in tokens.items()}
        input_len = tokens["input_ids"].shape[1]
        with torch.no_grad():
            out = self.model.generate(
                **tokens,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                temperature=None,
                top_p=None,
                top_k=None,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        new_tokens = out[0][input_len:]
        return self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()


# Keep old name so review.py imports still work if needed.
FlanReviewer = LocalReviewer


def compact_clause(hit: dict) -> str:
    text = hit["text"]
    if "Limits:" in text:
        body = text.split("Limits:")[0].strip()
        limits = "Limits:" + text.split("Limits:", 1)[1]
        return f"{hit['id']} — {body[:200]} {limits}"
    return f"{hit['id']} — {text[:240]}"


def compact_facts(facts: dict) -> str:
    lines = [
        f"occupancy {facts['occupancy_group']}, storey {facts['storey_above_grade']}",
    ]
    for d in facts["doors"]:
        lines.append(f"{d['id']} {d['role']} clear_width={d['clear_width_mm']}mm")
    for w in facts["windows"]:
        if w.get("noted_on_drawing"):
            lines.append(
                f"{w['id']} room={w['room']} {w['width_mm']}x{w['height_mm']}mm "
                f"clear={w['clear_opening_m2']}m2 sill={w['sill_height_mm']}mm role={w['role']}"
            )
        else:
            lines.append(f"{w['id']} room={w['room']} size_not_on_drawing role={w['role']}")
    for r in facts["rooms"]:
        lines.append(f"room {r['id']} area={r['area_m2']}m2")
    return "\n".join(lines)


def build_prompt(question: str, facts_text: str, hits: list[dict]) -> str:
    clauses = "\n".join(compact_clause(h) for h in hits)
    return (
        f"Plan facts:\n{facts_text}\n\n"
        f"Retrieved code:\n{clauses}\n\n"
        f"Question: {question}\n\n"
        "Think: which fact number matters, which code limit applies, compare them.\n"
        "Then output exactly:\n"
        "VERDICT: <fail|pass|undetermined|N persons>\n"
        "CITATIONS: <SPC-... ids>\n"
        "REASON: <one sentence naming the numbers you compared>"
    )


def parse_answer(raw: str) -> dict:
    text = raw.strip()
    verdict = ""
    citations: list[str] = []
    reason = ""

    m = re.search(r"VERDICT:\s*(.+)", text, re.IGNORECASE)
    if m:
        verdict = m.group(1).strip().split("\n")[0].strip()
        # Keep only the first token-ish verdict word/phrase
        verdict = re.split(r"\s*/\s*|CITATIONS:|REASON:", verdict, flags=re.IGNORECASE)[0].strip()
        # Strip trailing citation junk glued onto verdict
        if "SPC-" in verdict.upper() and not verdict.lower().startswith(("pass", "fail", "undetermined")):
            pass
        elif "SPC-" in verdict.upper():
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
        # first line heuristic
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

    return {"verdict": verdict, "citations": citations, "reason": reason, "raw": raw}
