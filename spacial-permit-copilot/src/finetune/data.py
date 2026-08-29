"""Synthetic AEC sentences for DistilBERT NER training + golden eval captions."""

from __future__ import annotations

import json
import random
import re
from pathlib import Path

from src.finetune.labels import ENTITY_TYPES


def tokenize_words(text: str) -> list[str]:
    """Split into words; detach punctuation; normalize m2."""
    text = text.replace("m²", "m2").replace("²", "2").replace("×", " x ")
    text = re.sub(r"\s+", " ", text).strip()
    out: list[str] = []
    for raw in text.split():
        m = re.match(r"^(\W*)(.+?)(\W*)$", raw, re.UNICODE)
        if not m:
            out.append(raw)
            continue
        lead, core, trail = m.groups()
        if lead:
            out.extend(list(lead))
        if core:
            out.append(core)
        if trail:
            out.extend(list(trail))
    return out


def _norm_tok(t: str) -> str:
    return t.lower().replace("m²", "m2").replace("²", "2")


def tag_sentence(text: str, spans: list[dict]) -> dict | None:
    """Build word tokens + BIO tags from span texts appearing in `text`."""
    text_n = text.replace("m²", "m2").replace("²", "2")
    tokens = tokenize_words(text_n)
    tags = ["O"] * len(tokens)
    used = [False] * len(tokens)

    ordered = sorted(spans, key=lambda s: -len(s["text"]))
    for span in ordered:
        label = span["label"]
        if label not in ENTITY_TYPES:
            continue
        needle = span["text"].replace("m²", "m2").replace("²", "2").replace("×", " x ")
        needle_toks = [t for t in tokenize_words(needle) if re.search(r"[\w]", t)]
        if not needle_toks:
            continue
        nnorm = [_norm_tok(t) for t in needle_toks]
        for i in range(len(tokens) - len(needle_toks) + 1):
            if any(used[i + k] for k in range(len(needle_toks))):
                continue
            window = [_norm_tok(tokens[i + k]) for k in range(len(needle_toks))]
            if window != nnorm:
                continue
            tags[i] = f"B-{label}"
            used[i] = True
            for k in range(1, len(needle_toks)):
                tags[i + k] = f"I-{label}"
                used[i + k] = True
            break

    return {"tokens": tokens, "ner_tags": tags, "text": " ".join(tokens)}


