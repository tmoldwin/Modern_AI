"""Fine-tune panel: loss curves, warning curve, epoch metrics.

    python src/eval/ner_train_panel.py

Reads `data/eval/ner_train_history.json` written by `train_ner.py`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import torch  # noqa: F401 — import before matplotlib on Windows (CUDA DLL)
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import (
    NER_CONFUSION_PATH,
    NER_MODEL_DIR,
    NER_TRAIN_CURVE_PATH,
    NER_TRAIN_HISTORY_PATH,
    NER_TRAIN_PANEL_MD_PATH,
)


def _series(history: list[dict]) -> dict[str, list]:
    train_steps, train_loss = [], []
    eval_epochs, eval_loss, token_acc, entity_f1 = [], [], [], []
    for row in history:
        if "loss" in row and "eval_loss" not in row:
            train_steps.append(row.get("epoch", row.get("step", 0)))
            train_loss.append(row["loss"])
        if "eval_loss" in row:
            eval_epochs.append(row.get("epoch", 0))
            eval_loss.append(row["eval_loss"])
            if "eval_token_accuracy" in row:
                token_acc.append(row["eval_token_accuracy"])
            if "eval_entity_f1" in row:
                entity_f1.append(row["eval_entity_f1"])
    return {
        "train_x": train_steps,
        "train_loss": train_loss,
        "eval_x": eval_epochs,
        "eval_loss": eval_loss,
        "token_acc": token_acc,
        "entity_f1": entity_f1,
    }


def write_curves(history: list[dict], out_path: Path = NER_TRAIN_CURVE_PATH) -> Path:
    s = _series(history)
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.2))

    ax = axes[0]
    if s["train_x"]:
        ax.plot(s["train_x"], s["train_loss"], color="#1f4e79", marker="o", ms=3, label="train loss")
    if s["eval_x"]:
        ax.plot(s["eval_x"], s["eval_loss"], color="#c62828", marker="s", ms=5, label="held-out loss")
    ax.set_xlabel("epoch")
    ax.set_ylabel("loss")
    ax.set_title("Learning / warning curve")
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.set_xlim(left=0)

    ax = axes[1]
    if s["eval_x"] and s["entity_f1"]:
        ax.plot(s["eval_x"], s["entity_f1"], color="#2e7d32", marker="s", ms=5, label="held-out entity F1")
    if s["eval_x"] and s["token_acc"]:
        ax.plot(s["eval_x"], s["token_acc"], color="#6a1b9a", marker="o", ms=4, label="held-out token accuracy")
    ax.set_xlabel("epoch")
    ax.set_ylabel("score")
    ax.set_title("Held-out metrics each epoch")
    ax.set_ylim(0, 1.05)
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.set_xlim(left=0)

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


def write_confusion_plot(conf: dict, out_path: Path = NER_CONFUSION_PATH) -> Path:
    labels = conf["labels"]
    matrix = conf["matrix"]
    fig, ax = plt.subplots(figsize=(7.4, 6.2))
    im = ax.imshow(matrix, cmap="Blues")
    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=40, ha="right")
    ax.set_yticklabels(labels)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Expected")
    ax.set_title("Held-out confusion (word types)")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    vmax = max((max(row) for row in matrix), default=0)
    thresh = vmax * 0.55 if vmax else 0
    for i, row in enumerate(matrix):
        for j, val in enumerate(row):
            if val == 0:
                continue
            color = "white" if val > thresh else "#102a43"
            ax.text(j, i, str(val), ha="center", va="center", color=color, fontsize=8)
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


def confusion_markdown(conf: dict) -> list[str]:
    labels = conf["labels"]
    matrix = conf["matrix"]
    header = "| expected \\ predicted | " + " | ".join(f"`{l}`" for l in labels) + " |"
    sep = "| --- | " + " | ".join("---:" for _ in labels) + " |"
    rows = [header, sep]
    for lab, row in zip(labels, matrix):
        rows.append("| `" + lab + "` | " + " | ".join(str(v) for v in row) + " |")
    return rows


def load_or_build_confusion(payload: dict) -> dict | None:
    conf = payload.get("confusion")
    if NER_MODEL_DIR.exists():
        try:
            from src.eval.ner_f1 import word_confusion
            from src.finetune.data import build_heldout_eval_examples
            from src.finetune.predict import AecNer

            ner = AecNer(NER_MODEL_DIR)
            conf = word_confusion(ner, build_heldout_eval_examples())
            payload["confusion"] = conf
        except OSError as exc:
            print(f"Could not load model for confusion matrix: {exc}")
    if conf:
        write_confusion_plot(conf)
        if NER_TRAIN_HISTORY_PATH.exists():
            on_disk = json.loads(NER_TRAIN_HISTORY_PATH.read_text(encoding="utf-8"))
            on_disk["confusion"] = conf
            NER_TRAIN_HISTORY_PATH.write_text(
                json.dumps(on_disk, indent=2) + "\n", encoding="utf-8"
            )
    return conf


def write_panel(payload: dict | None = None) -> dict:
    if payload is None:
        if not NER_TRAIN_HISTORY_PATH.exists():
            raise SystemExit(
                f"No {NER_TRAIN_HISTORY_PATH}. Run: python src/finetune/train_ner.py"
            )
        payload = json.loads(NER_TRAIN_HISTORY_PATH.read_text(encoding="utf-8"))

    history = payload.get("log_history") or []
    curve_path = write_curves(history)
    s = _series(history)
    meta = payload.get("meta") or {}
    epoch_rows = payload.get("epoch_metrics") or []

    warning = "Train and held-out loss both fall — no clear overfit on this run."
    if s["train_loss"] and s["eval_loss"] and len(s["eval_loss"]) >= 2:
        if s["eval_loss"][-1] > min(s["eval_loss"]) + 0.02 and s["train_loss"][-1] < s["train_loss"][0]:
            warning = (
                "Warning: held-out loss rose after an earlier low while train loss kept falling "
                "(overfit). The saved model is the lowest held-out-loss epoch, not the last."
            )

    lines = [
        "# NER fine-tune panel",
        "",
        "What happened while DistilBERT learned the tags. **Loss** should fall. "
        "If train loss falls but **held-out loss** rises, the model is memorizing train sentences.",
        "",
        "## Vocabulary",
        "",
        "| Term | Meaning |",
        "| --- | --- |",
        "| **Train loss** | How wrong the model is on the sentences it is allowed to learn from. |",
        "| **Held-out loss** | Same measurement on sentences it does **not** train on (different wording). |",
        "| **Warning curve** | Train vs held-out loss on one plot. Divergence = overfit. |",
        "| **Token accuracy** | Fraction of words whose tag matches the answer key (includes lots of easy `O`). |",
        "| **Entity F1** | Did it find the right spans with the right labels? Headline metric. |",
        "| **Confusion matrix** | Rows = expected type, columns = predicted type. Diagonal = correct. Off-diagonal = mix-ups. |",
        "| **Epoch** | One full pass through the train set. |",
        "",
        "## Setup (this run)",
        "",
        "| Item | Value |",
        "| --- | --- |",
        f"| Base model | `{meta.get('base_model', 'distilbert-base-uncased')}` |",
        f"| Train sentences | {meta.get('n_train', '?')} |",
        f"| Held-out eval sentences | {meta.get('n_heldout', '?')} |",
        f"| Unit A fixture sentences | {meta.get('n_fixture', 12)} |",
        f"| Epochs | {meta.get('epochs', '?')} |",
        f"| Batch size | {meta.get('batch_size', '?')} |",
        f"| Learning rate | {meta.get('learning_rate', '?')} |",
        f"| Device | {meta.get('device', '?')} |",
        f"| Best epoch (lowest held-out loss) | {meta.get('best_epoch', '?')} |",
        "",
        "## Curves",
        "",
        f"![Learning and warning curves]({curve_path.name})",
        "",
        f"**Read:** {warning}",
        "",
        "## Metrics each epoch",
        "",
        "| Epoch | Train loss (last log) | Held-out loss | Token acc | Entity F1 |",
        "| ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in epoch_rows:
        lines.append(
            f"| {row.get('epoch', '')} | {row.get('train_loss', float('nan')):.4f} | "
            f"{row.get('eval_loss', float('nan')):.4f} | "
            f"{row.get('token_accuracy', float('nan')):.3f} | "
            f"{row.get('entity_f1', float('nan')):.3f} |"
        )
    if not epoch_rows:
        lines.append("| — | — | — | — | — |")

    conf = load_or_build_confusion(payload)
    lines += ["", "## Confusion matrix (held-out words)", ""]
    if conf:
        lines += [
            "Each **word** is one count. `B-` and `I-` are collapsed to the entity type "
            "(`700` and `mm` both count as `EGRESS_WIDTH`). `O` is “not an entity.”",
            "",
            f"![Held-out confusion matrix]({NER_CONFUSION_PATH.name})",
            "",
            "Rows are what the answer key wanted. Columns are what the model tagged.",
            "",
        ]
        lines += confusion_markdown(conf)
        lines.append("")
    else:
        lines += ["No model or saved matrix yet. Run `python src/finetune/train_ner.py`.", ""]

    lines += [
        "",
        "## Commands",
        "",
        "```powershell",
        "python spacial-permit-copilot\\src\\finetune\\train_ner.py",
        "python spacial-permit-copilot\\src\\eval\\ner_train_panel.py",
        "```",
        "",
        f"History: `{NER_TRAIN_HISTORY_PATH.name}`",
        "",
    ]
    NER_TRAIN_PANEL_MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    return payload


def main() -> None:
    write_panel()
    print(f"Wrote {NER_TRAIN_PANEL_MD_PATH}")
    print(f"Wrote {NER_TRAIN_CURVE_PATH}")
    if NER_CONFUSION_PATH.exists():
        print(f"Wrote {NER_CONFUSION_PATH}")


if __name__ == "__main__":
    main()
