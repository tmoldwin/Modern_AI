"""Full NER eval panel: expected vs predicted, token tables, per-item writeup.

    python src/eval/ner_panel.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import (
    GOLDEN_PATH,
    NER_F1_JSON_PATH,
    NER_MODEL_DIR,
    NER_PANEL_JSON_PATH,
    NER_PANEL_MD_PATH,
    NER_TRAIN_JSON_PATH,
)
from src.eval.ner_f1 import f1, match_entities
from src.finetune.data import build_eval_from_golden
from src.finetune.labels import ENTITY_TYPES, LABELS
from src.finetune.predict import AecNer

GLOSSARY = """
## Vocabulary (read this first)

| Term | Meaning |
| --- | --- |
| **Test set file** | `data/eval/golden.json` — the filename is legacy; it holds the 12 reference questions, pass/fail answers, and entity spans we score against. |
| **Reference answer** | What we **know is correct** because a human wrote it in the test set. Same idea as an answer key. |
| **Expected** | Same as reference — the tags/entities the model **should** produce. |
| **Predicted** | What the **model actually** tagged. |
| **CORRECT** | Every expected entity matched; no extra junk. |
| **PARTIAL** | Some expected entities matched; some missed or extra. |
| **WRONG** | No expected entity matched correctly. |
| **Test set** | 12 questions (G01–G12) with reference pass/fail answers and reference entity spans. |
| **Eval sentence** | Short plan-notes text we feed the NER model. It lists the reference spans only — not the question. |
| **TP / FP / FN** | True positive / false positive / false negative **entity** counts (not tokens). |
""".strip()


def _entity_table(entities: list[dict], header: str) -> list[str]:
    if not entities:
        return [f"*{header}: (none)*", ""]
    lines = [
        f"**{header}**",
        "",
        "| text | label | entity_id |",
        "| --- | --- | --- |",
    ]
    for e in entities:
        eid = e.get("entity_id", "—")
        lines.append(f"| `{e['text']}` | `{e['label']}` | `{eid}` |")
    lines.append("")
    return lines


def _token_table(
    tokens: list[str], expected_tags: list[str], predicted_tags: list[str]
) -> list[str]:
    lines = [
        "**Token-by-token (word level)**",
        "",
        "DistilBERT sees **subwords** internally; we show **one tag per word** "
        "(first subword wins). `O` = not an entity.",
        "",
        "| # | word | expected tag | predicted tag | tag match? |",
        "| ---: | --- | --- | --- | --- |",
    ]
    n = min(len(tokens), len(expected_tags), len(predicted_tags))
    for i in range(n):
        exp, pred = expected_tags[i], predicted_tags[i]
        ok = "yes" if exp == pred else "**no**"
        lines.append(f"| {i} | `{tokens[i]}` | `{exp}` | `{pred}` | {ok} |")
    lines.append("")
    return lines


def _verdict(tp: int, fp: int, fn: int) -> str:
    if fn == 0 and fp == 0:
        return "CORRECT"
    if tp > 0:
        return "PARTIAL"
    return "WRONG"


def write_panel() -> dict:
    if not NER_MODEL_DIR.exists():
        raise SystemExit(f"No model at {NER_MODEL_DIR}. Run: python src/finetune/train_ner.py")

    test_set = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    ref_by_id = {item["id"]: item for item in test_set["items"]}
    eval_ex = build_eval_from_golden(GOLDEN_PATH)
    train_preview = (
        json.loads(NER_TRAIN_JSON_PATH.read_text(encoding="utf-8"))
        if NER_TRAIN_JSON_PATH.exists()
        else {}
    )

    ner = AecNer(NER_MODEL_DIR)
    rows = []
    tp = fp = fn = 0

    for ex in eval_ex:
        gid = ex["id"]
        ref_item = ref_by_id[gid]
        tokens = ex["tokens"]
        expected_tags = ex["ner_tags"]
        _, predicted_tags = ner.predict_word_tags(ex["text"])
        if len(predicted_tags) < len(tokens):
            predicted_tags = predicted_tags + ["O"] * (len(tokens) - len(predicted_tags))
        predicted_tags = predicted_tags[: len(tokens)]

        expected_ent = ex.get("gold_spans") or []
        predicted_ent = ner.predict(ex["text"])
        t, f_p, f_n = match_entities(predicted_ent, expected_ent)
        tp += t
        fp += f_p
        fn += f_n

        token_ok = sum(1 for e, p in zip(expected_tags, predicted_tags) if e == p)
        token_total = len(expected_tags)

        rows.append(
            {
                "id": gid,
                "question": ref_item["question"],
                "reference_verdict": ref_item["verdict"],
                "eval_sentence": ex["text"],
                "tokens": tokens,
                "expected_tags": expected_tags,
                "predicted_tags": predicted_tags,
                "expected_entities": expected_ent,
                "predicted_entities": predicted_ent,
                "entity_tp": t,
                "entity_fp": f_p,
                "entity_fn": f_n,
                "entity_verdict": _verdict(t, f_p, f_n),
                "token_accuracy": token_ok / token_total if token_total else 0.0,
                "token_ok": token_ok,
                "token_total": token_total,
            }
        )

    score = f1(tp, fp, fn)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    n_correct = sum(1 for r in rows if r["entity_verdict"] == "CORRECT")
    n_partial = sum(1 for r in rows if r["entity_verdict"] == "PARTIAL")
    n_wrong = sum(1 for r in rows if r["entity_verdict"] == "WRONG")

    lines = [
        "# NER eval panel — Block 2 (Unit A)",
        "",
        "Full writeup for **named-entity recognition**: what we tag, how token labels "
        "work, and all 12 test-set items with **reference (expected) vs predicted** entities.",
        "",
        GLOSSARY,
        "",
        "---",
        "",
        "## What this stage does",
        "",
        "NER reads **text about the plan** (not the PNG). It marks spans like "
        "`700 mm` → `EGRESS_WIDTH`, `bedroom` → `ROOM_TYPE`.",
        "",
        "Downstream, those entities feed the agent/RAG. Today we still load "
        "`unit_a_facts.json` directly; NER is the specialist extractor we are "
        "training to replace hand-entered facts.",
        "",
        "## Is it token-by-token?",
        "",
        "**Yes — at the word level, with BIO tags.**",
        "",
        "| Piece | What it means |",
        "| --- | --- |",
        "| **Word** | Split on spaces: `700`, `mm`, `bedroom` |",
        "| **B-*** | **B**eginning of an entity span |",
        "| **I-*** | **I**nside the same span |",
        "| **O** | **O**utside any entity |",
        "",
        "Example: `700 mm` as egress width → `700` = `B-EGRESS_WIDTH`, `mm` = `I-EGRESS_WIDTH`.",
        "",
        "**Under the hood:** DistilBERT tokenizes into **subwords**. The model predicts a "
        "label per subword; we take the **first subword** of each word as the word tag.",
        "",
        f"**Model:** `distilbert-base-uncased` fine-tuned → `{NER_MODEL_DIR}`",
        f"**Train:** {train_preview.get('n_train', '?')} synthetic sentences (`data/eval/ner_train_preview.json`)",
        f"**Eval:** {len(eval_ex)} plan-notes captions from `data/eval/golden.json` (`extract_spans`). "
        "The question is scored separately in RAG; it is not NER input.",
        "",
        "## Entity labels",
        "",
        "| Label | Meaning | Example span |",
        "| --- | --- | --- |",
    ]
    label_examples = {
        "EGRESS_WIDTH": "700 mm, 1.40 m",
        "WINDOW": "0.63 m2, 900 x 700 mm",
        "ROOM_TYPE": "bedroom, hall",
        "OCCUPANCY": "R-2, storey 2",
        "OCCUPANCY_LOAD": "19.68 m2, 6 persons",
        "FIRE_RATING": "60 min",
    }
    for lab in ENTITY_TYPES:
        lines.append(f"| `{lab}` | AEC entity type | `{label_examples.get(lab, '')}` |")
    lines += [
        "",
        f"Full BIO label set ({len(LABELS)} tags): `{', '.join(LABELS[:5])}` …",
        "",
        "## Scoring",
        "",
        "We score **entities**, not individual tokens:",
        "",
        "- An entity counts as correct only if **text + label** both match the reference "
        "(after normalizing m²→m2, spacing).",
        "- **Precision** = correct predictions ÷ all predictions",
        "- **Recall** = correct predictions ÷ all reference entities",
        "- **F1** = harmonic mean of precision and recall",
        "",
        "Token accuracy per sentence is shown for debugging but is **not** the headline metric.",
        "",
        "---",
        "",
        "## Summary (all 12 test items)",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Entity micro-F1 | **{score:.3f}** |",
        f"| Precision | {prec:.3f} |",
        f"| Recall | {rec:.3f} |",
        f"| TP / FP / FN (entities) | {tp} / {fp} / {fn} |",
        f"| Items CORRECT / PARTIAL / WRONG | {n_correct} / {n_partial} / {n_wrong} |",
        "",
        "| ID | Verdict | Expected entities | Predicted entities | TP FP FN | Token acc |",
        "| --- | --- | ---: | ---: | --- | --- |",
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | **{r['entity_verdict']}** | {len(r['expected_entities'])} | "
            f"{len(r['predicted_entities'])} | {r['entity_tp']} {r['entity_fp']} {r['entity_fn']} | "
            f"{r['token_ok']}/{r['token_total']} ({r['token_accuracy']:.0%}) |"
        )

    lines += ["", "---", "", "## Per-item detail", ""]

    for r in rows:
        lines += [
            f"### {r['id']} — {r['entity_verdict']}",
            "",
            f"**Reference compliance answer** (pass/fail for this question, context only): `{r['reference_verdict']}`",
            "",
            f"**Question:** {r['question']}",
            "",
            "**Eval sentence** (plan notes only; question is not tagged):",
            "",
            f"> {r['eval_sentence']}",
            "",
        ]
        lines += _entity_table(
            [{**e, "entity_id": e.get("entity_id", "—")} for e in r["expected_entities"]],
            "Expected entities (reference / answer key)",
        )
        lines += _entity_table(r["predicted_entities"], "Predicted entities (model output)")
        lines += _token_table(r["tokens"], r["expected_tags"], r["predicted_tags"])

        expected_keys = [(e["text"], e["label"]) for e in r["expected_entities"]]
        predicted_keys = [(e["text"], e["label"]) for e in r["predicted_entities"]]
        matched = []
        expected_left = list(expected_keys)
        for p in predicted_keys:
            if p in expected_left:
                matched.append(p)
                expected_left.remove(p)
        missed = expected_left
        extra = [p for p in predicted_keys if p not in matched]

        lines += ["**Entity match breakdown**", ""]
        if matched:
            lines.append("- Matched reference: " + ", ".join(f"`{t}`/{l}" for t, l in matched))
        else:
            lines.append("- Matched reference: (none)")
        if missed:
            lines.append("- Missed reference: " + ", ".join(f"`{t}`/{l}" for t, l in missed))
        if extra:
            lines.append("- Extra (not in reference): " + ", ".join(f"`{t}`/{l}" for t, l in extra))
        lines += ["", "---", ""]

    lines += [
        "## Common failure modes (this run)",
        "",
        "| Pattern | Example |",
        "| --- | --- |",
        "| Span drops the unit | G02: `0.63 m2` predicted as `0.63` only |",
        "",
        "## Files",
        "",
        "| File | Purpose |",
        "| --- | --- |",
        "| `data/eval/golden.json` | Reference test set: questions, verdicts, `extract_spans` |",
        "| `data/eval/ner_train_preview.json` | Synthetic train sentences + tags |",
        "| `ner_model/` | Fine-tuned DistilBERT weights |",
        "| `data/eval/ner_eval_panel.md` | This document |",
        "| `data/eval/ner_f1_results.json` | Machine-readable scores |",
        "",
        "## Commands",
        "",
        "```powershell",
        "python spacial-permit-copilot\\src\\finetune\\train_ner.py",
        "python spacial-permit-copilot\\src\\eval\\ner_panel.py",
        "python spacial-permit-copilot\\src\\eval\\ner_f1.py",
        "```",
        "",
    ]

    payload = {
        "f1": score,
        "precision": prec,
        "recall": rec,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "n_correct": n_correct,
        "n_partial": n_partial,
        "n_wrong": n_wrong,
        "items": rows,
    }
    NER_PANEL_MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    NER_PANEL_JSON_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    NER_F1_JSON_PATH.write_text(
        json.dumps(
            {
                "f1": score,
                "precision": prec,
                "recall": rec,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "items": [
                    {
                        "id": r["id"],
                        "text": r["eval_sentence"],
                        "expected": r["expected_entities"],
                        "predicted": r["predicted_entities"],
                        "tp": r["entity_tp"],
                        "fp": r["entity_fp"],
                        "fn": r["entity_fn"],
                    }
                    for r in rows
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return payload


def main() -> None:
    payload = write_panel()
    print(
        f"Entity micro-F1: {payload['f1']:.3f} "
        f"({payload['n_correct']} correct, {payload['n_partial']} partial, "
        f"{payload['n_wrong']} wrong)"
    )
    print(f"Wrote {NER_PANEL_MD_PATH}")


if __name__ == "__main__":
    main()
