# NER eval panel — Block 2

Named-entity recognition: held-out eval (headline) plus the Unit A fixture. Fine-tune curves live in `ner_train_panel.md`.

## Vocabulary (read this first)

| Term | Meaning |
| --- | --- |
| **Held-out eval** | Extra tagged sentences with **different wording and numbers** than train. This is the serious score. |
| **Unit A fixture** | The original 12 plan-notes captions from the compliance test file. Easy / in-domain check. |
| **Expected** | Tags/entities the model **should** produce (answer key). |
| **Predicted** | What the **model actually** tagged. |
| **CORRECT / PARTIAL / WRONG** | All expected entities match / some match / none match. |
| **Token accuracy** | Word-tag match rate. Inflated by easy `O` words — not the headline. |
| **TP / FP / FN** | True positive / false positive / false negative **entity** counts. |

---

## What this stage does

NER reads **text about the plan** (not the PNG). It marks spans like `700 mm` → `EGRESS_WIDTH`, `bedroom` → `ROOM_TYPE`.

## Headline scores

| Split | Sentences | Entity F1 | P | R | Correct / partial / wrong |
| --- | ---: | ---: | ---: | ---: | --- |
| **Held-out** | 102 | **0.975** | 0.973 | 0.978 | 97 / 2 / 3 |
| Unit A fixture | 12 | 0.969 | 0.969 | 0.969 | 11 / 1 / 0 |

**Model:** `distilbert-base-uncased` → `C:\Code\Modern_AI\spacial-permit-copilot\ner_model`
**Train:** 160 sentences. Held-out uses different frames and numbers (`ner_heldout.json`).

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

## Held-out per label

| Label | P | R | F1 | TP FP FN |
| --- | ---: | ---: | ---: | --- |
| `OCCUPANCY` | 1.00 | 1.00 | 1.00 | 8 0 0 |
| `EGRESS_WIDTH` | 0.95 | 1.00 | 0.97 | 55 3 0 |
| `FIRE_RATING` | 1.00 | 0.25 | 0.40 | 1 0 3 |
| `OCCUPANCY_LOAD` | 1.00 | 1.00 | 1.00 | 19 0 0 |
| `WINDOW` | 0.94 | 0.94 | 0.94 | 16 1 1 |
| `ROOM_TYPE` | 0.99 | 1.00 | 0.99 | 78 1 0 |

## Held-out item list

