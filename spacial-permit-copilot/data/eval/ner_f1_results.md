# NER F1 (Unit A reference captions)

**Model:** `ner_model` (DistilBERT token classification).
**Entity micro-F1:** 0.969 (P=0.969, R=0.969; tp=31 fp=1 fn=1).

Reference entities come from `golden.json` → `extract_spans` (text NER, not the PNG).
See `ner_eval_panel.md` for vocabulary and full token tables.

## G01 — OK

**Text:** G01 : plan notes mention 700 mm .

**Expected:** [{'text': '700 mm', 'label': 'EGRESS_WIDTH', 'entity_id': 'D1'}]

**Predicted:** [{'text': '700 mm', 'label': 'EGRESS_WIDTH', 'start_word': 5}]

## G02 — MISS

**Text:** G02 : plan notes mention 0.63 m2 , bedroom .

**Expected:** [{'text': '0.63 m2', 'label': 'WINDOW', 'entity_id': 'W1'}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'entity_id': 'bedroom'}]

**Predicted:** [{'text': '0.63', 'label': 'WINDOW', 'start_word': 5}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 8}]

## G03 — OK

**Text:** G03 : plan notes mention 900 x 700 mm , bedroom .

**Expected:** [{'text': '900 x 700 mm', 'label': 'WINDOW', 'entity_id': 'W1'}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'entity_id': 'bedroom'}]

**Predicted:** [{'text': '900 x 700 mm', 'label': 'WINDOW', 'start_word': 5}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 10}]

## G04 — OK

**Text:** G04 : plan notes mention living , 19.68 m2 , 1800 x 1200 mm .

**Expected:** [{'text': 'living', 'label': 'ROOM_TYPE', 'entity_id': 'living'}, {'text': '19.68 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'living'}, {'text': '1800 x 1200 mm', 'label': 'WINDOW', 'entity_id': 'W2'}]

**Predicted:** [{'text': 'living', 'label': 'ROOM_TYPE', 'start_word': 5}, {'text': '19.68 m2', 'label': 'OCCUPANCY_LOAD', 'start_word': 7}, {'text': '1800 x 1200 mm', 'label': 'WINDOW', 'start_word': 10}]

## G05 — OK

**Text:** G05 : plan notes mention R-2 , bedroom , storey 2 .

**Expected:** [{'text': 'R-2', 'label': 'OCCUPANCY', 'entity_id': 'unit_a'}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'entity_id': 'bedroom'}, {'text': 'storey 2', 'label': 'OCCUPANCY', 'entity_id': 'unit_a'}]

**Predicted:** [{'text': 'R-2', 'label': 'OCCUPANCY', 'start_word': 5}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 7}, {'text': 'storey 2', 'label': 'OCCUPANCY', 'start_word': 9}]

## G06 — OK

**Text:** G06 : plan notes mention hall , bedroom , 800 mm .

**Expected:** [{'text': 'hall', 'label': 'ROOM_TYPE', 'entity_id': 'hall'}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'entity_id': 'bedroom'}, {'text': '800 mm', 'label': 'EGRESS_WIDTH', 'entity_id': 'D2'}]

**Predicted:** [{'text': 'hall', 'label': 'ROOM_TYPE', 'start_word': 5}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 7}, {'text': '800 mm', 'label': 'EGRESS_WIDTH', 'start_word': 9}]

## G07 — OK

**Text:** G07 : plan notes mention 700 mm , bathroom .

**Expected:** [{'text': '700 mm', 'label': 'EGRESS_WIDTH', 'entity_id': 'D3'}, {'text': 'bathroom', 'label': 'ROOM_TYPE', 'entity_id': 'bathroom'}]

**Predicted:** [{'text': '700 mm', 'label': 'EGRESS_WIDTH', 'start_word': 5}, {'text': 'bathroom', 'label': 'ROOM_TYPE', 'start_word': 8}]

## G08 — OK

**Text:** G08 : plan notes mention hall , kitchen , 900 mm .

**Expected:** [{'text': 'hall', 'label': 'ROOM_TYPE', 'entity_id': 'hall'}, {'text': 'kitchen', 'label': 'ROOM_TYPE', 'entity_id': 'kitchen'}, {'text': '900 mm', 'label': 'EGRESS_WIDTH', 'entity_id': 'O1'}]

**Predicted:** [{'text': 'hall', 'label': 'ROOM_TYPE', 'start_word': 5}, {'text': 'kitchen', 'label': 'ROOM_TYPE', 'start_word': 7}, {'text': '900 mm', 'label': 'EGRESS_WIDTH', 'start_word': 9}]

## G09 — OK

**Text:** G09 : plan notes mention hall , 1.40 m .

**Expected:** [{'text': 'hall', 'label': 'ROOM_TYPE', 'entity_id': 'hall'}, {'text': '1.40 m', 'label': 'EGRESS_WIDTH', 'entity_id': 'hall'}]

**Predicted:** [{'text': 'hall', 'label': 'ROOM_TYPE', 'start_word': 5}, {'text': '1.40 m', 'label': 'EGRESS_WIDTH', 'start_word': 7}]

## G10 — OK

**Text:** G10 : plan notes mention bedroom , 13.12 m2 , living , 19.68 m2 , kitchen , 11.52 m2 , hall , 3.36 m2 .

**Expected:** [{'text': 'bedroom', 'label': 'ROOM_TYPE', 'entity_id': 'bedroom'}, {'text': '13.12 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'bedroom'}, {'text': 'living', 'label': 'ROOM_TYPE', 'entity_id': 'living'}, {'text': '19.68 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'living'}, {'text': 'kitchen', 'label': 'ROOM_TYPE', 'entity_id': 'kitchen'}, {'text': '11.52 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'kitchen'}, {'text': 'hall', 'label': 'ROOM_TYPE', 'entity_id': 'hall'}, {'text': '3.36 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'hall'}]

**Predicted:** [{'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 5}, {'text': '13.12 m2', 'label': 'OCCUPANCY_LOAD', 'start_word': 7}, {'text': 'living', 'label': 'ROOM_TYPE', 'start_word': 10}, {'text': '19.68 m2', 'label': 'OCCUPANCY_LOAD', 'start_word': 12}, {'text': 'kitchen', 'label': 'ROOM_TYPE', 'start_word': 15}, {'text': '11.52 m2', 'label': 'OCCUPANCY_LOAD', 'start_word': 17}, {'text': 'hall', 'label': 'ROOM_TYPE', 'start_word': 20}, {'text': '3.36 m2', 'label': 'OCCUPANCY_LOAD', 'start_word': 22}]

## G11 — OK

**Text:** G11 : plan notes mention 6 persons .

**Expected:** [{'text': '6 persons', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'unit_a'}]

**Predicted:** [{'text': '6 persons', 'label': 'OCCUPANCY_LOAD', 'start_word': 5}]

## G12 — OK

**Text:** G12 : plan notes mention bathroom , SIZE NOT NOTED .

**Expected:** [{'text': 'bathroom', 'label': 'ROOM_TYPE', 'entity_id': 'bathroom'}, {'text': 'SIZE NOT NOTED', 'label': 'WINDOW', 'entity_id': 'W3'}]

**Predicted:** [{'text': 'bathroom', 'label': 'ROOM_TYPE', 'start_word': 5}, {'text': 'SIZE NOT NOTED', 'label': 'WINDOW', 'start_word': 7}]
