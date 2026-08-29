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
from src.eval.ner_f1 import match_entities, score_examples
from src.finetune.data import build_eval_from_golden, build_heldout_eval_examples
from src.finetune.labels import ENTITY_TYPES, LABELS
from src.finetune.predict import AecNer

GLOSSARY = """
## Vocabulary (read this first)

| Term | Meaning |
| --- | --- |
| **Held-out eval** | Extra tagged sentences with **different wording and numbers** than train. This is the serious score. |
| **Unit A fixture** | The original 12 plan-notes captions from the compliance test file. Easy / in-domain check. |
| **Expected** | Tags/entities the model **should** produce (answer key). |
| **Predicted** | What the **model actually** tagged. |
| **CORRECT / PARTIAL / WRONG** | All expected entities match / some match / none match. |
| **Token accuracy** | Word-tag match rate. Inflated by easy `O` words — not the headline. |
| **TP / FP / FN** | True positive / false positive / false negative **entity** counts. |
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


def _detail_block(ex: dict, ner: AecNer, extra_lines: list[str] | None = None) -> list[str]:
    tokens = ex["tokens"]
    expected_tags = ex["ner_tags"]
    _, predicted_tags = ner.predict_word_tags(ex["text"])
    if len(predicted_tags) < len(tokens):
        predicted_tags = predicted_tags + ["O"] * (len(tokens) - len(predicted_tags))
    predicted_tags = predicted_tags[: len(tokens)]
    expected_ent = ex.get("gold_spans") or []
    predicted_ent = ner.predict(ex["text"])
    t, f_p, f_n = match_entities(predicted_ent, expected_ent)
    lines = [
        f"### {ex.get('id', '?')} — {_verdict(t, f_p, f_n)}",
        "",
    ]
    if extra_lines:
        lines += extra_lines
    lines += [
        f"> {ex['text']}",
        "",
    ]
    lines += _entity_table(expected_ent, "Expected entities")
    lines += _entity_table(predicted_ent, "Predicted entities")
    lines += _token_table(tokens, expected_tags, predicted_tags)
    lines += ["---", ""]
    return lines


def write_panel() -> dict:
    if not NER_MODEL_DIR.exists():
        raise SystemExit(f"No model at {NER_MODEL_DIR}. Run: python src/finetune/train_ner.py")

    test_set = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    ref_by_id = {item["id"]: item for item in test_set["items"]}
    fixture_ex = build_eval_from_golden(GOLDEN_PATH)
    heldout_ex = build_heldout_eval_examples()
    train_preview = (
        json.loads(NER_TRAIN_JSON_PATH.read_text(encoding="utf-8"))
        if NER_TRAIN_JSON_PATH.exists()
        else {}
    )

    ner = AecNer(NER_MODEL_DIR)
    heldout = score_examples(ner, heldout_ex)
    fixture = score_examples(ner, fixture_ex)
    held_by_id = {e["id"]: e for e in heldout_ex}

    lines = [
        "# NER eval panel — Block 2",
        "",
        "Named-entity recognition: held-out eval (headline) plus the Unit A fixture. "
        "Fine-tune curves live in `ner_train_panel.md`.",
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
        "## Headline scores",
        "",
        "| Split | Sentences | Entity F1 | P | R | Correct / partial / wrong |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
        f"| **Held-out** | {heldout['n']} | **{heldout['f1']:.3f}** | {heldout['precision']:.3f} | "
        f"{heldout['recall']:.3f} | {heldout['n_correct']} / {heldout['n_partial']} / {heldout['n_wrong']} |",
        f"| Unit A fixture | {fixture['n']} | {fixture['f1']:.3f} | {fixture['precision']:.3f} | "
        f"{fixture['recall']:.3f} | {fixture['n_correct']} / {fixture['n_partial']} / {fixture['n_wrong']} |",
        "",
        f"**Model:** `distilbert-base-uncased` → `{NER_MODEL_DIR}`",
        f"**Train:** {train_preview.get('n_train', '?')} sentences. "
        f"Held-out uses different frames and numbers (`ner_heldout.json`).",
        "",
        "Confusion matrix (expected type vs predicted type, held-out words): "
        "see `ner_train_panel.md` / `ner_confusion.png`.",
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
        "## Held-out per label",
        "",
        "| Label | P | R | F1 | TP FP FN |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for lab, c in heldout["per_label"].items():
        lines.append(
            f"| `{lab}` | {c['precision']:.2f} | {c['recall']:.2f} | {c['f1']:.2f} | "
            f"{c['tp']} {c['fp']} {c['fn']} |"
        )

    lines += [
        "",
        "## Held-out item list",
        "",
        "| ID | Verdict | TP FP FN | Text |",
        "| --- | --- | --- | --- |",
    ]
    for r in heldout["items"]:
        snippet = r["text"][:80] + ("…" if len(r["text"]) > 80 else "")
        lines.append(
            f"| {r['id']} | **{r['verdict']}** | {r['tp']} {r['fp']} {r['fn']} | {snippet} |"
        )

    misses = [r for r in heldout["items"] if r["verdict"] != "CORRECT"]
    lines += ["", "---", "", f"## Held-out misses ({len(misses)}) — token tables", ""]
    if not misses:
        lines += ["None.", ""]
    for r in misses:
        ex = held_by_id.get(r["id"])
        if ex:
            lines += _detail_block(ex, ner)

    lines += ["---", "", "## Unit A fixture (12 captions)", ""]
    for ex in fixture_ex:
        ref = ref_by_id.get(ex["id"], {})
        extra = [
            f"**Question:** {ref.get('question', '')}",
            "",
            f"**Compliance answer (context only):** `{ref.get('verdict', '')}`",
            "",
        ]
        lines += _detail_block(ex, ner, extra)

    lines += [
        "## Files",
        "",
        "| File | Purpose |",
        "| --- | --- |",
        "| `data/eval/ner_train_panel.md` | Fine-tune curves and epoch metrics |",
        "| `data/eval/ner_heldout.json` | Held-out sentences + tags |",
        "| `data/eval/golden.json` | Unit A questions + `extract_spans` |",
        "| `ner_model/` | Fine-tuned DistilBERT weights |",
        "| `data/eval/ner_eval_panel.md` | This document |",
        "",
        "## Commands",
        "",
        "```powershell",
        "python spacial-permit-copilot\\src\\finetune\\train_ner.py",
        "python spacial-permit-copilot\\src\\eval\\ner_train_panel.py",
        "python spacial-permit-copilot\\src\\eval\\ner_panel.py",
        "python spacial-permit-copilot\\src\\eval\\ner_f1.py",
        "```",
        "",
    ]

    payload = {"heldout": heldout, "fixture": fixture}
    NER_PANEL_MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    NER_PANEL_JSON_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    NER_F1_JSON_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    payload = write_panel()
    h = payload["heldout"]
    print(
        f"Held-out F1: {h['f1']:.3f} (n={h['n']}; "
        f"{h['n_correct']} correct, {h['n_partial']} partial, {h['n_wrong']} wrong)"
    )
    print(f"Wrote {NER_PANEL_MD_PATH}")


if __name__ == "__main__":
    main()