| ID | Verdict | TP FP FN | Text |
| --- | --- | --- | --- |
| H001 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 720 mm . |
| H002 | **CORRECT** | 2 0 0 | Door into the bedroom is 720 mm in the clear . |
| H003 | **CORRECT** | 2 0 0 | Bathroom leaf is 720 mm wide . |
| H004 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 720 mm . |
| H005 | **CORRECT** | 1 0 0 | Field measure recorded 720 mm at D1 . |
| H006 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 760 mm . |
| H007 | **CORRECT** | 2 0 0 | Door into the bedroom is 760 mm in the clear . |
| H008 | **CORRECT** | 2 0 0 | Bathroom leaf is 760 mm wide . |
| H009 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 760 mm . |
| H010 | **CORRECT** | 1 0 0 | Field measure recorded 760 mm at D1 . |
| H011 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 820 mm . |
| H012 | **CORRECT** | 2 0 0 | Door into the bedroom is 820 mm in the clear . |
| H013 | **CORRECT** | 2 0 0 | Bathroom leaf is 820 mm wide . |
| H014 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 820 mm . |
| H015 | **CORRECT** | 1 0 0 | Field measure recorded 820 mm at D1 . |
| H016 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 830 mm . |
| H017 | **CORRECT** | 2 0 0 | Door into the bedroom is 830 mm in the clear . |
| H018 | **CORRECT** | 2 0 0 | Bathroom leaf is 830 mm wide . |
| H019 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 830 mm . |
| H020 | **CORRECT** | 1 0 0 | Field measure recorded 830 mm at D1 . |
| H021 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 870 mm . |
| H022 | **CORRECT** | 2 0 0 | Door into the bedroom is 870 mm in the clear . |
| H023 | **CORRECT** | 2 0 0 | Bathroom leaf is 870 mm wide . |
| H024 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 870 mm . |
| H025 | **CORRECT** | 1 0 0 | Field measure recorded 870 mm at D1 . |
| H026 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 920 mm . |
| H027 | **CORRECT** | 2 0 0 | Door into the bedroom is 920 mm in the clear . |
| H028 | **CORRECT** | 2 0 0 | Bathroom leaf is 920 mm wide . |
| H029 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 920 mm . |
| H030 | **CORRECT** | 1 0 0 | Field measure recorded 920 mm at D1 . |
| H031 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 1050 mm . |
| H032 | **CORRECT** | 2 0 0 | Door into the bedroom is 1050 mm in the clear . |
| H033 | **CORRECT** | 2 0 0 | Bathroom leaf is 1050 mm wide . |
| H034 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 1050 mm . |
| H035 | **CORRECT** | 1 0 0 | Field measure recorded 1050 mm at D1 . |
| H036 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 1150 mm . |
| H037 | **CORRECT** | 2 0 0 | Door into the bedroom is 1150 mm in the clear . |
| H038 | **CORRECT** | 2 0 0 | Bathroom leaf is 1150 mm wide . |
| H039 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 1150 mm . |
| H040 | **CORRECT** | 1 0 0 | Field measure recorded 1150 mm at D1 . |
| H041 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 1250 mm . |
| H042 | **CORRECT** | 2 0 0 | Door into the bedroom is 1250 mm in the clear . |
| H043 | **CORRECT** | 2 0 0 | Bathroom leaf is 1250 mm wide . |
| H044 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 1250 mm . |
| H045 | **CORRECT** | 1 0 0 | Field measure recorded 1250 mm at D1 . |
| H046 | **CORRECT** | 1 0 0 | Clear width at the unit exit is 1350 mm . |
| H047 | **CORRECT** | 2 0 0 | Door into the bedroom is 1350 mm in the clear . |
| H048 | **CORRECT** | 2 0 0 | Bathroom leaf is 1350 mm wide . |
| H049 | **CORRECT** | 3 0 0 | Opening from the hall toward the kitchen is 1350 mm . |
| H050 | **CORRECT** | 1 0 0 | Field measure recorded 1350 mm at D1 . |
| H051 | **CORRECT** | 2 0 0 | Escape sash area equals 0.55 m2 in the bedroom . |
| H052 | **CORRECT** | 2 0 0 | Escape sash area equals 0.58 m2 in the bedroom . |
| H053 | **CORRECT** | 2 0 0 | Escape sash area equals 0.70 m2 in the bedroom . |
| H054 | **CORRECT** | 2 0 0 | Escape sash area equals 0.82 m2 in the bedroom . |
| H055 | **PARTIAL** | 1 1 1 | Escape sash area equals 1.05 m2 in the bedroom . |
| H056 | **CORRECT** | 2 0 0 | Bedroom sash listed as 1500 x 1100 mm . |
| H057 | **CORRECT** | 2 0 0 | Living daylight glass is 1500 x 1100 mm . |
| H058 | **CORRECT** | 2 0 0 | Bedroom sash listed as 850 x 650 mm . |
| H059 | **CORRECT** | 2 0 0 | Living daylight glass is 850 x 650 mm . |
| H060 | **CORRECT** | 2 0 0 | Bedroom sash listed as 2000 x 1300 mm . |
| H061 | **PARTIAL** | 2 1 0 | Living daylight glass is 2000 x 1300 mm . |
| H062 | **CORRECT** | 2 0 0 | Bedroom sash listed as 750 x 800 mm . |
| H063 | **CORRECT** | 2 0 0 | Living daylight glass is 750 x 800 mm . |
| H064 | **CORRECT** | 2 0 0 | Bedroom sash listed as 1100 x 900 mm . |
| H065 | **CORRECT** | 2 0 0 | Living daylight glass is 1100 x 900 mm . |
| H066 | **CORRECT** | 2 0 0 | 14.40 m2 of bedroom counts toward occupant load . |
| H067 | **CORRECT** | 2 0 0 | Inspector sheet : bedroom area 14.40 m2 . |
| H068 | **CORRECT** | 2 0 0 | 20.00 m2 of living counts toward occupant load . |
| H069 | **CORRECT** | 2 0 0 | Inspector sheet : living area 20.00 m2 . |
| H070 | **CORRECT** | 2 0 0 | 10.80 m2 of kitchen counts toward occupant load . |
| H071 | **CORRECT** | 2 0 0 | Inspector sheet : kitchen area 10.80 m2 . |
| H072 | **CORRECT** | 2 0 0 | 2.80 m2 of hall counts toward occupant load . |
| H073 | **CORRECT** | 2 0 0 | Inspector sheet : hall area 2.80 m2 . |
| H074 | **CORRECT** | 2 0 0 | 5.10 m2 of bathroom counts toward occupant load . |
| H075 | **CORRECT** | 2 0 0 | Inspector sheet : bathroom area 5.10 m2 . |
| H076 | **CORRECT** | 2 0 0 | 22.50 m2 of living counts toward occupant load . |
| H077 | **CORRECT** | 2 0 0 | Inspector sheet : living area 22.50 m2 . |
| H078 | **CORRECT** | 1 0 0 | Sheet states occupant load 3 persons . |
| H079 | **CORRECT** | 1 0 0 | Sheet states occupant load 5 persons . |
| H080 | **CORRECT** | 1 0 0 | Sheet states occupant load 7 persons . |
| H081 | **CORRECT** | 1 0 0 | Sheet states occupant load 9 persons . |
| H082 | **CORRECT** | 1 0 0 | Sheet states occupant load 12 persons . |
| H083 | **CORRECT** | 1 0 0 | Sheet states occupant load 14 persons . |
| H084 | **CORRECT** | 2 0 0 | Occupancy group R-2 on storey 4 . |
| H085 | **CORRECT** | 2 0 0 | Occupancy group R-2 on storey 5 . |
| H086 | **CORRECT** | 2 0 0 | Occupancy group R-2 on storey 6 . |
| H087 | **CORRECT** | 1 0 0 | Fire-resistance period is 45 min . |
| H088 | **WRONG** | 0 1 1 | Fire-resistance period is 120 min . |
| H089 | **WRONG** | 0 1 1 | Fire-resistance period is 2 hour . |
| H090 | **WRONG** | 0 1 1 | Fire-resistance period is 15 min . |
| H091 | **CORRECT** | 2 0 0 | Bathroom window marked SIZE NOT NOTED on this sheet . |
| H092 | **CORRECT** | 1 0 0 | Revision cloud : SIZE NOT NOTED at W3 . |
| H093 | **CORRECT** | 2 0 0 | Private hall measures 1.10 m between walls . |
| H094 | **CORRECT** | 2 0 0 | Private hall measures 1.25 m between walls . |
| H095 | **CORRECT** | 2 0 0 | Private hall measures 1.35 m between walls . |
| H096 | **CORRECT** | 2 0 0 | Private hall measures 1.60 m between walls . |
| H097 | **CORRECT** | 1 0 0 | The bedroom is labeled on the plan . |
| H098 | **CORRECT** | 1 0 0 | The living is labeled on the plan . |
| H099 | **CORRECT** | 1 0 0 | The kitchen is labeled on the plan . |
| H100 | **CORRECT** | 1 0 0 | The bathroom is labeled on the plan . |
| H101 | **CORRECT** | 1 0 0 | The hall is labeled on the plan . |
| H102 | **CORRECT** | 5 0 0 | R-2 unit , storey 4 , occupant load 9 persons , hall 1.25 m . |

