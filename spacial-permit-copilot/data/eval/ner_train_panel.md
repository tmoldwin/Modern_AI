# NER fine-tune panel

What happened while DistilBERT learned the tags. **Loss** should fall. If train loss falls but **held-out loss** rises, the model is memorizing train sentences.

## Vocabulary

| Term | Meaning |
| --- | --- |
| **Train loss** | How wrong the model is on the sentences it is allowed to learn from. |
| **Held-out loss** | Same measurement on sentences it does **not** train on (different wording). |
| **Warning curve** | Train vs held-out loss on one plot. Divergence = overfit. |
| **Token accuracy** | Fraction of words whose tag matches the answer key (includes lots of easy `O`). |
| **Entity F1** | Did it find the right spans with the right labels? Headline metric. |
| **Confusion matrix** | Rows = expected type, columns = predicted type. Diagonal = correct. Off-diagonal = mix-ups. |
| **Epoch** | One full pass through the train set. |

## Setup (this run)

| Item | Value |
| --- | --- |
| Base model | `distilbert-base-uncased` |
| Train sentences | 160 |
| Held-out eval sentences | 102 |
| Unit A fixture sentences | 12 |
| Epochs | 8 |
| Batch size | 8 |
| Learning rate | 5e-05 |
| Device | cuda |
| Best epoch (lowest held-out loss) | 6.0 |

## Curves

![Learning and warning curves](ner_train_curves.png)

**Read:** Warning: held-out loss rose after an earlier low while train loss kept falling (overfit). The saved model is the lowest held-out-loss epoch, not the last.

## Metrics each epoch

| Epoch | Train loss (last log) | Held-out loss | Token acc | Entity F1 |
| ---: | ---: | ---: | ---: | ---: |
| 1.0 | 0.6590 | 0.5746 | 0.834 | 0.702 |
| 2.0 | 0.2056 | 0.2491 | 0.933 | 0.862 |
| 3.0 | 0.0908 | 0.0832 | 0.993 | 0.970 |
| 4.0 | 0.0503 | 0.0601 | 0.989 | 0.962 |
| 5.0 | 0.0203 | 0.0647 | 0.982 | 0.929 |
| 6.0 | 0.0152 | 0.0355 | 0.993 | 0.975 |
| 7.0 | 0.0109 | 0.0594 | 0.975 | 0.884 |
| 8.0 | 0.0103 | 0.0573 | 0.980 | 0.895 |

## Confusion matrix (held-out words)

Each **word** is one count. `B-` and `I-` are collapsed to the entity type (`700` and `mm` both count as `EGRESS_WIDTH`). `O` is “not an entity.”

![Held-out confusion matrix](ner_confusion.png)

Rows are what the answer key wanted. Columns are what the model tagged.

| expected \ predicted | `O` | `OCCUPANCY` | `EGRESS_WIDTH` | `FIRE_RATING` | `OCCUPANCY_LOAD` | `WINDOW` | `ROOM_TYPE` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `O` | 602 | 0 | 0 | 0 | 0 | 0 | 1 |
| `OCCUPANCY` | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| `EGRESS_WIDTH` | 0 | 0 | 110 | 0 | 0 | 0 | 0 |
| `FIRE_RATING` | 0 | 0 | 3 | 5 | 0 | 0 | 0 |
| `OCCUPANCY_LOAD` | 0 | 0 | 0 | 0 | 38 | 0 | 0 |
| `WINDOW` | 0 | 0 | 0 | 0 | 1 | 55 | 0 |
| `ROOM_TYPE` | 0 | 0 | 0 | 0 | 0 | 0 | 78 |


## Commands

```powershell
python spacial-permit-copilot\src\finetune\train_ner.py
python spacial-permit-copilot\src\eval\ner_train_panel.py
```

History: `ner_train_history.json`
