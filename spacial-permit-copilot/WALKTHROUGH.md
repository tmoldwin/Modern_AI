# Permit Copilot — what we've built so far (learning notes)

This is a plain-English map of the project: what each piece does, what data it reads, and how we score it. Written for **Unit A** (one synthetic apartment plan + mini building code).

---

## The end goal

An architect uploads a **floor plan** and asks: *“Does this unit’s exit door meet code?”*

The full product (from `PLAN.md`) should:

1. **Read the drawing** — vision (Qwen2.5-VL-3B, 20/22 on Unit A)
2. **Extract facts** — NER on text (Block 2 — started)
3. **Find relevant code** — RAG retrieval (Block 1 — done)
4. **Answer with citations** — LLM + agent (Block 1 generate done; agent not yet)

Right now we **cheat on step 1**: facts live in `data/floor_plans/unit_a_facts.json` instead of being read off the PNG.

---

## The fixture: Unit A

| Asset | Path | What it is |
| --- | --- | --- |
| Labeled drawing | `data/floor_plans/unit_a_labeled.png` | The “plan” (for future VLM) |
| Structured facts | `data/floor_plans/unit_a_facts.json` | Numbers we pretend the vision step extracted |
| Mini code | `data/mini_code/clauses.json` | 32 synthetic `SPC-*` rules |
| Reference Q&A test set | `data/eval/golden.json` | 12 questions + known-correct answers + **extract_spans** for NER |

Example facts (exit door is intentionally **too narrow**):

```
D1  unit_exit   clear_width = 700 mm   (code wants ≥ 810 mm → fail)
D2  interior    clear_width = 800 mm
W1  bedroom     900×700 mm, clear = 0.63 m²
W3  bathroom    size_not_on_drawing    (→ undetermined for ventilation)
```

See also: `data/eval/golden.md` for the 12 questions and expected pass/fail/6 persons/undetermined.

---

## Pipeline (what talks to what)

```
floor plan PNG  ──(future VLM)──►  plan facts JSON
                                        │
user question ──────────────────────────┼──► MiniLM retrieve top-3 clauses
                                        │
                                        └──► LLM (Qwen 3B) → VERDICT + citations

plan / code text  ──► DistilBERT NER ──► tagged spans (700 mm, bedroom, …)
```

**Important:** MiniLM only **retrieves** clauses. It does not say pass/fail. Qwen (or rules) does the verdict.

---

## Block 1 — RAG (retrieve + generate)

### Retrieve (MiniLM)

- Model: `sentence-transformers/all-MiniLM-L6-v2` (local, ~90 MB)
- Query = **question only** (not the whole facts dump)
- Metric: **recall@3** — “Is every expected clause ID in the top 3 hits?”
- **Score: 12/12 (1.00)** — see `data/eval/recall_results.md`

Example (G01):

| Question | Should get | Top hit |
| --- | --- | --- |
| Exit door clear-width? | `SPC-EGRESS-02` | `SPC-EGRESS-02` (cosine 0.66) |

### Generate (local Qwen)

