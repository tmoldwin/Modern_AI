# Permit Copilot — interview assignment

Build **one** small product that maps onto Spacial’s actual problem (2D plans → code-compliant review), not five disconnected tutorials. Budget is **10–15 hours**; compute is GPU-optional (CPU DistilBERT + optional API VLMs).

## The assignment

**User story:** An architect uploads a floor-plan image and asks something like *“Does this unit’s egress and bedroom windows meet code?”* The system must:

1. Read the drawing (vision-language model)
2. Extract structured AEC facts (fine-tuned specialist model)
3. Retrieve the relevant clauses from a mini building code (RAG)
4. Return a structured review with citations, confidence, and missing-info flags (LangChain agent + eval)

That covers every JD keyword: VLMs, RAG, fine-tuning, LangChain/agents, computer vision, and production-minded AI engineering.

What we will **not** attempt in this time box: generating CAD/permit drawings, training a diffusion model, dual LangChain+LlamaIndex stacks, or fine-tuning a 7B LLM unless a GPU appears.

```mermaid
flowchart LR
  planImg[Floor plan image] --> vlm[VLM tool]
  vlm --> facts[Plan facts JSON]
  question[User question] --> agent[LangChain agent]
  facts --> agent
  agent --> extractor[Fine-tuned NER]
  agent --> rag[Code RAG]
  extractor --> agent
  rag --> agent
  agent --> review[Cited compliance review]
```

## Glossary (plain English)

**The `@` notation** (as in recall@3): it means “when we only look at the top *k* results.” The number after `@` is *k*. So recall@3 = recall using the top 3 retrieved clauses. Same idea as “did the right answer show up in the first 3 hits?” You will also hear precision@k, hits@k, nDCG@k — all of them mean “score this metric on the top *k* items,” not on the whole list.

**Recall@3, worked example:** Suppose the correct building-code clauses for a question are `C12` and `C19` (two relevant documents). The retriever returns, in order: `C19`, `C04`, `C12`. Both relevant clauses are in the top 3, so recall@3 = 2/2 = 100%. If it had returned `C19`, `C04`, `C08`, only one of two is in the top 3, so recall@3 = 1/2 = 50%. We use this because a chatbot only stuffs a few snippets into the prompt; if the right clause is ranked 20th, the model never sees it.

| Term | Meaning |
| --- | --- |
| RAG | Retrieval-Augmented Generation: search a document store first, then let the language model answer using those snippets (so it can cite code instead of guessing). |
| NER | Named Entity Recognition: label spans of text (here: room type, door width, occupancy, etc.). |
| VLM | Vision-Language Model: a model that takes an image *and* text (the floor plan plus a question). |
| LLM | Large Language Model: a text model like GPT or Llama. |
| AEC | Architecture, Engineering, Construction — Spacial’s industry. |
| MEP | Mechanical, Electrical, Plumbing (HVAC, wiring, pipes). |
| JD | Job description (the Spacial posting). |
| GPU / CPU | Graphics card vs ordinary processor. Fine-tuning a small DistilBERT model can run on CPU; big LLMs usually need a GPU. |
| LoRA | Low-Rank Adaptation: a cheap way to fine-tune a large model by training a small add-on instead of all weights. Optional stretch only. |
| F1 | One number that combines precision (of the labels we predicted, how many were right) and recall (of the labels that should have been found, how many we found). |
| CLI | Command-line interface: run the demo with a terminal command, not only a notebook. |
| API | A remote service you call with a key (OpenAI, Anthropic, etc.). |
| OCR | Optical Character Recognition: turn letters in an image into text, without really “understanding” the drawing. |
| IBC | International Building Code. We will write our own mini-code instead of copying it. |
| CAD | Computer-aided design files (the drawings Spacial would eventually generate — out of scope). |
| FAISS / Chroma | Libraries that store embeddings (numeric vectors) so we can search “which code clause is most similar to this question?” |
| JSON | Structured text format for facts (rooms, widths, etc.). |
| Pydantic | A Python library that forces the model’s output into a typed schema (violations, citations, …) instead of free-form prose. |
| DistilBERT | A small, fast language model. We already started NER with it in `fine_tune_ner.py`. |
| LangChain | A framework for wiring tools (search, extract, read image) into an agent. |
| ablation | Turn one piece off (e.g. RAG) and measure how much worse answers get. |
| golden set | A tiny labeled test set: questions plus the answers we already know are correct. |
| zero-shot | Ask a general LLM to extract entities with no extra training. We compare this to our fine-tuned NER. |
| fail closed | If the plan has no measured door width, say “cannot decide — missing measurement,” do not invent a number. |
| citation exact-match | Did the review cite the same clause ID as the golden set, character-for-character? |

