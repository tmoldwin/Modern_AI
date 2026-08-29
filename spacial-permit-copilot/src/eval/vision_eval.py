"""Score VLM plan read vs reference facts JSON.

    python src/eval/vision_eval.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import FACTS_PATH, PLAN_IMAGE_PATH, VISION_JSON_PATH, VISION_MD_PATH
from src.vision.read_plan import PlanReader


def _by_id(items: list[dict], key: str = "id") -> dict[str, dict]:
    return {x[key]: x for x in items if key in x}


def _num_close(a, b, tol: float = 0.05) -> bool:
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return a == b


def compare(reference: dict, predicted: dict) -> list[dict]:
    rows: list[dict] = []

    def add(field: str, expected, got, ok: bool):
        rows.append({"field": field, "expected": expected, "predicted": got, "ok": ok})

    add("occupancy_group", reference.get("occupancy_group"), predicted.get("occupancy_group"),
        reference.get("occupancy_group") == predicted.get("occupancy_group"))
    add("storey_above_grade", reference.get("storey_above_grade"), predicted.get("storey_above_grade"),
        reference.get("storey_above_grade") == predicted.get("storey_above_grade"))

    ref_rooms = _by_id(reference.get("rooms") or [])
    from src.vision.read_plan import ROOM_ID_ALIASES

    pred_rooms = {}
    for x in predicted.get("rooms") or []:
        rid = x.get("id")
        if not rid:
            continue
        pred_rooms[ROOM_ID_ALIASES.get(rid, rid)] = x
    for rid, ref in ref_rooms.items():
        pred = pred_rooms.get(rid, {})
        add(f"room.{rid}.area_m2", ref.get("area_m2"), pred.get("area_m2"),
            _num_close(ref.get("area_m2"), pred.get("area_m2"), 0.15))

    ref_doors = _by_id(reference.get("doors") or [])
    pred_doors = _by_id(predicted.get("doors") or [])
    for did, ref in ref_doors.items():
        pred = pred_doors.get(did, {})
        add(f"door.{did}.clear_width_mm", ref.get("clear_width_mm"), pred.get("clear_width_mm"),
            ref.get("clear_width_mm") == pred.get("clear_width_mm"))

    ref_wins = _by_id(reference.get("windows") or [])
    pred_wins = _by_id(predicted.get("windows") or [])
    for wid, ref in ref_wins.items():
        pred = pred_wins.get(wid, {})
        add(f"window.{wid}.width_mm", ref.get("width_mm"), pred.get("width_mm"),
            ref.get("width_mm") == pred.get("width_mm"))
        add(f"window.{wid}.height_mm", ref.get("height_mm"), pred.get("height_mm"),
            ref.get("height_mm") == pred.get("height_mm"))
        if ref.get("clear_opening_m2") is not None:
            add(f"window.{wid}.clear_opening_m2", ref.get("clear_opening_m2"), pred.get("clear_opening_m2"),
                _num_close(ref.get("clear_opening_m2"), pred.get("clear_opening_m2"), 0.05))
        add(f"window.{wid}.noted_on_drawing", ref.get("noted_on_drawing"), pred.get("noted_on_drawing"),
            ref.get("noted_on_drawing") == pred.get("noted_on_drawing"))

    return rows


def write_report(reference: dict, predicted: dict, rows: list[dict], raw: str | None = None) -> None:
    n_ok = sum(1 for r in rows if r["ok"])
    n = len(rows)
    lines = [
        "# Vision eval — Unit A floor plan",
        "",
        f"**Image:** `{PLAN_IMAGE_PATH.name}`",
        f"**Reference:** `{FACTS_PATH.name}`",
        f"**Score:** {n_ok}/{n} fields match ({100 * n_ok / n:.0f}%)",
        "",
        "| Field | Expected | Predicted | OK? |",
        "| --- | --- | --- | --- |",
    ]
    for r in rows:
        mark = "yes" if r["ok"] else "**no**"
        exp = json.dumps(r["expected"]) if r["expected"] is not None else "null"
        got = json.dumps(r["predicted"]) if r["predicted"] is not None else "null"
        lines.append(f"| `{r['field']}` | {exp} | {got} | {mark} |")

    misses = [r for r in rows if not r["ok"]]
    lines += ["", f"**Misses ({len(misses)}):**", ""]
    if misses:
        for r in misses:
            lines.append(f"- `{r['field']}`: expected {r['expected']}, got {r['predicted']}")
    else:
        lines.append("None.")

    if raw:
        lines += ["", "## Raw model output", "", "```", raw[:4000], "```", ""]

    VISION_MD_PATH.write_text("\n".join(lines), encoding="utf-8")
    VISION_JSON_PATH.write_text(
        json.dumps(
            {
                "score": n_ok / n if n else 0,
                "n_ok": n_ok,
                "n": n,
                "reference": reference,
                "predicted": predicted,
                "rows": rows,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def main() -> None:
    reference = json.loads(FACTS_PATH.read_text(encoding="utf-8"))
    raw_path = ROOT / "data" / "eval" / "vision_raw.txt"
    raw: str | None = None
    if len(sys.argv) > 1 and sys.argv[1] == "--from-raw":
        if not raw_path.exists():
            raise SystemExit(f"No cached raw output at {raw_path}")
        raw = raw_path.read_text(encoding="utf-8")
        from src.vision.read_plan import parse_json

        predicted = parse_json(raw)
        print(f"Scoring cached raw from {raw_path.name}")
    else:
        reader = PlanReader()
        try:
            predicted, raw = reader.read(PLAN_IMAGE_PATH)
        except Exception as exc:
            if raw_path.exists():
                print(f"Parse failed; raw at {raw_path}")
            raise SystemExit(f"Vision read failed: {exc}") from exc

    rows = compare(reference, predicted)
    write_report(reference, predicted, rows, raw=raw)
    n_ok = sum(1 for r in rows if r["ok"])
    print(f"Vision: {n_ok}/{len(rows)} fields match")
    print(f"Wrote {VISION_MD_PATH}")


if __name__ == "__main__":
    main()
