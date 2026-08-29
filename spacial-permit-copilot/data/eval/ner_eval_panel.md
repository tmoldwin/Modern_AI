# NER eval panel — Block 2 (Unit A)

Full writeup for **named-entity recognition**: what we tag, how token labels work, and all 12 test-set items with **reference (expected) vs predicted** entities.

## Vocabulary (read this first)

| Term | Meaning |
| --- | --- |
| **Test set file** | `data/eval/golden.json` — the filename is legacy; it holds the 12 reference questions, pass/fail answers, and entity spans we score against. |
| **Reference answer** | What we **know is correct** because a human wrote it in the test set. Same idea as an answer key. |
| **Expected** | Same as reference — the tags/entities the model **should** produce. |
| **Predicted** | What the **model actually** tagged. |
| **CORRECT** | Every expected entity matched; no extra junk. |
| **PARTIAL** | Some expected entities matched; some missed or extra. |
| **WRONG** | No expected entity matched correctly. |
| **Test set** | 12 questions (G01–G12) with reference pass/fail answers and reference entity spans. |
| **Eval sentence** | Short plan-notes text we feed the NER model. It lists the reference spans only — not the question. |
| **TP / FP / FN** | True positive / false positive / false negative **entity** counts (not tokens). |

---

## What this stage does

NER reads **text about the plan** (not the PNG). It marks spans like `700 mm` → `EGRESS_WIDTH`, `bedroom` → `ROOM_TYPE`.

Downstream, those entities feed the agent/RAG. Today we still load `unit_a_facts.json` directly; NER is the specialist extractor we are training to replace hand-entered facts.

## Is it token-by-token?

**Yes — at the word level, with BIO tags.**

| Piece | What it means |
| --- | --- |
| **Word** | Split on spaces: `700`, `mm`, `bedroom` |
| **B-*** | **B**eginning of an entity span |
| **I-*** | **I**nside the same span |
| **O** | **O**utside any entity |

Example: `700 mm` as egress width → `700` = `B-EGRESS_WIDTH`, `mm` = `I-EGRESS_WIDTH`.

**Under the hood:** DistilBERT tokenizes into **subwords**. The model predicts a label per subword; we take the **first subword** of each word as the word tag.

**Model:** `distilbert-base-uncased` fine-tuned → `C:\Code\Modern_AI\spacial-permit-copilot\ner_model`
**Train:** 130 synthetic sentences (`data/eval/ner_train_preview.json`)
**Eval:** 12 plan-notes captions from `data/eval/golden.json` (`extract_spans`). The question is scored separately in RAG; it is not NER input.

## Entity labels

| Label | Meaning | Example span |
| --- | --- | --- |
| `OCCUPANCY` | AEC entity type | `R-2, storey 2` |
| `EGRESS_WIDTH` | AEC entity type | `700 mm, 1.40 m` |
| `FIRE_RATING` | AEC entity type | `60 min` |
| `OCCUPANCY_LOAD` | AEC entity type | `19.68 m2, 6 persons` |
| `WINDOW` | AEC entity type | `0.63 m2, 900 x 700 mm` |
| `ROOM_TYPE` | AEC entity type | `bedroom, hall` |

Full BIO label set (13 tags): `O, B-OCCUPANCY, I-OCCUPANCY, B-EGRESS_WIDTH, I-EGRESS_WIDTH` …

## Scoring

We score **entities**, not individual tokens:

- An entity counts as correct only if **text + label** both match the reference (after normalizing m²→m2, spacing).
- **Precision** = correct predictions ÷ all predictions
- **Recall** = correct predictions ÷ all reference entities
- **F1** = harmonic mean of precision and recall

Token accuracy per sentence is shown for debugging but is **not** the headline metric.

---

## Summary (all 12 test items)

| Metric | Value |
| --- | --- |
| Entity micro-F1 | **0.969** |
| Precision | 0.969 |
| Recall | 0.969 |
| TP / FP / FN (entities) | 31 / 1 / 1 |
| Items CORRECT / PARTIAL / WRONG | 11 / 1 / 0 |

