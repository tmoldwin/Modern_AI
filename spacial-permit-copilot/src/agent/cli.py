"""CLI demo: read plan + answer one compliance question.

    python src/agent/cli.py
    python src/agent/cli.py --question "Does the unit exit door meet minimum clear width?"
    python src/agent/cli.py --plan data/floor_plans/unit_a_labeled.png --question "..."
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import PLAN_IMAGE_PATH
from src.agent.copilot import PermitCopilot


def main() -> None:
    parser = argparse.ArgumentParser(description="Permit copilot — one question on one plan")
    parser.add_argument("--plan", type=Path, default=PLAN_IMAGE_PATH)
    parser.add_argument(
        "--question",
        default="Does the unit exit door clear width meet the minimum for this occupancy?",
    )
    args = parser.parse_args()

    copilot = PermitCopilot()
    review = copilot.review(args.question, args.plan)
    print(json.dumps(review.model_dump(), indent=2))


if __name__ == "__main__":
    main()
