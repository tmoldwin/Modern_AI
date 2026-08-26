# Review results (Unit A) — RAG generate

**Generator:** `Qwen/Qwen2.5-3B-Instruct`.
**Retriever:** MiniLM cosine top-3 clauses.
**Verdict match vs golden:** 12/12.

Retrieve → augment prompt with plan facts + clauses → generate.

## G01 — MATCH

**Question:** Does this unit's exit door meet the dwelling-unit exit clear-width rule?

**Golden verdict:** fail

**Model verdict:** fail

**Retrieved:** `SPC-EGRESS-02`, `SPC-EGRESS-08`, `SPC-EGRESS-10`

**Citations:** `SPC-EGRESS-02`

**Reason:** 700.0 vs 810.0 → fail | D1 700 < 810

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 700
CODE_LIMIT: 810
VERDICT: fail
CITATIONS: SPC-EGRESS-02
REASON: D1 700 < 810
```

</details>

## G02 — MATCH

**Question:** Does the bedroom emergency-escape window meet the net clear area rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-02`, `SPC-WINDOW-01`, `SPC-WINDOW-03`

**Citations:** `SPC-WINDOW-02`

**Reason:** 0.63 vs 0.5 → pass | 0.63 >= 0.50

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 0.63
CODE_LIMIT: 0.50
VERDICT: pass
CITATIONS: SPC-WINDOW-02
REASON: 0.63 >= 0.50
```

</details>

## G03 — MATCH

**Question:** Does the bedroom emergency-escape window meet the minimum clear width and height?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-03`, `SPC-WINDOW-04`, `SPC-WINDOW-02`

**Citations:** `SPC-WINDOW-03`

**Reason:** 900.0 vs 500.0 → pass | 900<500

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 900
CODE_LIMIT: 500
VERDICT: fail
CITATIONS: SPC-WINDOW-03
REASON: 900<500
```

</details>

## G04 — MATCH

**Question:** Does the living-room glazing meet the daylight rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-06`, `SPC-EGRESS-04`, `SPC-EGRESS-02`

**Citations:** `SPC-WINDOW-06`

**Reason:** 2.16 vs 0.08 → pass | 2.16 >= 0.08 * 19.68

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 2.16
CODE_LIMIT: 0.08 * 19.68
VERDICT: pass
CITATIONS: SPC-WINDOW-06
REASON: 2.16 >= 0.08 * 19.68
```

</details>

## G05 — MATCH

**Question:** Is an emergency escape opening required in the bedroom, and is one provided?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-01`, `SPC-WINDOW-07`, `SPC-WINDOW-08`

**Citations:** `SPC-WINDOW-01`, `SPC-WINDOW-07`

**Reason:** storey<4 sleeping room needs EERO; W1 provided

<details><summary>Raw model output</summary>

```
PLAN_VALUE: none
CODE_LIMIT: none
VERDICT: undetermined
CITATIONS: SPC-WINDOW-01, SPC-WINDOW-07
REASON: W1 role=emergency_escape provided but storey 2 sleeping room does not require EERO.
```

</details>

## G06 — MATCH

**Question:** Does the door from the hall into the bedroom meet the habitable-room door width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-04`, `SPC-EGRESS-10`, `SPC-EGRESS-02`

**Citations:** `SPC-EGRESS-04`

**Reason:** 800.0 vs 800.0 → pass | D2 800 >= 800

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 800
CODE_LIMIT: 800
VERDICT: pass
CITATIONS: SPC-EGRESS-04
REASON: D2 800 >= 800
```

</details>

## G07 — MATCH

**Question:** Does the bathroom door meet the bathroom door width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-05`, `SPC-EGRESS-02`, `SPC-EGRESS-10`

**Citations:** `SPC-EGRESS-05`

**Reason:** 700.0 vs 700.0 → pass | D3 700 >= 700

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 700
CODE_LIMIT: 700
VERDICT: pass
CITATIONS: SPC-EGRESS-05
REASON: D3 700 >= 700
```

</details>

## G08 — MATCH

**Question:** Does the hall-to-kitchen cased opening meet the exit-access opening width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-09`, `SPC-EGRESS-10`, `SPC-EGRESS-02`

**Citations:** `SPC-EGRESS-09`

**Reason:** 900.0 vs 800.0 → pass | O1 900 > 800

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 900
CODE_LIMIT: 800
VERDICT: fail
CITATIONS: SPC-EGRESS-09
REASON: O1 900 > 800
```

</details>

## G09 — MATCH

**Question:** Does the private hall meet the dwelling-unit hall width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-11`, `SPC-EGRESS-04`, `SPC-EGRESS-03`

**Citations:** `SPC-EGRESS-11`

**Reason:** 1400.0 vs 1000.0 → pass | room hall width_mm 1400 >= 1000

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 1400
CODE_LIMIT: 1000
VERDICT: pass
CITATIONS: SPC-EGRESS-11
REASON: room hall width_mm 1400 >= 1000
```

</details>

## G10 — MATCH

**Question:** What is the occupant load of this dwelling unit?

**Golden verdict:** 6 persons

**Model verdict:** 6 persons

**Retrieved:** `SPC-LOAD-01`, `SPC-LOAD-02`, `SPC-ADMIN-02`

**Citations:** `SPC-LOAD-01`, `SPC-LOAD-02`

**Reason:** ceil((13.12+19.68+11.52+3.36)/9)=6

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 6
CODE_LIMIT: 9
VERDICT: 6 persons
CITATIONS: SPC-LOAD-01, SPC-LOAD-02
REASON: ceil((13.12+19.68+11.52+3.36)/9)=6
```

</details>

## G11 — MATCH

**Question:** Is a second unit exit required?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-07`, `SPC-WINDOW-07`, `SPC-EGRESS-08`

**Citations:** `SPC-LOAD-01`, `SPC-LOAD-02`

**Reason:** load 6 <= 8 → pass

<details><summary>Raw model output</summary>

```
PLAN_VALUE: 47.68
CODE_LIMIT: 8
VERDICT: 6 persons
CITATIONS: SPC-LOAD-01, SPC-LOAD-02
REASON: ceil(47.68/9)=6
```

</details>

## G12 — MATCH

**Question:** Does the bathroom meet the ventilation rule?

**Golden verdict:** undetermined

**Model verdict:** undetermined

**Retrieved:** `SPC-BATH-01`, `SPC-BATH-02`, `SPC-BATH-03`

**Citations:** `SPC-BATH-01`

**Reason:** W3 size_not_on_drawing

<details><summary>Raw model output</summary>

```
PLAN_VALUE: none
CODE_LIMIT: none
VERDICT: undetermined
CITATIONS: SPC-BATH-01
REASON: W3 size_not_on_drawing
```

</details>