| ID | Verdict | Expected entities | Predicted entities | TP FP FN | Token acc |
| --- | --- | ---: | ---: | --- | --- |
| G01 | **CORRECT** | 1 | 1 | 1 0 0 | 8/8 (100%) |
| G02 | **PARTIAL** | 2 | 2 | 1 1 1 | 9/10 (90%) |
| G03 | **CORRECT** | 2 | 2 | 2 0 0 | 12/12 (100%) |
| G04 | **CORRECT** | 3 | 3 | 3 0 0 | 15/15 (100%) |
| G05 | **CORRECT** | 3 | 3 | 3 0 0 | 12/12 (100%) |
| G06 | **CORRECT** | 3 | 3 | 3 0 0 | 12/12 (100%) |
| G07 | **CORRECT** | 2 | 2 | 2 0 0 | 10/10 (100%) |
| G08 | **CORRECT** | 3 | 3 | 3 0 0 | 12/12 (100%) |
| G09 | **CORRECT** | 2 | 2 | 2 0 0 | 10/10 (100%) |
| G10 | **CORRECT** | 8 | 8 | 8 0 0 | 25/25 (100%) |
| G11 | **CORRECT** | 1 | 1 | 1 0 0 | 8/8 (100%) |
| G12 | **CORRECT** | 2 | 2 | 2 0 0 | 11/11 (100%) |

---

## Per-item detail

### G01 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `fail`

**Question:** Does this unit's exit door meet the dwelling-unit exit clear-width rule?

**Eval sentence** (plan notes only; question is not tagged):

> G01 : plan notes mention 700 mm .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `700 mm` | `EGRESS_WIDTH` | `D1` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `700 mm` | `EGRESS_WIDTH` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G01` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `700` | `B-EGRESS_WIDTH` | `B-EGRESS_WIDTH` | yes |
| 6 | `mm` | `I-EGRESS_WIDTH` | `I-EGRESS_WIDTH` | yes |
| 7 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `700 mm`/EGRESS_WIDTH

---

### G02 — PARTIAL

**Reference compliance answer** (pass/fail for this question, context only): `pass`

**Question:** Does the bedroom emergency-escape window meet the net clear area rule?

**Eval sentence** (plan notes only; question is not tagged):

> G02 : plan notes mention 0.63 m2 , bedroom .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `0.63 m2` | `WINDOW` | `W1` |
| `bedroom` | `ROOM_TYPE` | `bedroom` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `0.63` | `WINDOW` | `—` |
| `bedroom` | `ROOM_TYPE` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G02` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `0.63` | `B-WINDOW` | `B-WINDOW` | yes |
| 6 | `m2` | `I-WINDOW` | `I-OCCUPANCY_LOAD` | **no** |
| 7 | `,` | `O` | `O` | yes |
| 8 | `bedroom` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 9 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `bedroom`/ROOM_TYPE
- Missed reference: `0.63 m2`/WINDOW
- Extra (not in reference): `0.63`/WINDOW

---

### G03 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `pass`

**Question:** Does the bedroom emergency-escape window meet the minimum clear width and height?

**Eval sentence** (plan notes only; question is not tagged):

> G03 : plan notes mention 900 x 700 mm , bedroom .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `900 x 700 mm` | `WINDOW` | `W1` |
| `bedroom` | `ROOM_TYPE` | `bedroom` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `900 x 700 mm` | `WINDOW` | `—` |
| `bedroom` | `ROOM_TYPE` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G03` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `900` | `B-WINDOW` | `B-WINDOW` | yes |
| 6 | `x` | `I-WINDOW` | `I-WINDOW` | yes |
| 7 | `700` | `I-WINDOW` | `I-WINDOW` | yes |
| 8 | `mm` | `I-WINDOW` | `I-WINDOW` | yes |
| 9 | `,` | `O` | `O` | yes |
| 10 | `bedroom` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 11 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `900 x 700 mm`/WINDOW, `bedroom`/ROOM_TYPE

---

### G04 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `pass`

**Question:** Does the living-room glazing meet the daylight rule?

**Eval sentence** (plan notes only; question is not tagged):

> G04 : plan notes mention living , 19.68 m2 , 1800 x 1200 mm .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `living` | `ROOM_TYPE` | `living` |
| `19.68 m2` | `OCCUPANCY_LOAD` | `living` |
| `1800 x 1200 mm` | `WINDOW` | `W2` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `living` | `ROOM_TYPE` | `—` |
| `19.68 m2` | `OCCUPANCY_LOAD` | `—` |
| `1800 x 1200 mm` | `WINDOW` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G04` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `living` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 6 | `,` | `O` | `O` | yes |
| 7 | `19.68` | `B-OCCUPANCY_LOAD` | `B-OCCUPANCY_LOAD` | yes |
| 8 | `m2` | `I-OCCUPANCY_LOAD` | `I-OCCUPANCY_LOAD` | yes |
| 9 | `,` | `O` | `O` | yes |
| 10 | `1800` | `B-WINDOW` | `B-WINDOW` | yes |
| 11 | `x` | `I-WINDOW` | `I-WINDOW` | yes |
| 12 | `1200` | `I-WINDOW` | `I-WINDOW` | yes |
| 13 | `mm` | `I-WINDOW` | `I-WINDOW` | yes |
| 14 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `living`/ROOM_TYPE, `19.68 m2`/OCCUPANCY_LOAD, `1800 x 1200 mm`/WINDOW

