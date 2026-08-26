# Review results (Unit A) — RAG generate

**Generator:** `Qwen/Qwen2.5-0.5B-Instruct` (local, no API key).
**Retriever:** MiniLM cosine top-3 clauses.
**Verdict match vs golden:** 9/12.

The language model answers from retrieved code + plan facts. That is retrieve → augment prompt → generate.

## G01 — MISS

**Question:** Does this unit's exit door meet the dwelling-unit exit clear-width rule?

**Golden verdict:** fail

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-02`, `SPC-EGRESS-08`, `SPC-EGRESS-10`

**Citations:** `SPC-EGRESS-02`, `SPC-EGRESS-08`, `SPC-EGRESS-10`

**Reason:** The code limits for the exit door width and headroom are met by the unit's dimensions provided in the plan.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-02, SPC-EGRESS-08, SPC-EGRESS-10
REASON: The code limits for the exit door width and headroom are met by the unit's dimensions provided in the plan.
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

**Reason:** Both the net clear opening width (min_width_mm) and height (min_height_mm) are not less than 500 mm and 600 mm respectively, meeting the requirements specified by the code.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-WINDOW-03, SPC-WINDOW-04
REASON: Both the net clear opening width (min_width_mm) and height (min_height_mm) are not less than 500 mm and 600 mm respectively, meeting the requirements specified by the code.
```

</details>

## G04 — MATCH

**Question:** Does the living-room glazing meet the daylight rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-06`, `SPC-EGRESS-04`, `SPC-EGRESS-02`

**Citations:** `SPC-WINDOW-06`, `SPC-EGRESS-04`, `SPC-EGRESS-02`

**Reason:** The living-room has glazing of not less than 8 percent of its floor area, meeting the daylight rule specified by SPC-WINDOW-06 and SPC-EGRESS-04.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-WINDOW-06, SPC-EGRESS-04, SPC-EGRESS-02
REASON: The living-room has glazing of not less than 8 percent of its floor area, meeting the daylight rule specified by SPC-WINDOW-06 and SPC-EGRESS-04.
```

</details>

## G05 — MATCH

**Question:** Is an emergency escape opening required in the bedroom, and is one provided?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-WINDOW-01`, `SPC-WINDOW-07`, `SPC-WINDOW-08`

**Citations:** `SPC-WINDOW-01`, `SPC-WINDOW-07`, `SPC-WINDOW-08`

**Reason:** The bedroom's room (R-2) is classified as a sleeping room, so it falls under the exception for two remote unit exits. According to SPC-WINDOW-07, an emergency escape opening is not required in a sleeping room that has a door opening directly to a public way, or that is served by two remote unit-exit doors. Since the bedroom's room is classified as a sleeping room, this rule does not apply. Therefore

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-WINDOW-01, SPC-WINDOW-07, SPC-WINDOW-08
REASON: The bedroom's room (R-2) is classified as a sleeping room, so it falls under the exception for two remote unit exits. According to SPC-WINDOW-07, an emergency escape opening is not required in a sleeping room that has a door opening directly to a public way, or that is served by two remote unit-exit doors. Since the bedroom's room is classified as a sleeping room, this rule does not apply. Therefore
```

</details>

## G06 — MATCH

**Question:** Does the door from the hall into the bedroom meet the habitable-room door width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-04`, `SPC-EGRESS-10`, `SPC-EGRESS-02`

**Citations:** `SPC-EGRESS-04`, `SPC-EGRESS-10`

**Reason:** Both clauses specify that the door from a hall into a habitable room must provide at least 800 mm clear width, and the bedroom's door meets this requirement.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-04, SPC-EGRESS-10
REASON: Both clauses specify that the door from a hall into a habitable room must provide at least 800 mm clear width, and the bedroom's door meets this requirement.
CITATIONS: SPC-EGRESS-04, SPC-EGRESS-10
REASON: Both clauses also mention that the headroom on the exit-access path should be at least 2100 mm, and the bedroom's door meets this requirement as well.
```

</details>

## G07 — MATCH

**Question:** Does the bathroom door meet the bathroom door width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-05`, `SPC-EGRESS-02`, `SPC-EGRESS-10`

**Citations:** `SPC-EGRESS-05`, `SPC-EGRESS-02`, `SPC-EGRESS-10`

**Reason:** The bathroom door meets all the specified dimensions for egress and access, including clear width (min_clear_width_mm = 810) and headroom (min_headroom_mm = 2100).

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-05, SPC-EGRESS-02, SPC-EGRESS-10
REASON: The bathroom door meets all the specified dimensions for egress and access, including clear width (min_clear_width_mm = 810) and headroom (min_headroom_mm = 2100).
```

</details>

## G08 — MATCH

**Question:** Does the hall-to-kitchen cased opening meet the exit-access opening width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-09`, `SPC-EGRESS-10`, `SPC-EGRESS-02`

**Citations:** `SPC-EGRESS-09`, `SPC-EGRESS-10`

**Reason:** Both clauses specify that the cased opening must have a clear width of at least 800 mm, and the code limits for this are 810 mm.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-09, SPC-EGRESS-10
REASON: Both clauses specify that the cased opening must have a clear width of at least 800 mm, and the code limits for this are 810 mm.
The hall-to-kitchen cased opening meets the requirement by having a clear width of 810 mm.
```

</details>

## G09 — MATCH

**Question:** Does the private hall meet the dwelling-unit hall width rule?

**Golden verdict:** pass

**Model verdict:** pass

**Retrieved:** `SPC-EGRESS-11`, `SPC-EGRESS-04`, `SPC-EGRESS-03`

**Citations:** `SPC-EGRESS-11`, `SPC-EGRESS-04`, `SPC-EGRESS-03`

**Reason:** The private hall meets the requirements for both the Egress clause and the Interior Door to Habitable Room clause, as it provides at least 800 mm clear width in the clear.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-11, SPC-EGRESS-04, SPC-EGRESS-03
REASON: The private hall meets the requirements for both the Egress clause and the Interior Door to Habitable Room clause, as it provides at least 800 mm clear width in the clear.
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

**Reason:** Both clauses specify that an R-2 dwelling unit with occupant load not more than 8 may have a single unit exit, but they do not mention the specific dimensions for this case. Therefore, we cannot determine if a second unit exit is required based on the given information alone.

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-EGRESS-07, SPC-WINDOW-07
REASON: Both clauses specify that an R-2 dwelling unit with occupant load not more than 8 may have a single unit exit, but they do not mention the specific dimensions for this case. Therefore, we cannot determine if a second unit exit is required based on the given information alone.
```

</details>

## G12 — MISS

**Question:** Does the bathroom meet the ventilation rule?

**Golden verdict:** undetermined

**Model verdict:** pass

**Retrieved:** `SPC-BATH-01`, `SPC-BATH-02`, `SPC-BATH-03`

**Citations:** `SPC-BATH-01`, `SPC-BATH-02`, `SPC-BATH-03`

**Reason:** The code limits are met as follows:

<details><summary>Raw model output</summary>

```
VERDICT: pass
CITATIONS: SPC-BATH-01, SPC-BATH-02, SPC-BATH-03
REASON: The code limits are met as follows:
- Minimum openable area: 0.15 m² (from SPC-BATH-01)
- Air change rate: 6 air changes per hour (from SPC-BATH-03)

Both factors exceed the required values, so the bathroom meets the ventilation requirement.
```

</details>