---

## Held-out misses (5) — token tables

### H055 — PARTIAL

> Escape sash area equals 1.05 m2 in the bedroom .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `1.05 m2` | `WINDOW` | `W1` |
| `bedroom` | `ROOM_TYPE` | `bedroom` |

**Predicted entities**

| text | label | entity_id |
| --- | --- | --- |
| `1.05` | `WINDOW` | `—` |
| `bedroom` | `ROOM_TYPE` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `Escape` | `O` | `O` | yes |
| 1 | `sash` | `O` | `O` | yes |
| 2 | `area` | `O` | `O` | yes |
| 3 | `equals` | `O` | `O` | yes |
| 4 | `1.05` | `B-WINDOW` | `B-WINDOW` | yes |
| 5 | `m2` | `I-WINDOW` | `I-OCCUPANCY_LOAD` | **no** |
| 6 | `in` | `O` | `O` | yes |
| 7 | `the` | `O` | `O` | yes |
| 8 | `bedroom` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 9 | `.` | `O` | `O` | yes |

---

### H061 — PARTIAL

> Living daylight glass is 2000 x 1300 mm .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `living` | `ROOM_TYPE` | `living` |
| `2000 x 1300 mm` | `WINDOW` | `W` |

**Predicted entities**

| text | label | entity_id |
| --- | --- | --- |
| `Living` | `ROOM_TYPE` | `—` |
| `daylight` | `ROOM_TYPE` | `—` |
| `2000 x 1300 mm` | `WINDOW` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `Living` | `B-ROOM_TYPE` | `B-ROOM_TYPE` | yes |
| 1 | `daylight` | `O` | `B-ROOM_TYPE` | **no** |
| 2 | `glass` | `O` | `O` | yes |
| 3 | `is` | `O` | `O` | yes |
| 4 | `2000` | `B-WINDOW` | `B-WINDOW` | yes |
| 5 | `x` | `I-WINDOW` | `I-WINDOW` | yes |
| 6 | `1300` | `I-WINDOW` | `I-WINDOW` | yes |
| 7 | `mm` | `I-WINDOW` | `I-WINDOW` | yes |
| 8 | `.` | `O` | `O` | yes |