---

### G05 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `pass`

**Question:** Is an emergency escape opening required in the bedroom, and is one provided?

**Eval sentence** (plan notes only; question is not tagged):

> G05 : plan notes mention R-2 , bedroom , storey 2 .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `R-2` | `OCCUPANCY` | `unit_a` |
| `bedroom` | `ROOM_TYPE` | `bedroom` |
| `storey 2` | `OCCUPANCY` | `unit_a` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `R-2` | `OCCUPANCY` | `—` |
| `bedroom` | `ROOM_TYPE` | `—` |
| `storey 2` | `OCCUPANCY` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G05` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `R-2` | `B-OCCUPANCY` | `B-OCCUPANCY` | yes |
| 6 | `,` | `O` | `O` | yes |
| 7 | `bedroom` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 8 | `,` | `O` | `O` | yes |
| 9 | `storey` | `B-OCCUPANCY` | `B-OCCUPANCY` | yes |
| 10 | `2` | `I-OCCUPANCY` | `I-OCCUPANCY` | yes |
| 11 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `R-2`/OCCUPANCY, `bedroom`/ROOM_TYPE, `storey 2`/OCCUPANCY

---

### G06 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `pass`

**Question:** Does the door from the hall into the bedroom meet the habitable-room door width rule?

**Eval sentence** (plan notes only; question is not tagged):

> G06 : plan notes mention hall , bedroom , 800 mm .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `hall` | `ROOM_TYPE` | `hall` |
| `bedroom` | `ROOM_TYPE` | `bedroom` |
| `800 mm` | `EGRESS_WIDTH` | `D2` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `hall` | `ROOM_TYPE` | `—` |
| `bedroom` | `ROOM_TYPE` | `—` |
| `800 mm` | `EGRESS_WIDTH` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G06` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `hall` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 6 | `,` | `O` | `O` | yes |
| 7 | `bedroom` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 8 | `,` | `O` | `O` | yes |
| 9 | `800` | `B-EGRESS_WIDTH` | `B-EGRESS_WIDTH` | yes |
| 10 | `mm` | `I-EGRESS_WIDTH` | `I-EGRESS_WIDTH` | yes |
| 11 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `hall`/ROOM_TYPE, `bedroom`/ROOM_TYPE, `800 mm`/EGRESS_WIDTH

---

### G07 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `pass`

**Question:** Does the bathroom door meet the bathroom door width rule?

**Eval sentence** (plan notes only; question is not tagged):