- Model: `Qwen/Qwen2.5-3B-Instruct` (~5.8 GB, cached under `%USERPROFILE%\.cache\huggingface\hub\`)
- Runs on **GPU** (RTX 5060) when CUDA torch is installed
- Prompt = plan facts + retrieved clauses + question
- **Score: 12/12 verdict match** — see `data/eval/review_results.md`
- Browser chat: `python src/rag/chat_web.py` → http://127.0.0.1:7860

We added small helpers (numeric compare, question hints) because 3B sometimes flips `<` vs `≥`; the **model still writes the answer**, we just fix obvious math errors on parse.

---

## Block 2 — NER (named entity recognition)

### What NER is doing here

Input is **text**, not the PNG. Example sentence:

> The unit exit door D1 has clear width **700 mm**.

The model labels **each word** (BIO tags):

| Word | Tag | Meaning |
| --- | --- | --- |
| The | O | outside any entity |
| unit | O | |
| … | O | |
| 700 | B-EGRESS_WIDTH | **B**eginning of an egress-width span |
| mm | I-EGRESS_WIDTH | **I**nside the same span |
| . | O | |

Full span recovered: `700 mm` → label `EGRESS_WIDTH`.

### Our entity labels

From `src/finetune/labels.py`:

| Label | Example text |
| --- | --- |
| `EGRESS_WIDTH` | `700 mm`, `1.40 m` |
| `WINDOW` | `0.63 m2`, `900 x 700 mm` |
| `ROOM_TYPE` | `bedroom`, `hall` |
| `OCCUPANCY` | `R-2`, `storey 2` |
| `OCCUPANCY_LOAD` | `19.68 m2`, `6 persons` |
| `FIRE_RATING` | `60 min` |
| `O` | everything else |

### Where the tagged training data lives

| File | Contents |
| --- | --- |
| `data/eval/ner_train_preview.json` | Preview of **160** synthetic train sentences + tags |
| `src/finetune/data.py` | Code that **generates** those sentences from templates |
| `data/eval/golden.json` → `extract_spans` | Reference entities per question (eval target) |

#### Training example 1 (occupancy)

**Sentence:** `This R-2 dwelling unit is on storey 2 above grade.`

| Token | Tag |
| --- | --- |
| This | O |
| R-2 | **B-OCCUPANCY** |
| dwelling | O |
| unit | O |
| is | O |
| on | O |
| storey | **B-OCCUPANCY** |
| 2 | **I-OCCUPANCY** |
| above | O |
| grade | O |
| . | O |

#### Training example 2 (door width)

**Sentence:** `The unit exit door D1 has clear width 1200 mm.`

| Token | Tag |
| --- | --- |
| … | O (through “width”) |
| 1200 | **B-EGRESS_WIDTH** |
| mm | **I-EGRESS_WIDTH** |
| . | O |

#### Training example 3 (window + room)

**Sentence:** `Net clear opening is 0.63 m2 for the bedroom escape window.`

| Token | Tag |
| --- | --- |
| … | O |
| 0.63 | **B-WINDOW** |
| m2 | **I-WINDOW** |
| … | O |
| bedroom | **B-ROOM_TYPE** |
| … | O |

More examples: open `data/eval/ner_train_preview.json` (first 3 entries are a good start).

### Reference eval captions (what we score NER on)

For each test question we build a short caption that **contains** the reference spans, e.g. G01:

**Text:** `G01: plan notes mention 700 mm.`

**Reference span:** `{ text: "700 mm", label: EGRESS_WIDTH, entity_id: D1 }`

Full list: every `extract_spans` block in `data/eval/golden.json`.

### Model: DistilBERT (not Qwen)

| | DistilBERT NER | Qwen 3B |
| --- | --- | --- |
| Job | Tag words in text | Chat / reason / answer questions |
| Size | ~66M params | 3B params |
| Training | Fine-tune classifier head (~15 s on GPU) | Prompt or heavy LoRA |
| Saved to | `ner_model/` | HF cache + `.env` LOCAL_MODEL |

**Why not use Qwen for NER?** Qwen is better at prose; DistilBERT is the standard cheap tool for **exact span labels** and F1 eval. The plan also compares fine-tuned NER vs **zero-shot Qwen extract** (not done yet).

### NER score (current)

| Split | Sentences | Entity F1 | Report |
| --- | --- | --- | --- |
| **Held-out** (different wording) | 102 | **0.97** | `data/eval/ner_f1_results.md` |
| Unit A fixture | 12 | 0.97 | same |

Fine-tune curves (train vs held-out loss, F1 each epoch): `data/eval/ner_train_panel.md`. Best checkpoint was **epoch 6**; later epochs overfit.

This is still synthetic text, not real drawings. It is a realer check than the 12 Unit A captions alone.

Train: `python src/finetune/train_ner.py`  
Eval: `python src/eval/ner_f1.py`  
**Fine-tune panel:** `data/eval/ner_train_panel.md`  
**Eval panel:** `data/eval/ner_eval_panel.md`

---

## What is F1? (one paragraph)

For each entity we ask: did the model predict the **same text** with the **same label** as the reference?

- **Precision** — of predictions, how many were correct? (few junk tags)
- **Recall** — of reference entities, how many did we find? (few misses)
- **F1** — single score combining both: `2 × P × R / (P + R)`. Perfect = 1.0, useless = 0.

Not the same as **AUC** (which scores ranking across thresholds). F1 is “fill-in-the-blank exact match” for entities.

---

## Block 3 — Vision (Qwen2.5-VL-3B)

| Piece | Status |
| --- | --- |
| `src/vision/read_plan.py` — VLM reads PNG | **Done** (local, GPU) |
| `src/eval/vision_eval.py` — score vs `unit_a_facts.json` | **Done** |
| Agent tools (`read_plan`, …) | **Done** (`src/agent/tools.py`) |

Model: `Qwen/Qwen2.5-VL-3B-Instruct` on RTX 5060 (~90s per read). If the shell has `CUDA_VISIBLE_DEVICES=-1`, the GPU is hidden — run `Remove-Item Env:CUDA_VISIBLE_DEVICES` first.

**Unit A score:** **20/22** fields match (91%) — see `data/eval/vision_results.md`.

Got right: occupancy, storey, bedroom/living/kitchen areas, all four openings (D1–D3, O1), W1/W2 sizes, W3 marked missing.

Misses: bathroom area (model used id `bath` and wrote `4.80 * 2.40` instead of `4.32`), hall area (null — not labeled on drawing).

```powershell
Remove-Item Env:CUDA_VISIBLE_DEVICES -ErrorAction SilentlyContinue
$env:HF_HUB_DISABLE_SYMLINKS='1'
python spacial-permit-copilot\src\vision\read_plan.py
python spacial-permit-copilot\src\eval\vision_eval.py
python spacial-permit-copilot\src\eval\vision_eval.py --from-raw   # re-score cached output
```

---

## Scorecard so far

| Piece | Metric | Result |
| --- | --- | --- |
| Retrieval (MiniLM) | recall@3 | **12/12** |
| Generate (Qwen 3B + RAG) | verdict vs reference answers | **12/12** |
| NER (DistilBERT) | held-out entity F1 | **0.97** (n=102) |
| Vision (Qwen2.5-VL-3B) | Unit A field match | **20/22** (91%) |
| Agent / CLI | wired pipeline | **Done** (`src/agent/cli.py`) |

---

## Commands cheat sheet

```powershell
# RAG eval
python spacial-permit-copilot\src\eval\recall.py
python spacial-permit-copilot\src\eval\review.py

# NER
python spacial-permit-copilot\src\finetune\train_ner.py
python spacial-permit-copilot\src\eval\ner_train_panel.py
python spacial-permit-copilot\src\eval\ner_f1.py
python spacial-permit-copilot\src\eval\ner_panel.py

# Vision
python spacial-permit-copilot\src\vision\read_plan.py
python spacial-permit-copilot\src\eval\vision_eval.py
python spacial-permit-copilot\src\eval\vision_probe.py

# Agent (vision → NER → RAG → review)
python spacial-permit-copilot\src\agent\cli.py --question "Does the unit exit door meet minimum clear width?"

# Local chat (GPU if available)
python spacial-permit-copilot\src\rag\chat_web.py
```

Config: `spacial-permit-copilot/.env` — `REVIEWER=local`, `LOCAL_MODEL=Qwen/Qwen2.5-3B-Instruct`

---

## Files worth opening

| If you want to see… | Open |
| --- | --- |
| Tagged NER train data | `data/eval/ner_train_preview.json` |
| Reference entities per question | `data/eval/golden.json` → `extract_spans` |
| Plan numbers | `data/floor_plans/unit_a_facts.json` |
| Retrieval hits | `data/eval/recall_results.md` |
| LLM answers | `data/eval/review_results.md` |
| NER fine-tune curves | `data/eval/ner_train_panel.md` |
| NER mistakes | `data/eval/ner_f1_results.md` |
| Vision probe (all plans) | `data/eval/vision_probe.md` |
| Vision read vs reference | `data/eval/vision_results.md` |
| Architecture plan | `PLAN.md` |

---

## What's next (in order)

1. **CLI + README** — demo two questions end-to-end for interview
