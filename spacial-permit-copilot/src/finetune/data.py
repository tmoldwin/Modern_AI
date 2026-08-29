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


def normalize_span_text(text: str) -> str:
    text = text.replace("m²", "m2").replace("²", "2").replace("×", " x ")
    return re.sub(r"\s+", " ", text).strip()


def _norm_tok(t: str) -> str:
    return t.lower().replace("m²", "m2").replace("²", "2")


def tag_sentence(text: str, spans: list[dict]) -> dict | None:
    """Build word tokens + BIO tags from span texts appearing in `text`.

    Every mention of a listed span is tagged, not only the first.
    """
    text_n = normalize_span_text(text)
    tokens = tokenize_words(text_n)
    tags = ["O"] * len(tokens)
    used = [False] * len(tokens)

    ordered = sorted(spans, key=lambda s: -len(normalize_span_text(s["text"])))
    for span in ordered:
        label = span["label"]
        if label not in ENTITY_TYPES:
            continue
        needle_toks = [
            t for t in tokenize_words(normalize_span_text(span["text"])) if re.search(r"[\w]", t)
        ]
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

    return {"tokens": tokens, "ner_tags": tags, "text": " ".join(tokens)}


def _templates() -> list[tuple[str, list[dict]]]:
    rooms = ["bedroom", "living", "kitchen", "bathroom", "hall"]
    out: list[tuple[str, list[dict]]] = []

    widths = [650, 680, 700, 750, 780, 800, 810, 850, 880, 900, 950, 1000, 1100, 1200, 1300, 1400]
    door_rows = [
        ("The unit exit door D1 has clear width {w} mm.", "D1", []),
        (
            "The bedroom door D2 has clear width {w} mm.",
            "D2",
            [{"text": "bedroom", "label": "ROOM_TYPE", "entity_id": "bedroom"}],
        ),
        (
            "The bathroom door D3 has clear width {w} mm.",
            "D3",
            [{"text": "bathroom", "label": "ROOM_TYPE", "entity_id": "bathroom"}],
        ),
        (
            "The cased opening from the hall to the kitchen has clear width {w} mm.",
            "O1",
            [
                {"text": "hall", "label": "ROOM_TYPE", "entity_id": "hall"},
                {"text": "kitchen", "label": "ROOM_TYPE", "entity_id": "kitchen"},
            ],
        ),
    ]
    for w in widths:
        width_span = {"text": f"{w} mm", "label": "EGRESS_WIDTH", "entity_id": "door"}
        for tmpl, door, extra in door_rows:
            out.append((tmpl.format(w=w), extra + [{**width_span, "entity_id": door}]))
        out.append((f"Plan notes mention {w} mm.", [{**width_span, "entity_id": "D1"}]))

    for room in rooms:
        for w in [900, 1000, 1200, 1400]:
            s = f"The private {room} width is {w} mm along the corridor."
            spans = [{"text": room, "label": "ROOM_TYPE", "entity_id": room}]
            if room == "hall":
                spans.append({"text": f"{w} mm", "label": "EGRESS_WIDTH", "entity_id": "hall"})
            out.append((s, spans))

    window_areas = [0.50, 0.63, 0.75, 1.20, 2.16]
    for a in window_areas:
        a_s = f"{a:.2f}"
        out.append(
            (
                f"Net clear opening is {a_s} m2 for the bedroom escape window.",
                [
                    {"text": f"{a_s} m2", "label": "WINDOW", "entity_id": "W1"},
                    {"text": "bedroom", "label": "ROOM_TYPE", "entity_id": "bedroom"},
                ],
            )
        )

    floor_rows = [
        ("bedroom", 13.12),
        ("living", 19.68),
        ("kitchen", 11.52),
        ("hall", 3.36),
        ("bathroom", 4.32),
        ("living", 47.68),
    ]
    for room, a in floor_rows:
        a_s = f"{a:.2f}"
        load_spans = [
            {"text": room, "label": "ROOM_TYPE", "entity_id": room},
            {"text": f"{a_s} m2", "label": "OCCUPANCY_LOAD", "entity_id": room},
        ]
        out.append((f"Room {room} floor area {a_s} m2 enters the occupant-load sum.", load_spans))
        out.append((f"Plan notes mention {room}, {a_s} m2.", load_spans))

    for ww, hh in [(900, 700), (500, 600), (1800, 1200), (800, 900)]:
        out.append(
            (
                f"Window W1 measures {ww} x {hh} mm clear opening for the bedroom.",
                [
                    {"text": f"{ww} x {hh} mm", "label": "WINDOW", "entity_id": "W1"},
                    {"text": "bedroom", "label": "ROOM_TYPE", "entity_id": "bedroom"},
                ],
            )
        )
        out.append(
            (
                f"Living-room glazing W2 is {ww} x {hh} mm.",
                [
                    {"text": "Living-room", "label": "ROOM_TYPE", "entity_id": "living"},
                    {"text": f"{ww} x {hh} mm", "label": "WINDOW", "entity_id": "W2"},
                ],
            )
        )
        out.append(
            (
                f"Living glazing W2 is {ww} x {hh} mm.",
                [
                    {"text": "Living", "label": "ROOM_TYPE", "entity_id": "living"},
                    {"text": f"{ww} x {hh} mm", "label": "WINDOW", "entity_id": "W2"},
                ],
            )
        )

    for storey in [1, 2, 3]:
        out.append(
            (
                f"This R-2 dwelling unit is on storey {storey} above grade.",
                [
                    {"text": "R-2", "label": "OCCUPANCY", "entity_id": "unit"},
                    {"text": f"storey {storey}", "label": "OCCUPANCY", "entity_id": "unit"},
                ],
            )
        )
        out.append(
            (
                f"Plan notes mention R-2, bedroom, storey {storey}.",
                [
                    {"text": "R-2", "label": "OCCUPANCY", "entity_id": "unit"},
                    {"text": "bedroom", "label": "ROOM_TYPE", "entity_id": "bedroom"},
                    {"text": f"storey {storey}", "label": "OCCUPANCY", "entity_id": "unit"},
                ],
            )
        )

    for n in [2, 4, 6, 8, 10]:
        out.append(
            (
                f"Computed occupant load is {n} persons for the dwelling unit.",
                [{"text": f"{n} persons", "label": "OCCUPANCY_LOAD", "entity_id": "unit"}],
            )
        )
        out.append(
            (
                f"Plan notes mention {n} persons.",
                [{"text": f"{n} persons", "label": "OCCUPANCY_LOAD", "entity_id": "unit"}],
            )
        )

    for rating in ["30 min", "60 min", "90 min", "1 hour"]:
        out.append(
            (
                f"The corridor wall fire rating shall be not less than {rating}.",
                [{"text": rating, "label": "FIRE_RATING", "entity_id": "wall"}],
            )
        )

    for s in [
        "Bathroom window W3 SIZE NOT NOTED on the drawing; no fan shown.",
        "Plan notes mention bathroom, SIZE NOT NOTED.",
        "Window W3 SIZE NOT NOTED.",
    ]:
        spans = [{"text": "SIZE NOT NOTED", "label": "WINDOW", "entity_id": "W3"}]
        if "bathroom" in s.lower():
            spans.insert(0, {"text": "bathroom", "label": "ROOM_TYPE", "entity_id": "bathroom"})
        out.append((s, spans))

    for m in ["1.00", "1.20", "1.40", "1.50"]:
        mm = int(float(m) * 1000)
        out.append(
            (
                f"Hall is {m} m ({mm} mm); code minimum hall width applies.",
                [
                    {"text": "Hall", "label": "ROOM_TYPE", "entity_id": "hall"},
                    {"text": f"{m} m", "label": "EGRESS_WIDTH", "entity_id": "hall"},
                ],
            )
        )
        out.append(
            (
                f"Plan notes mention hall, {m} m.",
                [
                    {"text": "hall", "label": "ROOM_TYPE", "entity_id": "hall"},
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


def _compile_pairs(pairs: list[tuple[str, list[dict]]], id_prefix: str) -> list[dict]:
    examples = []
    n = 0
    for text, spans in pairs:
        tagged = tag_sentence(text, spans)
        if tagged is None or all(t == "O" for t in tagged["ner_tags"]):
            continue
        n += 1
        tagged["id"] = f"{id_prefix}{n:03d}"
        tagged["gold_spans"] = [{**s, "text": normalize_span_text(s["text"])} for s in spans]
        examples.append(tagged)
    return examples


def _heldout_pairs() -> list[tuple[str, list[dict]]]:
    """Phrasing and numbers kept off the train templates so this is a realer check."""
    pairs: list[tuple[str, list[dict]]] = []
    rooms = ["bedroom", "living", "kitchen", "bathroom", "hall"]
    widths = [720, 760, 820, 830, 870, 920, 1050, 1150, 1250, 1350]

    for w in widths:
        wspan = {"text": f"{w} mm", "label": "EGRESS_WIDTH", "entity_id": "door"}
        pairs.append((f"Clear width at the unit exit is {w} mm.", [wspan]))
        pairs.append(
            (
                f"Door into the bedroom is {w} mm in the clear.",
                [{"text": "bedroom", "label": "ROOM_TYPE", "entity_id": "bedroom"}, wspan],
            )
        )
        pairs.append(
            (
                f"Bathroom leaf is {w} mm wide.",
                [{"text": "bathroom", "label": "ROOM_TYPE", "entity_id": "bathroom"}, wspan],
            )
        )
        pairs.append(
            (
                f"Opening from the hall toward the kitchen is {w} mm.",
                [
                    {"text": "hall", "label": "ROOM_TYPE", "entity_id": "hall"},
                    {"text": "kitchen", "label": "ROOM_TYPE", "entity_id": "kitchen"},
                    wspan,
                ],
            )
        )
        pairs.append((f"Field measure recorded {w} mm at D1.", [wspan]))

    for a in ["0.55", "0.58", "0.70", "0.82", "1.05"]:
        pairs.append(
            (
                f"Escape sash area equals {a} m2 in the bedroom.",
                [
                    {"text": f"{a} m2", "label": "WINDOW", "entity_id": "W1"},
                    {"text": "bedroom", "label": "ROOM_TYPE", "entity_id": "bedroom"},
                ],
            )
        )

    for ww, hh in [(1500, 1100), (850, 650), (2000, 1300), (750, 800), (1100, 900)]:
        dim = {"text": f"{ww} x {hh} mm", "label": "WINDOW", "entity_id": "W"}
        pairs.append(
            (
                f"Bedroom sash listed as {ww} x {hh} mm.",
                [{"text": "bedroom", "label": "ROOM_TYPE", "entity_id": "bedroom"}, dim],
            )
        )
        pairs.append(
            (
                f"Living daylight glass is {ww} x {hh} mm.",
                [{"text": "living", "label": "ROOM_TYPE", "entity_id": "living"}, dim],
            )
        )

    for room, a in [
        ("bedroom", "14.40"),
        ("living", "20.00"),
        ("kitchen", "10.80"),
        ("hall", "2.80"),
        ("bathroom", "5.10"),
        ("living", "22.50"),
    ]:
        asp = {"text": f"{a} m2", "label": "OCCUPANCY_LOAD", "entity_id": room}
        rspan = {"text": room, "label": "ROOM_TYPE", "entity_id": room}
        pairs.append((f"{a} m2 of {room} counts toward occupant load.", [asp, rspan]))
        pairs.append((f"Inspector sheet: {room} area {a} m2.", [rspan, asp]))

    for n in [3, 5, 7, 9, 12, 14]:
        pairs.append(
            (
                f"Sheet states occupant load {n} persons.",
                [{"text": f"{n} persons", "label": "OCCUPANCY_LOAD", "entity_id": "unit"}],
            )
        )

    for storey in [4, 5, 6]:
        pairs.append(
            (
                f"Occupancy group R-2 on storey {storey}.",
                [
                    {"text": "R-2", "label": "OCCUPANCY", "entity_id": "unit"},
                    {"text": f"storey {storey}", "label": "OCCUPANCY", "entity_id": "unit"},
                ],
            )
        )

    for rating in ["45 min", "120 min", "2 hour", "15 min"]:
        pairs.append(
            (
                f"Fire-resistance period is {rating}.",
                [{"text": rating, "label": "FIRE_RATING", "entity_id": "wall"}],
            )
        )

    pairs += [
        (
            "Bathroom window marked SIZE NOT NOTED on this sheet.",
            [
                {"text": "bathroom", "label": "ROOM_TYPE", "entity_id": "bathroom"},
                {"text": "SIZE NOT NOTED", "label": "WINDOW", "entity_id": "W3"},
            ],
        ),
        (
            "Revision cloud: SIZE NOT NOTED at W3.",
            [{"text": "SIZE NOT NOTED", "label": "WINDOW", "entity_id": "W3"}],
        ),
    ]

    for m in ["1.10", "1.25", "1.35", "1.60"]:
        pairs.append(
            (
                f"Private hall measures {m} m between walls.",
                [
                    {"text": "hall", "label": "ROOM_TYPE", "entity_id": "hall"},
                    {"text": f"{m} m", "label": "EGRESS_WIDTH", "entity_id": "hall"},
                ],
            )
        )

    for room in rooms:
        pairs.append(
            (f"The {room} is labeled on the plan.", [{"text": room, "label": "ROOM_TYPE", "entity_id": room}])
        )

    pairs.append(
        (
            "R-2 unit, storey 4, occupant load 9 persons, hall 1.25 m.",
            [
                {"text": "R-2", "label": "OCCUPANCY", "entity_id": "unit"},
                {"text": "storey 4", "label": "OCCUPANCY", "entity_id": "unit"},
                {"text": "9 persons", "label": "OCCUPANCY_LOAD", "entity_id": "unit"},
                {"text": "hall", "label": "ROOM_TYPE", "entity_id": "hall"},
                {"text": "1.25 m", "label": "EGRESS_WIDTH", "entity_id": "hall"},
            ],
        )
    )
    return pairs


def build_heldout_eval_examples() -> list[dict]:
    """Held-out NER eval: different wording and numbers than train."""
    return _compile_pairs(_heldout_pairs(), "H")


def build_eval_from_golden(golden_path: Path) -> list[dict]:
    """One plan-notes caption per test item. The question is not part of the NER input."""
    golden = json.loads(golden_path.read_text(encoding="utf-8"))
    examples = []
    for item in golden["items"]:
        spans = item.get("extract_spans") or []
        if not spans:
            continue
        spans_n = [{**s, "text": normalize_span_text(s["text"])} for s in spans]
        bits = [s["text"] for s in spans_n]
        text = f"{item['id']}: plan notes mention " + ", ".join(bits) + "."
        tagged = tag_sentence(text, spans_n)
        if tagged is None or all(t == "O" for t in tagged["ner_tags"]):
            text = "Notes: " + "; ".join(bits) + "."
            tagged = tag_sentence(text, spans_n)
        if tagged and any(t != "O" for t in tagged["ner_tags"]):
            tagged["id"] = item["id"]
            tagged["gold_spans"] = spans_n
            examples.append(tagged)
    return examples