> G07 : plan notes mention 700 mm , bathroom .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `700 mm` | `EGRESS_WIDTH` | `D3` |
| `bathroom` | `ROOM_TYPE` | `bathroom` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `700 mm` | `EGRESS_WIDTH` | `—` |
| `bathroom` | `ROOM_TYPE` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G07` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `700` | `B-EGRESS_WIDTH` | `B-EGRESS_WIDTH` | yes |
| 6 | `mm` | `I-EGRESS_WIDTH` | `I-EGRESS_WIDTH` | yes |
| 7 | `,` | `O` | `O` | yes |
| 8 | `bathroom` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 9 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `700 mm`/EGRESS_WIDTH, `bathroom`/ROOM_TYPE

---

### G08 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `pass`

**Question:** Does the hall-to-kitchen cased opening meet the exit-access opening width rule?

**Eval sentence** (plan notes only; question is not tagged):

> G08 : plan notes mention hall , kitchen , 900 mm .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `hall` | `ROOM_TYPE` | `hall` |
| `kitchen` | `ROOM_TYPE` | `kitchen` |
| `900 mm` | `EGRESS_WIDTH` | `O1` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `hall` | `ROOM_TYPE` | `—` |
| `kitchen` | `ROOM_TYPE` | `—` |
| `900 mm` | `EGRESS_WIDTH` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G08` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `hall` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 6 | `,` | `O` | `O` | yes |
| 7 | `kitchen` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 8 | `,` | `O` | `O` | yes |
| 9 | `900` | `B-EGRESS_WIDTH` | `B-EGRESS_WIDTH` | yes |
| 10 | `mm` | `I-EGRESS_WIDTH` | `I-EGRESS_WIDTH` | yes |
| 11 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `hall`/ROOM_TYPE, `kitchen`/ROOM_TYPE, `900 mm`/EGRESS_WIDTH

---

### G09 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `pass`

**Question:** Does the private hall meet the dwelling-unit hall width rule?

**Eval sentence** (plan notes only; question is not tagged):

> G09 : plan notes mention hall , 1.40 m .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `hall` | `ROOM_TYPE` | `hall` |
| `1.40 m` | `EGRESS_WIDTH` | `hall` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `hall` | `ROOM_TYPE` | `—` |
| `1.40 m` | `EGRESS_WIDTH` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G09` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `hall` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 6 | `,` | `O` | `O` | yes |
| 7 | `1.40` | `B-EGRESS_WIDTH` | `B-EGRESS_WIDTH` | yes |
| 8 | `m` | `I-EGRESS_WIDTH` | `I-EGRESS_WIDTH` | yes |
| 9 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `hall`/ROOM_TYPE, `1.40 m`/EGRESS_WIDTH

---

### G10 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `6 persons`

**Question:** What is the occupant load of this dwelling unit?

**Eval sentence** (plan notes only; question is not tagged):

> G10 : plan notes mention bedroom , 13.12 m2 , living , 19.68 m2 , kitchen , 11.52 m2 , hall , 3.36 m2 .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `bedroom` | `ROOM_TYPE` | `bedroom` |
| `13.12 m2` | `OCCUPANCY_LOAD` | `bedroom` |
| `living` | `ROOM_TYPE` | `living` |
| `19.68 m2` | `OCCUPANCY_LOAD` | `living` |
| `kitchen` | `ROOM_TYPE` | `kitchen` |
| `11.52 m2` | `OCCUPANCY_LOAD` | `kitchen` |
| `hall` | `ROOM_TYPE` | `hall` |
| `3.36 m2` | `OCCUPANCY_LOAD` | `hall` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `bedroom` | `ROOM_TYPE` | `—` |
| `13.12 m2` | `OCCUPANCY_LOAD` | `—` |
| `living` | `ROOM_TYPE` | `—` |
| `19.68 m2` | `OCCUPANCY_LOAD` | `—` |
| `kitchen` | `ROOM_TYPE` | `—` |
| `11.52 m2` | `OCCUPANCY_LOAD` | `—` |
| `hall` | `ROOM_TYPE` | `—` |
| `3.36 m2` | `OCCUPANCY_LOAD` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G10` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `bedroom` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 6 | `,` | `O` | `O` | yes |
| 7 | `13.12` | `B-OCCUPANCY_LOAD` | `B-OCCUPANCY_LOAD` | yes |
| 8 | `m2` | `I-OCCUPANCY_LOAD` | `I-OCCUPANCY_LOAD` | yes |
| 9 | `,` | `O` | `O` | yes |
| 10 | `living` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 11 | `,` | `O` | `O` | yes |
| 12 | `19.68` | `B-OCCUPANCY_LOAD` | `B-OCCUPANCY_LOAD` | yes |
| 13 | `m2` | `I-OCCUPANCY_LOAD` | `I-OCCUPANCY_LOAD` | yes |
| 14 | `,` | `O` | `O` | yes |
| 15 | `kitchen` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 16 | `,` | `O` | `O` | yes |
| 17 | `11.52` | `B-OCCUPANCY_LOAD` | `B-OCCUPANCY_LOAD` | yes |
| 18 | `m2` | `I-OCCUPANCY_LOAD` | `I-OCCUPANCY_LOAD` | yes |
| 19 | `,` | `O` | `O` | yes |
| 20 | `hall` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 21 | `,` | `O` | `O` | yes |
| 22 | `3.36` | `B-OCCUPANCY_LOAD` | `B-OCCUPANCY_LOAD` | yes |
| 23 | `m2` | `I-OCCUPANCY_LOAD` | `I-OCCUPANCY_LOAD` | yes |
| 24 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `bedroom`/ROOM_TYPE, `13.12 m2`/OCCUPANCY_LOAD, `living`/ROOM_TYPE, `19.68 m2`/OCCUPANCY_LOAD, `kitchen`/ROOM_TYPE, `11.52 m2`/OCCUPANCY_LOAD, `hall`/ROOM_TYPE, `3.36 m2`/OCCUPANCY_LOAD

