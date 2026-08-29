"""Entity-level F1 for AEC NER: held-out set + Unit A fixture.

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
from src.finetune.data import build_eval_from_golden, build_heldout_eval_examples
from src.finetune.labels import ENTITY_TYPES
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


def per_label_counts(rows: list[dict]) -> dict[str, dict]:
    stats: dict[str, dict] = {
        lab: {"tp": 0, "fp": 0, "fn": 0} for lab in ENTITY_TYPES
    }
    for r in rows:
        exp = {(_norm(e["text"]), e["label"]) for e in r["expected"]}
        pred = {(_norm(e["text"]), e["label"]) for e in r["predicted"]}
        for lab in ENTITY_TYPES:
            e_lab = {t for t, l in exp if l == lab}
            p_lab = {t for t, l in pred if l == lab}
            stats[lab]["tp"] += len(e_lab & p_lab)
            stats[lab]["fp"] += len(p_lab - e_lab)
            stats[lab]["fn"] += len(e_lab - p_lab)
    out = {}
    for lab, c in stats.items():
        out[lab] = {
            **c,
            "precision": c["tp"] / (c["tp"] + c["fp"]) if (c["tp"] + c["fp"]) else 0.0,
            "recall": c["tp"] / (c["tp"] + c["fn"]) if (c["tp"] + c["fn"]) else 0.0,
            "f1": f1(c["tp"], c["fp"], c["fn"]),
        }
    return out


def _word_type(tag: str) -> str:
    if tag.startswith("B-") or tag.startswith("I-"):
        return tag[2:]
    return "O"


def word_confusion(ner: AecNer, examples: list[dict]) -> dict:
    """Word-level confusion: expected type vs predicted type (B-/I- collapsed)."""
    labels = ["O", *ENTITY_TYPES]
    idx = {lab: i for i, lab in enumerate(labels)}
    n = len(labels)
    matrix = [[0] * n for _ in range(n)]
    for ex in examples:
        expected = ex.get("ner_tags") or []
        _, predicted = ner.predict_word_tags(ex["text"])
        m = min(len(expected), len(predicted))
        for i in range(m):
            er = idx.get(_word_type(expected[i]))
            pr = idx.get(_word_type(predicted[i]))
            if er is None or pr is None:
                continue
            matrix[er][pr] += 1
    return {"labels": labels, "matrix": matrix}


def score_examples(ner: AecNer, examples: list[dict]) -> dict:
    rows = []
    tp = fp = fn = 0
    n_correct = n_partial = n_wrong = 0
    for ex in examples:
        pred = ner.predict(ex["text"])
        expected = ex.get("gold_spans") or []
        t, f_p, f_n = match_entities(pred, expected)
        tp += t
        fp += f_p
        fn += f_n
        if f_n == 0 and f_p == 0:
            verdict = "CORRECT"
            n_correct += 1
        elif t > 0:
            verdict = "PARTIAL"
            n_partial += 1
        else:
            verdict = "WRONG"
            n_wrong += 1
        rows.append(
            {
                "id": ex.get("id"),
                "text": ex["text"],
                "expected": expected,
                "predicted": pred,
                "tp": t,
                "fp": f_p,
                "fn": f_n,
                "verdict": verdict,
            }
        )
    return {
        "f1": f1(tp, fp, fn),
        "precision": tp / (tp + fp) if (tp + fp) else 0.0,
        "recall": tp / (tp + fn) if (tp + fn) else 0.0,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "n": len(rows),
        "n_correct": n_correct,
        "n_partial": n_partial,
        "n_wrong": n_wrong,
        "per_label": per_label_counts(rows),
        "items": rows,
    }


def _md_split(name: str, split: dict) -> list[str]:
    lines = [
        f"## {name}",
        "",
        f"**Sentences:** {split['n']}. "
        f"**Entity micro-F1:** {split['f1']:.3f} "
        f"(P={split['precision']:.3f}, R={split['recall']:.3f}; "
        f"tp={split['tp']} fp={split['fp']} fn={split['fn']}).",
        f"**Items:** {split['n_correct']} correct / {split['n_partial']} partial / {split['n_wrong']} wrong.",
        "",
        "| Label | P | R | F1 | TP FP FN |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for lab, c in split["per_label"].items():
        lines.append(
            f"| `{lab}` | {c['precision']:.2f} | {c['recall']:.2f} | {c['f1']:.2f} | "
            f"{c['tp']} {c['fp']} {c['fn']} |"
        )
    misses = [r for r in split["items"] if r["verdict"] != "CORRECT"]
    lines += ["", f"**Misses ({len(misses)}):**", ""]
    if not misses:
        lines.append("None.")
    for r in misses:
        lines += [
            f"### {r['id']} — {r['verdict']}",
            "",
            f"**Text:** {r['text']}",
            "",
            f"**Expected:** {r['expected']}",
            "",
            f"**Predicted:** {r['predicted']}",
            "",
        ]
    return lines


def main() -> None:
    if not NER_MODEL_DIR.exists():
        raise SystemExit(f"No model at {NER_MODEL_DIR}. Run: python src/finetune/train_ner.py")

    ner = AecNer(NER_MODEL_DIR)
    heldout = score_examples(ner, build_heldout_eval_examples())
    fixture = score_examples(ner, build_eval_from_golden(GOLDEN_PATH))

    lines = [
        "# NER F1",
        "",
        f"**Model:** `{NER_MODEL_DIR.name}` (DistilBERT token classification).",
        "",
        "Headline score is **held-out** (different wording than train). "
        "Unit A is a small fixture check, not the serious eval.",
        "",
    ]
    lines += _md_split("Held-out (serious eval)", heldout)
    lines += _md_split("Unit A fixture (12 captions)", fixture)

    NER_F1_MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    NER_F1_JSON_PATH.write_text(
        json.dumps({"heldout": heldout, "fixture": fixture}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Held-out F1: {heldout['f1']:.3f} (n={heldout['n']})  "
        f"Unit A F1: {fixture['f1']:.3f} (n={fixture['n']})"
    )
    print(f"Wrote {NER_F1_MD_PATH}")


if __name__ == "__main__":
    main()
