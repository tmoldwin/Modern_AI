"""Train DistilBERT token classifier on synthetic AEC NER data.

    python src/finetune/train_ner.py

Writes weights to ner_model/ and the fine-tune panel (curves + epoch metrics).
First run downloads distilbert-base-uncased (~250 MB) into the HF cache.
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
    TrainerCallback,
    TrainingArguments,
)

from src import (
    GOLDEN_PATH,
    NER_HELDOUT_JSON_PATH,
    NER_MODEL_DIR,
    NER_TRAIN_HISTORY_PATH,
    NER_TRAIN_JSON_PATH,
)
from src.eval.ner_f1 import f1, match_entities, word_confusion
from src.eval.ner_train_panel import write_panel as write_train_panel
from src.finetune.data import (
    build_eval_from_golden,
    build_heldout_eval_examples,
    build_train_examples,
)
from src.finetune.labels import id2label, label2id
from src.finetune.predict import AecNer, entities_from_word_tags, predict_word_tags_with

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
                prev_lab = aligned[j - 1]
                if prev_lab > 0 and prev_lab % 2 == 1:
                    aligned[j] = prev_lab + 1
                else:
                    aligned[j] = prev_lab if prev_lab != -100 else -100
            prev = wid
        labels.append(aligned)
    tokenized["labels"] = labels
    return tokenized


def _compute_metrics(eval_pred):
    import numpy as np

    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    mask = labels != -100
    acc = float((preds[mask] == labels[mask]).mean()) if mask.any() else 0.0
    return {"token_accuracy": acc}


class EntityF1Callback(TrainerCallback):
    def __init__(self, examples: list[dict]):
        self.examples = examples
        self.by_epoch: list[dict] = []

    def on_evaluate(self, args, state, control, model=None, **kwargs):
        tokenizer = kwargs.get("processing_class") or kwargs.get("tokenizer")
        if model is None or tokenizer is None:
            return
        tp = fp = fn = 0
        was_training = model.training
        model.eval()
        for ex in self.examples:
            words, tags = predict_word_tags_with(model, tokenizer, ex["text"])
            pred = entities_from_word_tags(words, tags)
            t, p, n = match_entities(pred, ex.get("gold_spans") or [])
            tp += t
            fp += p
            fn += n
        if was_training:
            model.train()
        self.by_epoch.append(
            {
                "epoch": float(state.epoch or 0),
                "entity_f1": f1(tp, fp, fn),
                "tp": tp,
                "fp": fp,
                "fn": fn,
            }
        )


def _epoch_table(log_history: list[dict], f1_rows: list[dict]) -> list[dict]:
    last_train = None
    rows = []
    for row in log_history:
        if "loss" in row and "eval_loss" not in row:
            last_train = row["loss"]
        if "eval_loss" not in row:
            continue
        ep = float(row.get("epoch") or 0)
        f1s = min(f1_rows, key=lambda r: abs(r["epoch"] - ep)) if f1_rows else {}
        rows.append(
            {
                "epoch": ep,
                "train_loss": last_train if last_train is not None else float("nan"),
                "eval_loss": row["eval_loss"],
                "token_accuracy": row.get("eval_token_accuracy", float("nan")),
                "entity_f1": f1s.get("entity_f1", float("nan")),
            }
        )
    return rows


def _to_dataset(tokenizer, examples: list[dict]) -> Dataset:
    texts = [e["text"] for e in examples]
    labs = [[label2id[t] for t in e["ner_tags"]] for e in examples]
    return Dataset.from_dict(dict(tokenize_and_align(tokenizer, texts, labs)))


def main() -> None:
    NER_MODEL_DIR.mkdir(parents=True, exist_ok=True)
    NER_TRAIN_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)

    train_ex = build_train_examples()
    heldout_ex = build_heldout_eval_examples()
    fixture_ex = build_eval_from_golden(GOLDEN_PATH)
    print(f"Train examples: {len(train_ex)}")
    print(f"Held-out eval: {len(heldout_ex)}")
    print(f"Unit A fixture: {len(fixture_ex)}")

    NER_TRAIN_JSON_PATH.write_text(
        json.dumps(
            {
                "n_train": len(train_ex),
                "n_heldout": len(heldout_ex),
                "n_fixture": len(fixture_ex),
                "train_preview": train_ex[:3],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    NER_HELDOUT_JSON_PATH.write_text(
        json.dumps(
            {
                "n": len(heldout_ex),
                "items": [
                    {"id": e["id"], "text": e["text"], "ner_tags": e["ner_tags"], "spans": e["gold_spans"]}
                    for e in heldout_ex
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

    import torch

    use_cuda = torch.cuda.is_available()
    batch = 8 if use_cuda else 4
    epochs = 8
    lr = 5e-5
    print(f"Device: {'cuda' if use_cuda else 'cpu'}")

    f1_cb = EntityF1Callback(heldout_ex)
    args = TrainingArguments(
        output_dir=str(NER_MODEL_DIR / "checkpoints"),
        num_train_epochs=epochs,
        per_device_train_batch_size=batch,
        per_device_eval_batch_size=batch,
        learning_rate=lr,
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
        train_dataset=_to_dataset(tokenizer, train_ex),
        eval_dataset=_to_dataset(tokenizer, heldout_ex),
        data_collator=DataCollatorForTokenClassification(tokenizer=tokenizer),
        processing_class=tokenizer,
        compute_metrics=_compute_metrics,
        callbacks=[f1_cb],
    )
    print("Training...")
    trainer.train()
    trainer.save_model(str(NER_MODEL_DIR))
    tokenizer.save_pretrained(str(NER_MODEL_DIR))

    log_history = list(trainer.state.log_history)
    epoch_metrics = _epoch_table(log_history, f1_cb.by_epoch)
    best_epoch = None
    if epoch_metrics:
        best_epoch = min(epoch_metrics, key=lambda r: r["eval_loss"]).get("epoch")

    saved = AecNer(NER_MODEL_DIR)
    confusion = word_confusion(saved, heldout_ex)

    payload = {
        "meta": {
            "base_model": MODEL_NAME,
            "n_train": len(train_ex),
            "n_heldout": len(heldout_ex),
            "n_fixture": len(fixture_ex),
            "epochs": epochs,
            "batch_size": batch,
            "learning_rate": lr,
            "device": "cuda" if use_cuda else "cpu",
            "best_epoch": best_epoch,
        },
        "log_history": log_history,
        "epoch_metrics": epoch_metrics,
        "entity_f1_by_epoch": f1_cb.by_epoch,
        "confusion": confusion,
    }
    NER_TRAIN_HISTORY_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    write_train_panel(payload)
    print(f"Saved model to {NER_MODEL_DIR}")
    print(f"Wrote fine-tune panel + curves")


if __name__ == "__main__":
    main()