---

### G11 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `pass`

**Question:** Is a second unit exit required?

**Eval sentence** (plan notes only; question is not tagged):

> G11 : plan notes mention 6 persons .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `6 persons` | `OCCUPANCY_LOAD` | `unit_a` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `6 persons` | `OCCUPANCY_LOAD` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G11` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `6` | `B-OCCUPANCY_LOAD` | `B-OCCUPANCY_LOAD` | yes |
| 6 | `persons` | `I-OCCUPANCY_LOAD` | `I-OCCUPANCY_LOAD` | yes |
| 7 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `6 persons`/OCCUPANCY_LOAD

---

### G12 — CORRECT

**Reference compliance answer** (pass/fail for this question, context only): `undetermined`

**Question:** Does the bathroom meet the ventilation rule?

**Eval sentence** (plan notes only; question is not tagged):

> G12 : plan notes mention bathroom , SIZE NOT NOTED .

**Expected entities (reference / answer key)**

| text | label | entity_id |
| --- | --- | --- |
| `bathroom` | `ROOM_TYPE` | `bathroom` |
| `SIZE NOT NOTED` | `WINDOW` | `W3` |

**Predicted entities (model output)**

| text | label | entity_id |
| --- | --- | --- |
| `bathroom` | `ROOM_TYPE` | `—` |
| `SIZE NOT NOTED` | `WINDOW` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `G12` | `O` | `O` | yes |
| 1 | `:` | `O` | `O` | yes |
| 2 | `plan` | `O` | `O` | yes |
| 3 | `notes` | `O` | `O` | yes |
| 4 | `mention` | `O` | `O` | yes |
| 5 | `bathroom` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 6 | `,` | `O` | `O` | yes |
| 7 | `SIZE` | `B-WINDOW` | `B-WINDOW` | yes |
| 8 | `NOT` | `I-WINDOW` | `I-WINDOW` | yes |
| 9 | `NOTED` | `I-WINDOW` | `I-WINDOW` | yes |
| 10 | `.` | `O` | `O` | yes |

**Entity match breakdown**

- Matched reference: `bathroom`/ROOM_TYPE, `SIZE NOT NOTED`/WINDOW

---

## Common failure modes (this run)

| Pattern | Example |
| --- | --- |
| Span drops the unit | G02: `0.63 m2` predicted as `0.63` only |

## Files

| File | Purpose |
| --- | --- |
| `data/eval/golden.json` | Reference test set: questions, verdicts, `extract_spans` |
| `data/eval/ner_train_preview.json` | Synthetic train sentences + tags |
| `ner_model/` | Fine-tuned DistilBERT weights |
| `data/eval/ner_eval_panel.md` | This document |
| `data/eval/ner_f1_results.json` | Machine-readable scores |

## Commands

```powershell
python spacial-permit-copilot\src\finetune\train_ner.py
python spacial-permit-copilot\src\eval\ner_panel.py
python spacial-permit-copilot\src\eval\ner_f1.py
```
