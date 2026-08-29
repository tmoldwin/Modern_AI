"""Run VLM on all sample floor plans (smoke test — no reference JSON for public plans).

    python src/eval/vision_probe.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import DATA
from src.vision.read_plan import PlanReader, _is_unit_a

PROBE_MD = DATA / "eval" / "vision_probe.md"
PROBE_JSON = DATA / "eval" / "vision_probe.json"
SKIP = {"unit_a_legend.png", "draw_unit_a.py"}


def _summary(facts: dict) -> str:
    rooms = facts.get("rooms") or []
    if facts.get("doors") or facts.get("windows"):
        nd = len(facts.get("doors") or [])
        nw = len(facts.get("windows") or [])
        return f"{len(rooms)} rooms, {nd} doors, {nw} windows"
    openings = facts.get("openings") or []
    return f"{len(rooms)} rooms, {len(openings)} openings, type={facts.get('plan_type', '?')}"


def main() -> None:
    plans_dir = DATA / "floor_plans"
    images = sorted(
        p for p in plans_dir.glob("*.png") if p.name not in SKIP
    )
    if not images:
        raise SystemExit(f"No PNG plans in {plans_dir}")

    reader = PlanReader()
    rows: list[dict] = []
    lines = ["# Vision probe — all sample floor plans", ""]

    for img in images:
        print(f"Reading {img.name}...")
        try:
            facts, raw = reader.read(img, generic=not _is_unit_a(img))
            ok = True
            err = None
        except Exception as exc:
            facts = {}
            raw = ""
            ok = False
            err = str(exc)

        rows.append(
            {
                "file": img.name,
                "ok": ok,
                "error": err,
                "summary": _summary(facts) if ok else None,
                "facts": facts,
            }
        )
        mark = "OK" if ok else "FAIL"
        lines += [
            f"## {img.name} — {mark}",
            "",
            f"**Summary:** {_summary(facts) if ok else err}",
            "",
        ]
        if ok:
            lines += ["```json", json.dumps(facts, indent=2)[:3500], "```", ""]
        if raw and not ok:
            lines += ["```", raw[:2000], "```", ""]

    PROBE_MD.write_text("\n".join(lines), encoding="utf-8")
    PROBE_JSON.write_text(json.dumps({"plans": rows}, indent=2) + "\n", encoding="utf-8")
    n_ok = sum(1 for r in rows if r["ok"])
    print(f"Probe: {n_ok}/{len(rows)} plans parsed")
    print(f"Wrote {PROBE_MD}")


if __name__ == "__main__":
    main()