---

### H088 — WRONG

> Fire-resistance period is 120 min .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `120 min` | `FIRE_RATING` | `wall` |

**Predicted entities**

| text | label | entity_id |
| --- | --- | --- |
| `120` | `EGRESS_WIDTH` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `Fire-resistance` | `O` | `O` | yes |
| 1 | `period` | `O` | `O` | yes |
| 2 | `is` | `O` | `O` | yes |
| 3 | `120` | `B-FIRE_RATING` | `B-EGRESS_WIDTH` | **no** |
| 4 | `min` | `I-FIRE_RATING` | `I-FIRE_RATING` | yes |
| 5 | `.` | `O` | `O` | yes |

---

### H089 — WRONG

> Fire-resistance period is 2 hour .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `2 hour` | `FIRE_RATING` | `wall` |

**Predicted entities**

| text | label | entity_id |
| --- | --- | --- |
| `2` | `EGRESS_WIDTH` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `Fire-resistance` | `O` | `O` | yes |
| 1 | `period` | `O` | `O` | yes |
| 2 | `is` | `O` | `O` | yes |
| 3 | `2` | `B-FIRE_RATING` | `B-EGRESS_WIDTH` | **no** |
| 4 | `hour` | `I-FIRE_RATING` | `I-FIRE_RATING` | yes |
| 5 | `.` | `O` | `O` | yes |

---

### H090 — WRONG

> Fire-resistance period is 15 min .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `15 min` | `FIRE_RATING` | `wall` |

**Predicted entities**

| text | label | entity_id |
| --- | --- | --- |
| `15` | `EGRESS_WIDTH` | `—` |

**Token-by-token (word level)**

DistilBERT sees **subwords** internally; we show **one tag per word** (first subword wins). `O` = not an entity.

| # | word | expected tag | predicted tag | tag match? |
| ---: | --- | --- | --- | --- |
| 0 | `Fire-resistance` | `O` | `O` | yes |
| 1 | `period` | `O` | `O` | yes |
| 2 | `is` | `O` | `O` | yes |
| 3 | `15` | `B-FIRE_RATING` | `B-EGRESS_WIDTH` | **no** |
| 4 | `min` | `I-FIRE_RATING` | `I-FIRE_RATING` | yes |
| 5 | `.` | `O` | `O` | yes |

---

---

## Unit A fixture (12 captions)

### G01 — CORRECT

**Question:** Does this unit's exit door meet the dwelling-unit exit clear-width rule?

**Compliance answer (context only):** `fail`

> G01 : plan notes mention 700 mm .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `700 mm` | `EGRESS_WIDTH` | `D1` |

**Predicted entities**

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

---

### G02 — PARTIAL

**Question:** Does the bedroom emergency-escape window meet the net clear area rule?

**Compliance answer (context only):** `pass`

> G02 : plan notes mention 0.63 m2 , bedroom .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `0.63 m2` | `WINDOW` | `W1` |
| `bedroom` | `ROOM_TYPE` | `bedroom` |

**Predicted entities**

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

---

### G03 — CORRECT

**Question:** Does the bedroom emergency-escape window meet the minimum clear width and height?

**Compliance answer (context only):** `pass`

> G03 : plan notes mention 900 x 700 mm , bedroom .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `900 x 700 mm` | `WINDOW` | `W1` |
| `bedroom` | `ROOM_TYPE` | `bedroom` |

