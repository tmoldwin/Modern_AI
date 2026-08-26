"""2D PCA of MiniLM vectors for every clause and every golden question.

    python src/eval/embed_plot.py

Uses the same encoder as retrieval. PCA is only a picture; cosine still
runs in 384-d.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.decomposition import PCA

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import EMBED_PCA_PATH, GOLDEN_PATH
from src.rag.index import build_store, make_query

TOPIC_COLOR = {
    "admin": "#7a7a7a",
    "occupancy": "#8e5a2b",
    "egress": "#1f4e79",
    "window": "#2e7d32",
    "bath": "#6a1b9a",
    "load": "#e65100",
    "stair": "#00838f",
    "fire": "#c62828",
    "mech": "#4527a0",
}


def short_id(clause_id: str) -> str:
    return clause_id.removeprefix("SPC-")


def main() -> None:
    golden = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    print("Encoding clauses and questions...")
    store = build_store()
    clause_ids = [d.metadata["id"] for d in store.docs]
    topics = [d.metadata["topic"] for d in store.docs]
    questions = [make_query(item["question"]) for item in golden["items"]]
    q_ids = [item["id"] for item in golden["items"]]
    q_gold = [item["expected_clause_ids"] for item in golden["items"]]
    q_vecs = store.encoder.encode(questions)

    stacked = np.vstack([store.matrix, q_vecs])
    pca = PCA(n_components=2, random_state=0)
    xy = pca.fit_transform(stacked)
    n_c = len(clause_ids)
    c_xy, q_xy = xy[:n_c], xy[n_c:]
    var = pca.explained_variance_ratio_

    fig, ax = plt.subplots(figsize=(12.5, 9.5), dpi=140)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#fafafa")

    id_to_xy = {cid: c_xy[i] for i, cid in enumerate(clause_ids)}
    for (qx, qy), gold_ids in zip(q_xy, q_gold):
        for gid in gold_ids:
            cx, cy = id_to_xy[gid]
            ax.plot([qx, cx], [qy, cy], color="#bbbbbb", lw=0.8, zorder=1)

    seen = set()
    for (x, y), topic, cid in zip(c_xy, topics, clause_ids):
        label = topic if topic not in seen else None
        seen.add(topic)
        ax.scatter(
            x,
            y,
            s=55,
            c=TOPIC_COLOR.get(topic, "#333333"),
            marker="o",
            edgecolors="white",
            linewidths=0.6,
            zorder=2,
            label=label,
        )
        ax.annotate(
            short_id(cid),
            (x, y),
            textcoords="offset points",
            xytext=(4, 3),
            fontsize=6.5,
            color="#222222",
            zorder=3,
        )

    ax.scatter(
        q_xy[:, 0],
        q_xy[:, 1],
        s=90,
        c="white",
        marker="*",
        edgecolors="#111111",
        linewidths=0.9,
        zorder=4,
        label="golden question",
    )
    for (x, y), qid in zip(q_xy, q_ids):
        ax.annotate(
            qid,
            (x, y),
            textcoords="offset points",
            xytext=(5, -8),
            fontsize=8,
            fontweight="bold",
            color="#111111",
            zorder=5,
        )

    ax.set_title(
        "MiniLM clause and question vectors (PCA to 2D)\n"
        f"PC1 {100 * var[0]:.1f}%  ·  PC2 {100 * var[1]:.1f}%  ·  "
        "grey line = question → gold clause  ·  retrieval is still 384-d cosine",
        fontsize=11,
    )
    ax.set_xlabel("PC1")
    ax.set_ylabel("PC2")
    ax.legend(loc="best", frameon=True, fontsize=8, markerscale=1.1)
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(EMBED_PCA_PATH, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Wrote {EMBED_PCA_PATH}")
    print(f"Explained variance: PC1={var[0]:.3f} PC2={var[1]:.3f}")


if __name__ == "__main__":
    main()
