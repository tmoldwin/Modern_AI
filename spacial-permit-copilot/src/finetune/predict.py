"""Load fine-tuned AEC NER model and extract entity spans from text."""

from __future__ import annotations

from pathlib import Path

import torch
from transformers import AutoModelForTokenClassification, AutoTokenizer

from src.finetune.labels import id2label


def predict_word_tags_with(model, tokenizer, text: str) -> tuple[list[str], list[str]]:
    """Word-level BIO tags from a live model (used during training callbacks)."""
    device = next(model.parameters()).device
    words = text.split()
    enc = tokenizer(
        words,
        is_split_into_words=True,
        return_tensors="pt",
        truncation=True,
        max_length=128,
    )
    word_ids = enc.word_ids(batch_index=0)
    enc = {k: v.to(device) for k, v in enc.items()}
    with torch.no_grad():
        logits = model(**enc).logits[0]
    pred_ids = logits.argmax(dim=-1).tolist()

    word_tags = ["O"] * len(words)
    seen = set()
    for tid, wid in zip(pred_ids, word_ids):
        if wid is None or wid in seen:
            continue
        seen.add(wid)
        if wid < len(words):
            word_tags[wid] = id2label.get(tid, "O")
    return words, word_tags


def entities_from_word_tags(words: list[str], word_tags: list[str]) -> list[dict]:
    entities: list[dict] = []
    i = 0
    while i < len(words):
        tag = word_tags[i]
        if tag.startswith("B-"):
            ent = tag[2:]
            j = i + 1
            while j < len(words) and word_tags[j] == f"I-{ent}":
                j += 1
            entities.append({"text": " ".join(words[i:j]), "label": ent, "start_word": i})
            i = j
        else:
            i += 1
    return entities


class AecNer:
    def __init__(self, model_dir: Path):
        self.tokenizer = AutoTokenizer.from_pretrained(model_dir)
        self.model = AutoModelForTokenClassification.from_pretrained(model_dir)
        self.model.eval()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)

    def predict_word_tags(self, text: str) -> tuple[list[str], list[str]]:
        """Return (words, predicted BIO tags) for one sentence."""
        return predict_word_tags_with(self.model, self.tokenizer, text)

    def predict(self, text: str) -> list[dict]:
        words, word_tags = self.predict_word_tags(text)
        return entities_from_word_tags(words, word_tags)
