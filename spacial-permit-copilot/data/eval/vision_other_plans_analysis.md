# Vision analysis — public floor plans (not Unit A)

Qwen2.5-VL-3B, generic prompt (no reference JSON). These plans have **no ground-truth file** — this is qualitative vs the drawing.

---

## apartment_simple.png

![apartment_simple](../floor_plans/apartment_simple.png)

**Source:** Wikimedia 3D render (Cortona3D). Viewpoint label says `pudorys` (Czech for floor plan).

### What's actually on the drawing

| Space | Visible? | Notes |
| --- | --- | --- |
| Living room | yes | Sofa, coffee table, window on left wall |
| Bedroom (top-right) | yes | Empty room, window |
| Bedroom (bottom-right) | yes | Empty room, window |
| Kitchen | yes | L-shaped counter, sink, stove in bottom-left zone |
| Bathroom | yes | Toilet + sink in small enclosed box |
| Entry / hall | yes | Open circulation between rooms — not a labeled room |
| Balcony / utility nook | yes | Top-left fenced area with railing |
| Door widths | **no** | No dimension strings |
| Window sizes | **no** | Graphic slots only |

**Real room count:** ~5 labeled spaces (2 beds + living + kitchen zone + bath), plus hall circulation and balcony nook.

### What the VLM returned

- **2 rooms:** Bedroom, Living Room only
- **2 openings:** “Bedroom Door”, “Living Room Door” — widths null
- **Missed:** second bedroom, kitchen, bathroom, balcony, all windows
- **Wrong:** invented door labels; drawing shows door **swings** not named doors
- **Hallucinated filename:** `pudorys.png` (copied viewpoint text — actually correct OCR of on-image label)

### Verdict

**Poor for compliance.** Good at “there is a bedroom and living room.” Useless for egress/window checks — no mm anywhere, and half the spaces missing. Typical failure mode for **unlabeled 3D renders** without a code-style legend.

---

## tyneside_flats.png

![tyneside_flats](../floor_plans/tyneside_flats.png)

**Source:** Wikimedia 2D plan — **two flats side by side** (upper unit left, lower/right unit right).

### What's actually on the drawing

**Left flat (upper storey):**

| Room | Labeled on drawing |
| --- | --- |
| Bedroom 1 | yes |
| Bedroom 2 | yes |
| Bedroom 3 | yes |
| Lounge | yes |
| Kitchen | yes |
| Shower | yes (shower room, not full bath) |
| Landing | yes (stairs) |

**Right flat (lower / entry level):**

| Room | Labeled on drawing |
| --- | --- |
| Bedroom 1 | yes |
| Bedroom 2 | yes |
| Lounge | yes |
| Kitchen | yes |
| Shower | yes |
| Hallway | yes |
| Upstairs Hallway and stairs up | yes |

**Doors:** Many interior doors with swing arcs — **no width dimensions**.

**Windows:** Bay window on Bedroom 1 (both units) — **no sizes**.

**Real room count:** 13 labeled spaces across **two units** (7 + 6).

### What the VLM returned

- **6 rooms:** Lounge, Bedroom 1–3, Kitchen, Shower — **one flat only**
- **2 openings:** “Hallway”, “Landing” — not doors, no widths
- **Missed entirely:** second flat (right side): Bedroom 1/2, Lounge, Kitchen, Shower, Hallway, stairs label
- **Missed:** Landing is on left flat; model listed it but conflated with “Hallway” from the other unit
- **No dimensions_noted** — correct (none exist)
- **missing_or_unclear:** empty — should flag “two units on one sheet”, “no door/window sizes”

### Verdict

**Partial.** Room **names** on the left flat are mostly right (6/7 — missing Landing as a room type). Failed the hard part: **dual-plan layout** (read one unit, ignored the mirror flat). Cannot support code review without inventing numbers.

---

## Unit A (reference — scored eval)

![unit_a_labeled](../floor_plans/unit_a_labeled.png)

## Comparison to Unit A

| Plan | Labeled for code review? | VLM room recall | Dimensions | Compliance-ready? |
| --- | --- | --- | --- | --- |
| **unit_a_labeled** | yes (D1, W1, areas) | ~5/5 rooms, 4/4 doors, 3/3 windows | 20/22 fields | **yes** (with fail-closed on W3) |
| **apartment_simple** | no | ~2/5 spaces | none | **no** |
| **tyneside_flats** | names only | ~6/13 spaces (one flat) | none | **no** |

---

## Takeaways (interview talking points)

1. **Unit A is the eval plan** — we drew it with D/W labels and mm on purpose; that’s why 91% field match is meaningful.
2. **Public plans are stress tests** — VLM does room-type OCR when text exists; it does not reliably segment 3D renders or multi-unit sheets.
3. **Fail closed** — on tyneside/apartment, every compliance question should return **undetermined** (no invented mm). Our agent only runs full RAG on Unit A-shaped facts today.
4. **Next improvement:** split multi-unit sheets (crop / detect panels) or require labeled drawings for production egress review.

Raw JSON: `vision_probe.json`. Unit A scored eval: `vision_results.md`.
