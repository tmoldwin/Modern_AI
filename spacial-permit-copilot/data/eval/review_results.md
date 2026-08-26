# Review results (Unit A) — RAG generate

**Generator:** `Qwen/Qwen2.5-0.5B-Instruct`.
**Retriever:** MiniLM cosine top-3 clauses.
**Verdict match vs golden:** 9/12.

Retrieve → augment prompt with plan facts + clauses → generate.

## G01 — MISS

**Question:** Does this unit's exit door meet the dwelling-unit exit clear-width rule?

**Golden verdict:** fail

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-02`, `SPC-EGRESS-08`, `SPC-EGRESS-10`

**Citations:** `SPC-EGRESS-02`, `SPC-EGRESS-08`, `SPC-EGRESS-10`

**Reason:** The code limits for the exit door width and headroom are applied correctly, meeting the requirement for the specified units.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-02, SPC-EGRESS-08, SPC-EGRESS-10
REASON: The code limits for the exit door width and headroom are applied correctly, meeting the requirement for the specified units.
```

</details>

## G02 — MATCH

**Question:** Does the bedroom emergency-escape window meet the net clear area rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-02`, `SPC-WINDOW-01`, `SPC-WINDOW-03`

**Citations:** `SPC-WINDOW-02`, `SPC-WINDOW-01`, `SPC-WINDOW-03`

**Reason:** The bedroom emergency escape window meets the net clear area requirement as it has a net clear opening of not less than 0.50 m².

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-WINDOW-02, SPC-WINDOW-01, SPC-WINDOW-03
REASON: The bedroom emergency escape window meets the net clear area requirement as it has a net clear opening of not less than 0.50 m².
```

</details>

## G03 — MATCH

**Question:** Does the bedroom emergency-escape window meet the minimum clear width and height?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-03`, `SPC-WINDOW-04`, `SPC-WINDOW-02`

**Citations:** `SPC-WINDOW-03`, `SPC-WINDOW-04`

**Reason:** Both the net clear opening dimensions are not less than 500 mm wide and not less than 600 mm high as per the code limits provided.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-WINDOW-03, SPC-WINDOW-04
REASON: Both the net clear opening dimensions are not less than 500 mm wide and not less than 600 mm high as per the code limits provided.
The bedroom emergency escape window meets the minimum clear width and height requirements.
```

</details>

## G04 — MATCH

**Question:** Does the living-room glazing meet the daylight rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-06`, `SPC-EGRESS-04`, `SPC-EGRESS-02`

**Citations:** `SPC-WINDOW-06`, `SPC-EGRESS-04`, `SPC-EGRESS-02`

**Reason:** The living-room has glazing of not less than 8 percent of its floor area and meets the daylight rule requirements set by the codes.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-WINDOW-06, SPC-EGRESS-04, SPC-EGRESS-02
REASON: The living-room has glazing of not less than 8 percent of its floor area and meets the daylight rule requirements set by the codes.
```

</details>

## G05 — MATCH

**Question:** Is an emergency escape opening required in the bedroom, and is one provided?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-01`, `SPC-WINDOW-07`, `SPC-WINDOW-08`

**Citations:** `SPC-WINDOW-01`, `SPC-WINDOW-07`, `SPC-WINDOW-08`

**Reason:** The bedroom's emergency escape opening is located within the bedroom itself, meeting the criteria for an emergency escape opening specified in clause SPC-WINDOW-01.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-WINDOW-01, SPC-WINDOW-07, SPC-WINDOW-08
REASON: The bedroom's emergency escape opening is located within the bedroom itself, meeting the criteria for an emergency escape opening specified in clause SPC-WINDOW-01.
```

</details>

## G06 — MATCH

