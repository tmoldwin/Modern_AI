# NER F1 (Unit A golden captions)

**Model:** `ner_model` (DistilBERT token classification).
**Entity micro-F1:** 0.255 (P=0.207, R=0.333; tp=6 fp=23 fn=12).

Eval captions are built from `golden.json` `extract_spans` (text NER, not the PNG).

## G01 — MISS

**Text:** G01 : plan notes mention 700 mm . Question context : Does this unit's exit door meet the dwelling-unit exit clear-width rule ?

**Gold:** [{'text': '700 mm', 'label': 'EGRESS_WIDTH', 'entity_id': 'D1'}]

**Pred:** [{'text': '700', 'label': 'EGRESS_WIDTH', 'start_word': 5}]

## G02 — MISS

**Text:** G02 : plan notes mention 0.63 m2 , bedroom . Question context : Does the bedroom emergency-escape window meet the net clear area rule ?

**Gold:** [{'text': '0.63 m2', 'label': 'WINDOW', 'entity_id': 'W1'}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'entity_id': 'bedroom'}]

**Pred:** [{'text': '0.63 m2', 'label': 'WINDOW', 'start_word': 5}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 8}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 15}]

## G03 — MISS

**Text:** G03 : plan notes mention 900 x 700 mm . Question context : Does the bedroom emergency-escape window meet the minimum clear width and height ?

**Gold:** [{'text': '900  x  700 mm', 'label': 'WINDOW', 'entity_id': 'W1'}]

**Pred:** [{'text': '900 x 700 mm', 'label': 'WINDOW', 'start_word': 5}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 15}]

## G04 — MISS

**Text:** G04 : plan notes mention 19.68 m2 , 1800 x 1200 mm . Question context : Does the living-room glazing meet the daylight rule ?

**Gold:** [{'text': '19.68 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'living'}, {'text': '1800  x  1200 mm', 'label': 'WINDOW', 'entity_id': 'W2'}]

**Pred:** [{'text': '19.68 m2', 'label': 'WINDOW', 'start_word': 5}, {'text': '1800 x 1200 mm', 'label': 'WINDOW', 'start_word': 8}, {'text': 'living-room', 'label': 'ROOM_TYPE', 'start_word': 18}]

## G05 — MISS

**Text:** G05 : plan notes mention bedroom , storey 2 . Question context : Is an emergency escape opening required in the bedroom , and is one provided ?

**Gold:** [{'text': 'bedroom', 'label': 'ROOM_TYPE', 'entity_id': 'bedroom'}, {'text': 'storey 2', 'label': 'OCCUPANCY', 'entity_id': 'unit_a'}]

**Pred:** [{'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 5}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 21}]

## G06 — MISS

**Text:** G06 : plan notes mention 800 mm . Question context : Does the door from the hall into the bedroom meet the habitable-room door width rule ?

**Gold:** [{'text': '800 mm', 'label': 'EGRESS_WIDTH', 'entity_id': 'D2'}]

**Pred:** [{'text': '800', 'label': 'EGRESS_WIDTH', 'start_word': 5}, {'text': 'bedroom', 'label': 'ROOM_TYPE', 'start_word': 19}]

## G07 — MISS

**Text:** G07 : plan notes mention 700 mm . Question context : Does the bathroom door meet the bathroom door width rule ?

**Gold:** [{'text': '700 mm', 'label': 'EGRESS_WIDTH', 'entity_id': 'D3'}]

**Pred:** [{'text': '700', 'label': 'EGRESS_WIDTH', 'start_word': 5}, {'text': 'bathroom', 'label': 'ROOM_TYPE', 'start_word': 13}, {'text': 'bathroom', 'label': 'ROOM_TYPE', 'start_word': 17}]

## G08 — MISS

**Text:** G08 : plan notes mention 900 mm . Question context : Does the hall-to-kitchen cased opening meet the exit-access opening width rule ?

**Gold:** [{'text': '900 mm', 'label': 'EGRESS_WIDTH', 'entity_id': 'O1'}]

**Pred:** [{'text': '900', 'label': 'EGRESS_WIDTH', 'start_word': 5}, {'text': 'hall-to-kitchen', 'label': 'ROOM_TYPE', 'start_word': 13}]

## G09 — MISS

**Text:** G09 : plan notes mention 1.40 m . Question context : Does the private hall meet the dwelling-unit hall width rule ?

**Gold:** [{'text': '1.40 m', 'label': 'EGRESS_WIDTH', 'entity_id': 'hall'}]

**Pred:** [{'text': '1.40 m', 'label': 'EGRESS_WIDTH', 'start_word': 5}, {'text': 'hall', 'label': 'ROOM_TYPE', 'start_word': 14}, {'text': 'dwelling-unit', 'label': 'ROOM_TYPE', 'start_word': 17}, {'text': 'hall', 'label': 'ROOM_TYPE', 'start_word': 18}]

## G10 — MISS

**Text:** G10 : plan notes mention 13.12 m2 , 19.68 m2 , 11.52 m2 , 3.36 m2 . Question context : What is the occupant load of this dwelling unit ?

**Gold:** [{'text': '13.12 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'bedroom'}, {'text': '19.68 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'living'}, {'text': '11.52 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'kitchen'}, {'text': '3.36 m2', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'hall'}]

**Pred:** [{'text': '13.12 m2', 'label': 'WINDOW', 'start_word': 5}, {'text': '19.68 m2', 'label': 'WINDOW', 'start_word': 8}, {'text': '11.52 m2', 'label': 'WINDOW', 'start_word': 11}, {'text': '3.36', 'label': 'OCCUPANCY_LOAD', 'start_word': 14}]

## G11 — MISS

**Text:** G11 : plan notes mention 6 persons . Question context : Is a second unit exit required ?

**Gold:** [{'text': '6 persons', 'label': 'OCCUPANCY_LOAD', 'entity_id': 'unit_a'}]

**Pred:** [{'text': '6', 'label': 'EGRESS_WIDTH', 'start_word': 5}]

## G12 — MISS

**Text:** G12 : plan notes mention SIZE NOT NOTED . Question context : Does the bathroom meet the ventilation rule ?

**Gold:** [{'text': 'SIZE NOT NOTED', 'label': 'WINDOW', 'entity_id': 'W3'}]

**Pred:** [{'text': 'bathroom', 'label': 'ROOM_TYPE', 'start_word': 14}, {'text': 'ventilation', 'label': 'ROOM_TYPE', 'start_word': 17}]