## Why this is interview-shaped

Spacial’s JD asks for research *and* production translation. The project is small enough to finish, but it has a story you can defend:

- Specialist extractor vs. prompting the LLM for everything (cost, latency, robustness)
- RAG vs. stuffing the whole code (citation grounding, jurisdiction swap)
- VLM vs. OCR+rules (what fails on messy real drawings)
- One ablation + a tiny golden set so you can talk about evaluation, not just demos

## Repo layout (on `spacial`)

Keep it next to the existing job posting. Reuse the DistilBERT NER work in [`fine_tune_ner.py`](../fine_tune_ner.py) as the starting point for AEC labels.

- `spacial-permit-copilot/PLAN.md` — this assignment brief (architecture, glossary, time box)
- `data/mini_code/` — ~25–40 **synthetic** clauses we write (avoid copying IBC; Tel Aviv/IBC-flavored rules: egress width, occupancy load, bedroom window, stair rise/run, bathroom exhaust)
- `data/floor_plans/` — 2–3 simple plans (public sample images or labeled diagrams)
- `data/eval/` — ~12 golden items: question, expected clause IDs, expected extract spans
- `src/rag/` — chunk, embed, retrieve (Chroma or FAISS + LangChain)
- `src/finetune/` — DistilBERT token classification on AEC labels (`OCCUPANCY`, `EGRESS_WIDTH`, `FIRE_RATING`, `OCCUPANCY_LOAD`, `WINDOW`, `ROOM_TYPE`, …)
- `src/vision/` — VLM tool (OpenAI/Anthropic/Gemini if a key exists; otherwise a stub + handwritten plan JSON so the rest still runs)
- `src/agent/` — LangChain tools: `read_plan`, `extract_entities`, `search_codes`, `cite_and_review`
- `src/eval/` — recall@k, NER F1, citation exact-match; one ablation (RAG vs no-RAG)

## Time box (10–15 hours)

**Block 1 — RAG + corpus (~3h)**  
Write the mini-code, index it, retrieve by question+facts. Measure recall@3 on the golden clause IDs.

**Block 2 — Fine-tune extractor (~3h)**  
CPU-friendly DistilBERT NER on synthetic sentences from the mini-code and plan captions. Compare F1 vs. a zero-shot LLM extract. Optional stretch if a GPU shows up: LoRA a tiny LLM instead — not required.

**Block 3 — VLM + agent (~4h)**  
Wire four tools. Output a Pydantic schema: `violations`, `citations`, `missing_measurements`, `confidence`. Fail closed when the drawing doesn’t give a dimension.

**Block 4 — Engineering + interview narrative (~3h)**  
CLI (not a notebook-only demo), `.env` for keys, eval script, README with failure modes and what you’d do at production scale (layout-aware / spatial RAG, jurisdiction packs, latency budget).

## Success criteria (what “done” means)

You can demo **two** questions on **one** plan and show:

- Retrieved clause IDs that match the golden set
- Extracted entities from the fine-tuned model
- A cited pass/fail review, including a case where info is missing
- Numbers: retrieval recall@k, NER F1, RAG vs no-RAG

That is enough to walk an interviewer through research choices without overbuilding.

## Remaining work

- Write assignment README: user story, architecture, time box, interview talking points
- Create mini building-code corpus, 2–3 plan fixtures, and ~12 golden eval items
- Implement LangChain RAG over the mini-code with recall@k eval
- Adapt DistilBERT NER to AEC labels; train on synthetic data; report F1 vs zero-shot
- Add VLM (or stub) + LangChain agent with Pydantic cited review output
- CLI, env config, ablation (RAG vs no-RAG), and failure-mode notes in README
