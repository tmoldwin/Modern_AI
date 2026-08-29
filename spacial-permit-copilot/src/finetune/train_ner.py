"""Train DistilBERT token classifier on synthetic AEC NER data.

    python src/finetune/train_ner.py

First run downloads distilbert-base-uncased from Hugging Face (~250 MB)
into the local HF cache; after that it runs fully offline on GPU/CPU.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from datasets import Dataset
from transformers import (
    AutoModelForTokenClassification,
    AutoTokenizer,
    DataCollatorForTokenClassification,
    Trainer,
    TrainingArguments,
)

from src import GOLDEN_PATH, NER_MODEL_DIR, NER_TRAIN_JSON_PATH
from src.finetune.data import build_eval_from_golden, build_train_examples
from src.finetune.labels import id2label, label2id

MODEL_NAME = "distilbert-base-uncased"


def tokenize_and_align(tokenizer, texts: list[str], word_label_ids: list[list[int]]):
    tokenized = tokenizer(
        [t.split() for t in texts],
        is_split_into_words=True,
        truncation=True,
        padding="max_length",
        max_length=128,
    )
    labels = []
    for i, word_label_list in enumerate(word_label_ids):
        word_ids = tokenized.word_ids(batch_index=i)
        aligned = [-100] * len(tokenized["input_ids"][i])
        prev = None
        for j, wid in enumerate(word_ids):
            if wid is None:
                aligned[j] = -100
            elif wid != prev:
                if wid < len(word_label_list):
                    aligned[j] = word_label_list[wid]
            else:
                # continuation subword: I- if B-/I-, else O
                prev_lab = aligned[j - 1]
                if prev_lab > 0 and prev_lab % 2 == 1:
                    aligned[j] = prev_lab + 1  # B-X -> I-X
                else:
                    aligned[j] = prev_lab if prev_lab != -100 else -100
            prev = wid
        labels.append(aligned)
    tokenized["labels"] = labels
    return tokenized


def main() -> None:
    NER_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    NER_TRAIN_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)

    train_ex = build_train_examples()
    eval_ex = build_eval_from_golden(GOLDEN_PATH)
    print(f"Train examples: {len(train_ex)}")
    print(f"Eval captions (from golden): {len(eval_ex)}")
    NER_TRAIN_JSON_PATH.write_text(
        json.dumps(
            {
                "n_train": len(train_ex),
                "n_eval": len(eval_ex),
                "train_preview": train_ex[:3],
                "eval": [
                    {"id": e.get("id"), "text": e["text"], "ner_tags": e["ner_tags"]}
                    for e in eval_ex
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print(f"Loading {MODEL_NAME} (downloads once to HF cache)...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForTokenClassification.from_pretrained(
        MODEL_NAME,
        num_labels=len(label2id),
        id2label=id2label,
        label2id=label2id,
    )

    train_texts = [e["text"] for e in train_ex]
    train_labs = [[label2id[t] for t in e["ner_tags"]] for e in train_ex]
    eval_texts = [e["text"] for e in eval_ex]
    eval_labs = [[label2id[t] for t in e["ner_tags"]] for e in eval_ex]

    train_tok = tokenize_and_align(tokenizer, train_texts, train_labs)
    eval_tok = tokenize_and_align(tokenizer, eval_texts, eval_labs)
    train_ds = Dataset.from_dict(dict(train_tok))
    eval_ds = Dataset.from_dict(dict(eval_tok))

    import torch

    use_cuda = torch.cuda.is_available()
    print(f"Device: {'cuda' if use_cuda else 'cpu'}")

    args = TrainingArguments(
        output_dir=str(NER_MODEL_DIR / "checkpoints"),
        num_train_epochs=8,
        per_device_train_batch_size=8 if use_cuda else 4,
        per_device_eval_batch_size=8 if use_cuda else 4,
        learning_rate=5e-5,
        weight_decay=0.01,
        logging_steps=10,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        report_to=[],
    )

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
        data_collator=DataCollatorForTokenClassification(tokenizer=tokenizer),
        tokenizer=tokenizer,
    )
    print("Training...")
    trainer.train()
    trainer.save_model(str(NER_MODEL_DIR))
    tokenizer.save_pretrained(str(NER_MODEL_DIR))
    print(f"Saved model to {NER_MODEL_DIR}")


if __name__ == "__main__":
    main()
