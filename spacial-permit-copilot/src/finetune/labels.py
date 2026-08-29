"""AEC NER label scheme (BIO) for Permit Copilot."""

from __future__ import annotations

ENTITY_TYPES = [
    "OCCUPANCY",
    "EGRESS_WIDTH",
    "FIRE_RATING",
    "OCCUPANCY_LOAD",
    "WINDOW",
    "ROOM_TYPE",
]

LABELS = ["O"]
for ent in ENTITY_TYPES:
    LABELS.append(f"B-{ent}")
    LABELS.append(f"I-{ent}")

label2id = {lab: i for i, lab in enumerate(LABELS)}
id2label = {i: lab for lab, i in label2id.items()}
