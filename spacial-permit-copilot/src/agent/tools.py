"""LangChain tools for the permit copilot pipeline."""

from __future__ import annotations

import json
from pathlib import Path

from langchain_core.tools import tool

from src import NER_MODEL_DIR
from src.finetune.predict import AecNer
from src.rag.generate import build_prompt, compact_facts, make_reviewer, parse_answer
from src.rag.index import build_store, make_query, retrieve
from src.vision.read_plan import PlanReader, normalize_facts

_reader: PlanReader | None = None
_ner: AecNer | None = None
_store = None
_reviewer = None


def _get_reader() -> PlanReader:
    global _reader
    if _reader is None:
        _reader = PlanReader()
    return _reader


def _get_ner() -> AecNer:
    global _ner
    if _ner is None:
        _ner = AecNer(NER_MODEL_DIR)
    return _ner


def _get_store():
    global _store
    if _store is None:
        _store = build_store()
    return _store


def _get_reviewer():
    global _reviewer
    if _reviewer is None:
        _reviewer = make_reviewer()
    return _reviewer


def release_vision() -> None:
    """Free VRAM after read_plan so the text LLM can load."""
    global _reader
    if _reader is None:
        return
    import torch

    del _reader.model
    _reader = None
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


@tool
def read_plan(image_path: str) -> str:
    """Read a floor-plan PNG and return structured facts JSON."""
    path = Path(image_path)
    facts, _raw = _get_reader().read(path)
    return json.dumps(normalize_facts(facts), indent=2)


@tool
def extract_entities(text: str) -> str:
    """Run fine-tuned AEC NER on a sentence or question."""
    entities = _get_ner().predict(text)
    return json.dumps(entities, indent=2)


@tool
def search_codes(question: str) -> str:
    """Retrieve top building-code clauses for a compliance question."""
    hits = retrieve(_get_store(), make_query(question, None), k=3)
    return json.dumps(
        [{"id": h["id"], "title": h["title"], "score": h["score"]} for h in hits],
        indent=2,
    )


@tool
def cite_and_review(question: str, facts_json: str, clause_ids: str) -> str:
    """Generate a cited pass/fail review from plan facts and retrieved clause IDs."""
    facts = json.loads(facts_json)
    store = _get_store()
    ids = [x.strip() for x in clause_ids.split(",") if x.strip()]
    hits = []
    for cid in ids:
        for doc in store.docs:
            if doc.metadata["id"] == cid:
                hits.append(
                    {
                        "id": cid,
                        "title": doc.metadata["title"],
                        "text": doc.page_content,
                    }
                )
                break
    if not hits:
        hits = retrieve(store, question, k=3)
    prompt = build_prompt(question, compact_facts(facts), hits)
    raw = _get_reviewer().generate(prompt)
    parsed = parse_answer(raw, question=question)
    return json.dumps(parsed, indent=2)


ALL_TOOLS = [read_plan, extract_entities, search_codes, cite_and_review]
