"""Mini-code retriever: one document per clause, MiniLM embeddings via transformers 4.x.

Uses the all-MiniLM-L6-v2 checkpoint through Hugging Face transformers (not the
sentence-transformers package, which pulled transformers 5 and torchaudio).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from langchain_core.documents import Document
from transformers import AutoModel, AutoTokenizer

from src import CLAUSES_PATH, FACTS_PATH

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def clause_text(clause: dict) -> str:
    parts = [
        f"Clause {clause['id']}.",
        f"Title: {clause['title']}.",
        f"Topic: {clause['topic']}.",
        clause["text"],
    ]
    if "limits" in clause:
        limits = ", ".join(f"{k} = {v}" for k, v in clause["limits"].items())
        parts.append(f"Limits: {limits}.")
    return " ".join(parts)


def load_clauses(path: Path = CLAUSES_PATH) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["clauses"]


def facts_context(facts: dict) -> str:
    lines = [
        f"occupancy group {facts['occupancy_group']}",
        f"storey {facts['storey_above_grade']} above grade",
    ]
    for room in facts["rooms"]:
        lines.append(
            f"room {room['id']} type {room['type']} "
            f"{room['width_m']} by {room['depth_m']} m area {room['area_m2']} m2"
        )
    for door in facts["doors"]:
        lines.append(
            f"door {door['id']} role {door['role']} from {door['from']} to {door['to']} "
            f"clear width {door['clear_width_mm']} mm"
        )
    for window in facts["windows"]:
        if window.get("noted_on_drawing"):
            lines.append(
                f"window {window['id']} room {window['room']} "
                f"{window['width_mm']} by {window['height_mm']} mm "
                f"sill {window['sill_height_mm']} mm "
                f"net clear {window['clear_opening_m2']} m2 "
                f"role {window['role']}"
            )
        else:
            lines.append(
                f"window {window['id']} room {window['room']} "
                f"size not on drawing role {window['role']}"
            )
    for missing in facts.get("missing_measurements", []):
        lines.append(f"missing measurement {missing['id']}: {missing['what']}")
    return "\n".join(lines)


def load_facts(path: Path = FACTS_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class MiniLMEncoder:
    def __init__(self, model_name: str = EMBED_MODEL):
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        self.model.eval()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)

    def encode(self, texts: list[str]) -> np.ndarray:
        tokens = self.tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=256,
            return_tensors="pt",
        )
        tokens = {k: v.to(self.device) for k, v in tokens.items()}
        with torch.no_grad():
            hidden = self.model(**tokens).last_hidden_state
        mask = tokens["attention_mask"].unsqueeze(-1)
        summed = (hidden * mask).sum(dim=1)
        counts = mask.sum(dim=1).clamp(min=1)
        vec = summed / counts
        vec = torch.nn.functional.normalize(vec, p=2, dim=1)
        return vec.cpu().numpy()


class ClauseIndex:
    def __init__(self, clauses: list[dict] | None = None):
        if clauses is None:
            clauses = load_clauses()
        self.docs = [
            Document(
                page_content=clause_text(c),
                metadata={"id": c["id"], "title": c["title"], "topic": c["topic"]},
            )
            for c in clauses
        ]
        self.encoder = MiniLMEncoder()
        self.matrix = self.encoder.encode([d.page_content for d in self.docs])

    def search(self, query: str, k: int = 3) -> list[dict]:
        q = self.encoder.encode([query])[0]
        scores = self.matrix @ q
        order = np.argsort(-scores)[:k]
        out = []
        for i in order:
            doc = self.docs[int(i)]
            out.append(
                {
                    "id": doc.metadata["id"],
                    "title": doc.metadata["title"],
                    "score": float(scores[int(i)]),
                    "text": doc.page_content,
                }
            )
        return out


def build_store(clauses: list[dict] | None = None) -> ClauseIndex:
    return ClauseIndex(clauses)


def retrieve(store: ClauseIndex, query: str, k: int = 3) -> list[dict]:
    return store.search(query, k=k)


def make_query(question: str, facts: dict | None = None) -> str:
    # Search the code with the question. Plan numbers are for pass/fail later, not retrieval.
    del facts
    return question