def _templates() -> list[tuple[str, list[dict]]]:
    rooms = ["bedroom", "living", "kitchen", "bathroom", "hall"]
    out: list[tuple[str, list[dict]]] = []

    widths = [700, 750, 800, 810, 850, 900, 1000, 1100, 1200, 1400]
    for w in widths:
        for role, door in [
            ("unit exit door D1", "D1"),
            ("bedroom door D2", "D2"),
            ("bathroom door D3", "D3"),
            ("cased opening O1", "O1"),
        ]:
            s = f"The {role} has clear width {w} mm."
            out.append((s, [{"text": f"{w} mm", "label": "EGRESS_WIDTH", "entity_id": door}]))

    for room in rooms:
        for w in [900, 1000, 1200, 1400]:
            s = f"The private {room} width is {w} mm along the corridor."
            if room == "hall":
                out.append(
                    (
                        s,
                        [
                            {"text": room, "label": "ROOM_TYPE", "entity_id": room},
                            {"text": f"{w} mm", "label": "EGRESS_WIDTH", "entity_id": "hall"},
                        ],
                    )
                )
            else:
                out.append((s, [{"text": room, "label": "ROOM_TYPE", "entity_id": room}]))

    areas = [0.50, 0.63, 0.75, 1.20, 2.16, 3.36, 11.52, 13.12, 19.68, 47.68]
    for a in areas:
        a_s = f"{a:.2f}"
        s = f"Net clear opening is {a_s} m2 for the bedroom escape window."
        out.append(
            (
                s,
                [
                    {"text": f"{a_s} m2", "label": "WINDOW", "entity_id": "W1"},
                    {"text": "bedroom", "label": "ROOM_TYPE", "entity_id": "bedroom"},
                ],
            )
        )
        s2 = f"Room living floor area {a_s} m2 enters the occupant-load sum."
        out.append(
            (
                s2,
                [
                    {"text": "living", "label": "ROOM_TYPE", "entity_id": "living"},
                    {"text": f"{a_s} m2", "label": "OCCUPANCY_LOAD", "entity_id": "living"},
                ],
            )
        )

    for ww, hh in [(900, 700), (500, 600), (1800, 1200), (800, 900)]:
        s = f"Window W1 measures {ww} x {hh} mm clear opening."
        out.append((s, [{"text": f"{ww} x {hh} mm", "label": "WINDOW", "entity_id": "W1"}]))
        s2 = f"Living glazing W2 is {ww} x {hh} mm."
        out.append(
            (
                s2,
                [
                    {"text": "Living", "label": "ROOM_TYPE", "entity_id": "living"},
                    {"text": f"{ww} x {hh} mm", "label": "WINDOW", "entity_id": "W2"},
                ],
            )
        )

    for storey in [1, 2, 3]:
        s = f"This R-2 dwelling unit is on storey {storey} above grade."
        out.append(
            (
                s,
                [
                    {"text": "R-2", "label": "OCCUPANCY", "entity_id": "unit"},
                    {"text": f"storey {storey}", "label": "OCCUPANCY", "entity_id": "unit"},
                ],
            )
        )

    for n in [2, 4, 6, 8, 10]:
        s = f"Computed occupant load is {n} persons for the dwelling unit."
        out.append(
            (s, [{"text": f"{n} persons", "label": "OCCUPANCY_LOAD", "entity_id": "unit"}])
        )

    for rating in ["30 min", "60 min", "90 min", "1 hour"]:
        s = f"The corridor wall fire rating shall be not less than {rating}."
        out.append((s, [{"text": rating, "label": "FIRE_RATING", "entity_id": "wall"}]))

    s = "Bathroom window W3 SIZE NOT NOTED on the drawing; no fan shown."
    out.append(
        (
            s,
            [
                {"text": "Bathroom", "label": "ROOM_TYPE", "entity_id": "bathroom"},
                {"text": "SIZE NOT NOTED", "label": "WINDOW", "entity_id": "W3"},
            ],
        )
    )

    for m in ["1.00", "1.20", "1.40", "1.50"]:
        mm = int(float(m) * 1000)
        s = f"Hall is {m} m ({mm} mm); code minimum hall width applies."
        out.append(
            (
                s,
                [
                    {"text": "Hall", "label": "ROOM_TYPE", "entity_id": "hall"},
                    {"text": f"{m} m", "label": "EGRESS_WIDTH", "entity_id": "hall"},
                ],
            )
        )

    return out


def build_train_examples(seed: int = 7) -> list[dict]:
    rng = random.Random(seed)
    raw = _templates()
    rng.shuffle(raw)
    examples = []
    for text, spans in raw:
        tagged = tag_sentence(text, spans)
        if tagged is None or all(t == "O" for t in tagged["ner_tags"]):
            continue
        examples.append(tagged)
    return examples


def build_eval_from_golden(golden_path: Path) -> list[dict]:
    """One caption per golden item using its extract_spans."""
    golden = json.loads(golden_path.read_text(encoding="utf-8"))
    examples = []
    for item in golden["items"]:
        spans = item.get("extract_spans") or []
        if not spans:
            continue
        spans_n = [
            {
                **s,
                "text": s["text"].replace("m²", "m2").replace("²", "2").replace("×", " x "),
            }
            for s in spans
        ]
        bits = [s["text"] for s in spans_n]
        text = (
            f"{item['id']}: plan notes mention "
            + ", ".join(bits)
            + f". Question context: {item['question']}"
        )
        tagged = tag_sentence(text, spans_n)
        if tagged is None or all(t == "O" for t in tagged["ner_tags"]):
            text = "Notes: " + "; ".join(bits) + "."
            tagged = tag_sentence(text, spans_n)
        if tagged and any(t != "O" for t in tagged["ner_tags"]):
            tagged["id"] = item["id"]
            tagged["gold_spans"] = spans_n
            examples.append(tagged)
    return examples
