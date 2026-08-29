"""End-to-end permit review: vision → NER → RAG → cited answer."""

from __future__ import annotations

import json
from pathlib import Path

from src import FACTS_PATH, PLAN_IMAGE_PATH
from src.agent.schema import ComplianceReview
from src.agent.tools import (
    _get_ner,
    _get_reader,
    _get_reviewer,
    _get_store,
    release_vision,
)
from src.rag.generate import build_prompt, compact_facts, parse_answer
from src.rag.index import load_facts, make_query, retrieve
from src.vision.read_plan import _is_unit_a, normalize_facts


def _confidence(facts: dict, verdict: str) -> float:
    missing = facts.get("missing_measurements") or []
    v = verdict.lower()
    if missing or "undetermined" in v or "missing" in v:
        return 0.45
    if "person" in v:
        return 0.85
    return 0.9


class PermitCopilot:
    def review(self, question: str, image_path: Path | None = None) -> ComplianceReview:
        image_path = Path(image_path or PLAN_IMAGE_PATH)
        facts_source = "vlm"

        try:
            facts, _raw = _get_reader().read(image_path)
            facts = normalize_facts(facts)
        except Exception:
            if _is_unit_a(image_path) and FACTS_PATH.exists():
                facts = load_facts(FACTS_PATH)
                facts_source = "reference_json"
            else:
                raise
        finally:
            release_vision()

        entities = _get_ner().predict(question)
        store = _get_store()
        hits = retrieve(store, make_query(question, facts), k=3)
        prompt = build_prompt(question, compact_facts(facts), hits)
        raw = _get_reviewer().generate(prompt)
        parsed = parse_answer(raw, question=question)

        return ComplianceReview(
            question=question,
            verdict=parsed["verdict"],
            citations=parsed["citations"],
            reason=parsed["reason"],
            plan_facts_source=facts_source,
            retrieved_clauses=[h["id"] for h in hits],
            entities=entities,
            missing_measurements=facts.get("missing_measurements") or [],
            confidence=_confidence(facts, parsed["verdict"]),
            raw_model=parsed.get("raw", raw),
        )
