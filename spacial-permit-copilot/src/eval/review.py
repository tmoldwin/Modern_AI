"""Full RAG: MiniLM retrieve + FLAN-T5 answer every golden question.

Writes data/eval/review_results.md

    python src/eval/review.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import GOLDEN_PATH, REVIEW_JSON_PATH, REVIEW_MD_PATH
from src.rag.generate import LocalReviewer, build_prompt, compact_facts, parse_answer
from src.rag.index import build_store, load_facts, make_query, retrieve


def verdict_match(predicted: str, gold: str) -> bool:
    p = predicted.lower().strip()
    g = gold.lower().strip()
    if g in p or p in g:
        return True
    # Normalize undetermined variants
    und = ("undetermined", "cannot decide", "missing", "not noted", "unknown")
    if any(u in g for u in und) and any(u in p for u in und):
        return True
    # Numeric occupant-load style
    if "person" in g:
        digits_g = "".join(ch for ch in g if ch.isdigit())
        digits_p = "".join(ch for ch in p if ch.isdigit())
        if digits_g and digits_g == digits_p:
            return True
    return False


def write_report(rows: list[dict], model_name: str) -> None:
    n_ok = sum(1 for r in rows if r["verdict_ok"])
    lines = [
        "# Review results (Unit A) — RAG generate",
        "",
        f"**Generator:** `{model_name}` (local, no API key).",
        "**Retriever:** MiniLM cosine top-3 clauses.",
        f"**Verdict match vs golden:** {n_ok}/{len(rows)}.",
        "",
        "The language model answers from retrieved code + plan facts. "
        "That is retrieve → augment prompt → generate.",
        "",
    ]
    for row in rows:
        mark = "MATCH" if row["verdict_ok"] else "MISS"
        cites = ", ".join(f"`{c}`" for c in row["citations"]) or "(none)"
        retrieved = ", ".join(f"`{c}`" for c in row["retrieved"])
        lines += [
            f"## {row['id']} — {mark}",
            "",
            f"**Question:** {row['question']}",
            "",
            f"**Golden verdict:** {row['gold_verdict']}",
            "",
            f"**Model verdict:** {row['verdict']}",
            "",
            f"**Retrieved:** {retrieved}",
            "",
            f"**Citations:** {cites}",
            "",
            f"**Reason:** {row['reason']}",
            "",
            "<details><summary>Raw model output</summary>",
            "",
            "```",
            row["raw"],
            "```",
            "",
            "</details>",
            "",
        ]
    REVIEW_MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    REVIEW_JSON_PATH.write_text(
        json.dumps(
            {"model": model_name, "n_match": n_ok, "n": len(rows), "items": rows},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def main() -> None:
    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    facts = load_facts()
    facts_text = compact_facts(facts)
    print("Loading MiniLM index...")
    store = build_store()
    print("Loading generator (local HF model, no API key)...")
    reviewer = LocalReviewer()
    print(f"Using {reviewer.model_name}")
    rows = []
    for item in golden["items"]:
        q = make_query(item["question"], facts)
        hits = retrieve(store, q, k=3)
        prompt = build_prompt(item["question"], facts_text, hits)
        raw = reviewer.generate(prompt)
        parsed = parse_answer(raw)
        ok = verdict_match(parsed["verdict"], str(item["verdict"]))
        row = {
            "id": item["id"],
            "question": item["question"],
            "gold_verdict": item["verdict"],
            "verdict": parsed["verdict"],
            "verdict_ok": ok,
            "citations": parsed["citations"],
            "reason": parsed["reason"],
            "retrieved": [h["id"] for h in hits],
            "raw": parsed["raw"],
            "prompt": prompt,
        }
        rows.append(row)
        print(item["id"], "OK" if ok else "MISS", "->", parsed["verdict"])
    write_report(rows, reviewer.model_name)
    n_ok = sum(1 for r in rows if r["verdict_ok"])
    print(f"Verdict match: {n_ok}/{len(rows)}")
    print(f"Wrote {REVIEW_MD_PATH}")
    print(f"Wrote {REVIEW_JSON_PATH}")


if __name__ == "__main__":
    main()