**Question:** Does the door from the hall into the bedroom meet the habitable-room door width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-04`, `SPC-EGRESS-10`, `SPC-EGRESS-02`

**Citations:** `SPC-EGRESS-04`, `SPC-EGRESS-10`

**Reason:** Both codes specify a minimum clear width of 800 mm for doors leading to habitable rooms, and the bedroom's door meets this requirement.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-04, SPC-EGRESS-10
REASON: Both codes specify a minimum clear width of 800 mm for doors leading to habitable rooms, and the bedroom's door meets this requirement.
```

</details>

## G07 — MATCH

**Question:** Does the bathroom door meet the bathroom door width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-05`, `SPC-EGRESS-02`, `SPC-EGRESS-10`

**Citations:** `SPC-EGRESS-05`, `SPC-EGRESS-02`

**Reason:** The bathroom door meets the requirement for a minimum clear width of 700 mm based on the retrieved code limits.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-05, SPC-EGRESS-02
REASON: The bathroom door meets the requirement for a minimum clear width of 700 mm based on the retrieved code limits.
```

</details>

## G08 — MATCH

**Question:** Does the hall-to-kitchen cased opening meet the exit-access opening width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-09`, `SPC-EGRESS-10`, `SPC-EGRESS-02`

**Citations:** `SPC-EGRESS-09`, `SPC-EGRESS-10`

**Reason:** Both codes specify a minimum clear width of 800 mm for cased openings within the exit access, and the hall-to-kitchen cased opening meets this requirement.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-09, SPC-EGRESS-10
REASON: Both codes specify a minimum clear width of 800 mm for cased openings within the exit access, and the hall-to-kitchen cased opening meets this requirement.
```

</details>

## G09 — MATCH

**Question:** Does the private hall meet the dwelling-unit hall width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-11`, `SPC-EGRESS-04`, `SPC-EGRESS-03`

**Citations:** `SPC-EGRESS-11`, `SPC-EGRESS-04`, `SPC-EGRESS-03`

**Reason:** The private hall meets the requirements for both the egress clause and the corridor width clause, as it has a clear width of at least 1000 mm in the clear.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-11, SPC-EGRESS-04, SPC-EGRESS-03
REASON: The private hall meets the requirements for both the egress clause and the corridor width clause, as it has a clear width of at least 1000 mm in the clear.
```

</details>

## G10 — MISS

**Question:** What is the occupant load of this dwelling unit?

**Golden verdict:** 6 persons

**Model verdict:** pass

**Retrieved:** `SPC-LOAD-01`, `SPC-LOAD-02`, `SPC-ADMIN-02`

**Citations:** `SPC-LOAD-01`, `SPC-LOAD-02`

**Reason:** The code limits are applied correctly, and the occupant load calculation is based on the provided facts and the relevant clause limits.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-LOAD-01, SPC-LOAD-02
REASON: The code limits are applied correctly, and the occupant load calculation is based on the provided facts and the relevant clause limits.
```

</details>

## G11 — MATCH

**Question:** Is a second unit exit required?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-07`, `SPC-WINDOW-07`, `SPC-EGRESS-08`

**Citations:** `SPC-EGRESS-07`, `SPC-WINDOW-07`

**Reason:** Both codes mention exceptions for units with an occupant load not exceeding 8, indicating that a second unit exit is not required under these conditions.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-07, SPC-WINDOW-07
REASON: Both codes mention exceptions for units with an occupant load not exceeding 8, indicating that a second unit exit is not required under these conditions.
```

</details>

## G12 — MISS

**Question:** Does the bathroom meet the ventilation rule?

**Golden verdict:** undetermined

**Model verdict:** pass

**Retrieved:** `SPC-BATH-01`, `SPC-BATH-02`, `SPC-BATH-03`

**Citations:** `SPC-BATH-01`, `SPC-BATH-02`

**Reason:** The code limits are met as follows:

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: [SPC-BATH-01, SPC-BATH-02]
REASON: The code limits are met as follows:
- Minimum openable m²: 0.15
- Air changes per hour: 6
Both measurements are within the specified limits, so the bathroom meets the ventilation requirement.
```

</details>
