# NER F1

**Model:** `ner_model` (DistilBERT token classification).

Headline score is **held-out** (different wording than train). Unit A is a small fixture check, not the serious eval.

## Held-out (serious eval)

**Sentences:** 102. **Entity micro-F1:** 0.975 (P=0.973, R=0.978; tp=177 fp=5 fn=4).
**Items:** 97 correct / 2 partial / 3 wrong.

| Label | P | R | F1 | TP FP FN |
| --- | ---: | ---: | ---: | --- |
| `OCCUPANCY` | 1.00 | 1.00 | 1.00 | 8 0 0 |
| `EGRESS_WIDTH` | 0.95 | 1.00 | 0.97 | 55 3 0 |
| `FIRE_RATING` | 1.00 | 0.25 | 0.40 | 1 0 3 |
| `OCCUPANCY_LOAD` | 1.00 | 1.00 | 1.00 | 19 0 0 |
| `WINDOW` | 0.94 | 0.94 | 0.94 | 16 1 1 |
| `ROOM_TYPE` | 0.99 | 1.00 | 0.99 | 78 1 0 |

**Misses (5):**

### H055 — PARTIAL

**Text:** Escape sash area equals 1.05 m2 in the bedroom .

**Expected:** [{'text': '1.05 m2', 'label': 'WINDOW', 'entity_id': 'W1'}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'entity_id': 'bedroom'}]

**Predicted:** [{'text': '1.05', 'label': 'WINDOW', 'start_word': 4}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 8}]

### H061 — PARTIAL

**Text:** Living daylight glass is 2000 x 1300 mm .

**Expected:** [{'text': 'living', 'label': 'ROOM_TYPE', 'entity_id': 'living'}, {'text': '2000 x 1300 mm', 'label': 'WINDOW', 'entity_id': 'W'}]

**Predicted:** [{'text': 'Living', 'label': 'ROOM_TYPE', 'start_word': 0}, {'text': 'daylight', 'label': 'ROOM_TYPE', 'start_word': 1}, {'text': '2000 x 1300 mm', 'label': 'WINDOW', 'start_word': 4}]

### H088 — WRONG

**Text:** Fire-resistance period is 120 min .

**Expected:** [{'text': '120 min', 'label': 'FIRE_RATING', 'entity_id': 'wall'}]

**Predicted:** [{'text': '120', 'label': 'EGRESS_WIDTH', 'start_word': 3}]

### H089 — WRONG

**Text:** Fire-resistance period is 2 hour .

**Expected:** [{'text': '2 hour', 'label': 'FIRE_RATING', 'entity_id': 'wall'}]

**Predicted:** [{'text': '2', 'label': 'EGRESS_WIDTH', 'start_word': 3}]

### H090 — WRONG

**Text:** Fire-resistance period is 15 min .

**Expected:** [{'text': '15 min', 'label': 'FIRE_RATING', 'entity_id': 'wall'}]

**Predicted:** [{'text': '15', 'label': 'EGRESS_WIDTH', 'start_word': 3}]

## Unit A fixture (12 captions)

**Sentences:** 12. **Entity micro-F1:** 0.969 (P=0.969, R=0.969; tp=31 fp=1 fn=1).
**Items:** 11 correct / 1 partial / 0 wrong.

| Label | P | R | F1 | TP FP FN |
| --- | ---: | ---: | ---: | --- |
| `OCCUPANCY` | 1.00 | 1.00 | 1.00 | 2 0 0 |
| `EGRESS_WIDTH` | 1.00 | 1.00 | 1.00 | 5 0 0 |
| `FIRE_RATING` | 0.00 | 0.00 | 0.00 | 0 0 0 |
| `OCCUPANCY_LOAD` | 1.00 | 1.00 | 1.00 | 6 0 0 |
| `WINDOW` | 0.75 | 0.75 | 0.75 | 3 1 1 |
| `ROOM_TYPE` | 1.00 | 1.00 | 1.00 | 15 0 0 |

**Misses (1):**

### G02 — PARTIAL

**Text:** G02 : plan notes mention 0.63 m2 , bedroom .

**Expected:** [{'text': '0.63 m2', 'label': 'WINDOW', 'entity_id': 'W1'}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'entity_id': 'bedroom'}]

**Predicted:** [{'text': '0.63', 'label': 'WINDOW', 'start_word': 5}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 8}]