**Predicted entities**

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

---

### G04 — CORRECT

**Question:** Does the living-room glazing meet the daylight rule?

**Compliance answer (context only):** `pass`

> G04 : plan notes mention living , 19.68 m2 , 1800 x 1200 mm .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `living` | `ROOM_TYPE` | `living` |
| `19.68 m2` | `OCCUPANCY_LOAD` | `living` |
| `1800 x 1200 mm` | `WINDOW` | `W2` |

**Predicted entities**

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

---

### G05 — CORRECT

**Question:** Is an emergency escape opening required in the bedroom, and is one provided?

**Compliance answer (context only):** `pass`

> G05 : plan notes mention R-2 , bedroom , storey 2 .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `R-2` | `OCCUPANCY` | `unit_a` |
| `bedroom` | `ROOM_TYPE` | `bedroom` |
| `storey 2` | `OCCUPANCY` | `unit_a` |

**Predicted entities**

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

---

### G06 — CORRECT

**Question:** Does the door from the hall into the bedroom meet the habitable-room door width rule?

**Compliance answer (context only):** `pass`

> G06 : plan notes mention hall , bedroom , 800 mm .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `hall` | `ROOM_TYPE` | `hall` |
| `bedroom` | `ROOM_TYPE` | `bedroom` |
| `800 mm` | `EGRESS_WIDTH` | `D2` |

**Predicted entities**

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

---

### G07 — CORRECT

**Question:** Does the bathroom door meet the bathroom door width rule?

**Compliance answer (context only):** `pass`

> G07 : plan notes mention 700 mm , bathroom .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `700 mm` | `EGRESS_WIDTH` | `D3` |
| `bathroom` | `ROOM_TYPE` | `bathroom` |

**Predicted entities**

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

---

### G08 — CORRECT

**Question:** Does the hall-to-kitchen cased opening meet the exit-access opening width rule?

**Compliance answer (context only):** `pass`

> G08 : plan notes mention hall , kitchen , 900 mm .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `hall` | `ROOM_TYPE` | `hall` |
| `kitchen` | `ROOM_TYPE` | `kitchen` |
| `900 mm` | `EGRESS_WIDTH` | `O1` |

**Predicted entities**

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

---

### G09 — CORRECT

**Question:** Does the private hall meet the dwelling-unit hall width rule?

**Compliance answer (context only):** `pass`

> G09 : plan notes mention hall , 1.40 m .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `hall` | `ROOM_TYPE` | `hall` |
| `1.40 m` | `EGRESS_WIDTH` | `hall` |

**Predicted entities**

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

---

### G10 — CORRECT

**Question:** What is the occupant load of this dwelling unit?

**Compliance answer (context only):** `6 persons`

> G10 : plan notes mention bedroom , 13.12 m2 , living , 19.68 m2 , kitchen , 11.52 m2 , hall , 3.36 m2 .

**Expected entities**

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

**Predicted entities**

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

---

### G11 — CORRECT

**Question:** Is a second unit exit required?

**Compliance answer (context only):** `pass`

> G11 : plan notes mention 6 persons .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `6 persons` | `OCCUPANCY_LOAD` | `unit_a` |

**Predicted entities**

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

---

### G12 — CORRECT

**Question:** Does the bathroom meet the ventilation rule?

**Compliance answer (context only):** `undetermined`

> G12 : plan notes mention bathroom , SIZE NOT NOTED .

**Expected entities**

| text | label | entity_id |
| --- | --- | --- |
| `bathroom` | `ROOM_TYPE` | `bathroom` |
| `SIZE NOT NOTED` | `WINDOW` | `W3` |

**Predicted entities**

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

---

## Files

| File | Purpose |
| --- | --- |
| `data/eval/ner_train_panel.md` | Fine-tune curves and epoch metrics |
| `data/eval/ner_heldout.json` | Held-out sentences + tags |
| `data/eval/golden.json` | Unit A questions + `extract_spans` |
| `ner_model/` | Fine-tuned DistilBERT weights |
| `data/eval/ner_eval_panel.md` | This document |

## Commands

```powershell
python spacial-permit-copilot\src\finetune\train_ner.py
python spacial-permit-copilot\src\eval\ner_train_panel.py
python spacial-permit-copilot\src\eval\ner_panel.py
python spacial-permit-copilot\src\eval\ner_f1.py
```
