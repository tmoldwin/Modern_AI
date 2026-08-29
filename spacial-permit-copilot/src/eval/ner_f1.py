"""Entity-level F1 for AEC NER on golden captions.

    python src/eval/ner_f1.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import GOLDEN_PATH, NER_F1_JSON_PATH, NER_F1_MD_PATH, NER_MODEL_DIR
from src.finetune.data import build_eval_from_golden
from src.finetune.predict import AecNer


def _norm(s: str) -> str:
    text = (
        s.lower()
        .replace("m²", "m2")
        .replace("²", "2")
        .replace("×", "x")
        .replace(" x ", " x ")
    )
    return " ".join(text.split())


def match_entities(pred: list[dict], gold: list[dict]) -> tuple[int, int, int]:
    """Same label + normalized text. Duplicate mentions of one fact count once."""
    gold_set = {(_norm(g["text"]), g["label"]) for g in gold}
    pred_set = {(_norm(p["text"]), p["label"]) for p in pred}
    tp = len(gold_set & pred_set)
    fp = len(pred_set - gold_set)
    fn = len(gold_set - pred_set)
    return tp, fp, fn


def f1(tp: int, fp: int, fn: int) -> float:
    if tp == 0:
        return 0.0
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    if prec + rec == 0:
        return 0.0
    return 2 * prec * rec / (prec + rec)


def main() -> None:
    if not NER_MODEL_DIR.exists():
        raise SystemExit(f"No model at {NER_MODEL_DIR}. Run: python src/finetune/train_ner.py")

    eval_ex = build_eval_from_golden(GOLDEN_PATH)
    ner = AecNer(NER_MODEL_DIR)
    rows = []
    tp = fp = fn = 0
    for ex in eval_ex:
        pred = ner.predict(ex["text"])
        gold = ex.get("gold_spans") or []
        t, f_p, f_n = match_entities(pred, gold)
        tp += t
        fp += f_p
        fn += f_n
        rows.append(
            {
                "id": ex.get("id"),
                "text": ex["text"],
                "expected": ex.get("gold_spans") or [],
                "pred": pred,
                "tp": t,
                "fp": f_p,
                "fn": f_n,
            }
        )

    score = f1(tp, fp, fn)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0

    lines = [
        "# NER F1 (Unit A reference captions)",
        "",
        f"**Model:** `{NER_MODEL_DIR.name}` (DistilBERT token classification).",
        f"**Entity micro-F1:** {score:.3f} (P={prec:.3f}, R={rec:.3f}; tp={tp} fp={fp} fn={fn}).",
        "",
        "Reference entities come from `golden.json` → `extract_spans` (text NER, not the PNG).",
        "See `ner_eval_panel.md` for vocabulary and full token tables.",
        "",
    ]
    for r in rows:
        mark = "OK" if r["fn"] == 0 and r["fp"] == 0 else "MISS"
        lines += [
            f"## {r['id']} — {mark}",
            "",
            f"**Text:** {r['text']}",
            "",
            f"**Expected:** {r['expected']}",
            "",
            f"**Predicted:** {r['pred']}",
            "",
        ]

    NER_F1_MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    NER_F1_JSON_PATH.write_text(
        json.dumps(
            {"f1": score, "precision": prec, "recall": rec, "tp": tp, "fp": fp, "fn": fn, "items": rows},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Entity micro-F1: {score:.3f} (P={prec:.3f} R={rec:.3f})")
    print(f"Wrote {NER_F1_MD_PATH}")


if __name__ == "__main__":
    main()
