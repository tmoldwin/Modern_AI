"""Recall@k of mini-code retrieval against the golden set.

Writes a readable report to data/eval/recall_results.md

    python src/eval/recall.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import GOLDEN_PATH, RECALL_JSON_PATH, RECALL_MD_PATH
from src.rag.index import build_store, load_facts, make_query, retrieve


def recall_at_k(gold: list[str], predicted_ids: list[str], k: int) -> float:
    if not gold:
        return 1.0
    return len(set(gold) & set(predicted_ids[:k])) / len(gold)


def write_report(golden: dict, rows: list[dict], k: int, mean: float, n_full: int) -> None:
    lines = [
        "# Retrieval results (Unit A)",
        "",
        "Each golden question is turned into a MiniLM vector. Each code clause is too. "
        "**Cosine similarity** is how aligned those two vectors are: `1.0` = same direction, `0` = unrelated. "
        "We keep the 3 closest clauses. That is not pass/fail; it is only “did we fetch the right rule.”",
        "",
        f"**mean recall@{k} = {mean:.3f}** — {n_full}/{len(rows)} questions had every gold clause ID in the top {k}.",
        "",
        "Model: `sentence-transformers/all-MiniLM-L6-v2` via `transformers` 4.50 (mean-pooled token embeddings, L2-normalized).",
        "",
    ]
    for row in rows:
        gold = ", ".join(f"`{g}`" for g in row["gold"])
        lines += [
            f"## {row['id']} — {row['verdict']}",
            "",
            f"**Question:** {row['question']}",
            "",
            f"**Should retrieve:** {gold}",
            "",
            f"**recall@{k}:** {row['recall']:.2f}",
            "",
            "| rank | clause | cosine | gold hit | title |",
            "| --- | --- | --- | --- | --- |",
        ]
        for rank, hit in enumerate(row["hits"], start=1):
            mark = "yes" if hit["id"] in row["gold"] else ""
            lines.append(
                f"| {rank} | `{hit['id']}` | {hit['score']:.3f} | {mark} | {hit['title']} |"
            )
        lines.append("")
    RECALL_MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    RECALL_JSON_PATH.write_text(
        json.dumps(
            {"k": k, "mean_recall": mean, "n_full": n_full, "n": len(rows), "items": rows},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def main() -> None:
    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    facts = load_facts()
    print("Indexing mini-code...")
    store = build_store()
    k = 3
    rows = []
    for item in golden["items"]:
        query = make_query(item["question"], facts)
        hits = retrieve(store, query, k=k)
        pred = [h["id"] for h in hits]
        rec = recall_at_k(item["expected_clause_ids"], pred, k)
        rows.append(
            {
                "id": item["id"],
                "question": item["question"],
                "verdict": item["verdict"],
                "gold": item["expected_clause_ids"],
                "recall": rec,
                "hits": [
                    {"id": h["id"], "title": h["title"], "score": h["score"]} for h in hits
                ],
            }
        )
        print(item["id"], rec, pred)
    mean = sum(r["recall"] for r in rows) / len(rows)
    n_full = sum(1 for r in rows if r["recall"] == 1.0)
    write_report(golden, rows, k, mean, n_full)
    print(f"mean recall@{k} = {mean:.3f}  ({n_full}/{len(rows)} full hits)")
    print(f"Wrote {RECALL_MD_PATH}")
    print(f"Wrote {RECALL_JSON_PATH}")


if __name__ == "__main__":
    main()
