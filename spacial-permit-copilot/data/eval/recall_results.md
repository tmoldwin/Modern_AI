# Retrieval results (Unit A)

Each golden question is turned into a MiniLM vector. Each code clause is too. **Cosine similarity** is how aligned those two vectors are: `1.0` = same direction, `0` = unrelated. We keep the 3 closest clauses. That is not pass/fail; it is only “did we fetch the right rule.”

**mean recall@3 = 1.000** — 12/12 questions had every gold clause ID in the top 3.

Model: `sentence-transformers/all-MiniLM-L6-v2` via `transformers` 4.50 (mean-pooled token embeddings, L2-normalized).

## G01 — fail

**Question:** Does this unit's exit door meet the dwelling-unit exit clear-width rule?

**Should retrieve:** `SPC-EGRESS-02`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-EGRESS-02` | 0.658 | yes | Dwelling-unit exit door clear width |
| 2 | `SPC-EGRESS-08` | 0.580 |  | Unit exit door swing |
| 3 | `SPC-EGRESS-10` | 0.533 |  | Exit-access headroom |

## G02 — pass

**Question:** Does the bedroom emergency-escape window meet the net clear area rule?

**Should retrieve:** `SPC-WINDOW-02`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-WINDOW-02` | 0.649 | yes | Emergency-escape net clear area |
| 2 | `SPC-WINDOW-01` | 0.607 |  | Emergency escape required in sleeping rooms |
| 3 | `SPC-WINDOW-03` | 0.558 |  | Emergency-escape minimum width and height |

## G03 — pass

**Question:** Does the bedroom emergency-escape window meet the minimum clear width and height?

**Should retrieve:** `SPC-WINDOW-03`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-WINDOW-03` | 0.636 | yes | Emergency-escape minimum width and height |
| 2 | `SPC-WINDOW-04` | 0.609 |  | Emergency-escape sill height |
| 3 | `SPC-WINDOW-02` | 0.591 |  | Emergency-escape net clear area |

## G04 — pass

**Question:** Does the living-room glazing meet the daylight rule?

**Should retrieve:** `SPC-WINDOW-06`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-WINDOW-06` | 0.760 | yes | Daylight in living rooms |
| 2 | `SPC-EGRESS-04` | 0.339 |  | Interior door to a habitable room |
| 3 | `SPC-EGRESS-02` | 0.322 |  | Dwelling-unit exit door clear width |

## G05 — pass

**Question:** Is an emergency escape opening required in the bedroom, and is one provided?

**Should retrieve:** `SPC-WINDOW-01`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-WINDOW-01` | 0.648 | yes | Emergency escape required in sleeping rooms |
| 2 | `SPC-WINDOW-07` | 0.610 |  | Exception: two remote unit exits |
| 3 | `SPC-WINDOW-08` | 0.585 |  | Escape opening may be a door |

## G06 — pass

**Question:** Does the door from the hall into the bedroom meet the habitable-room door width rule?

**Should retrieve:** `SPC-EGRESS-04`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-EGRESS-04` | 0.608 | yes | Interior door to a habitable room |
| 2 | `SPC-EGRESS-10` | 0.452 |  | Exit-access headroom |
| 3 | `SPC-EGRESS-02` | 0.438 |  | Dwelling-unit exit door clear width |

## G07 — pass

**Question:** Does the bathroom door meet the bathroom door width rule?

**Should retrieve:** `SPC-EGRESS-05`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-EGRESS-05` | 0.538 | yes | Bathroom door clear width |
| 2 | `SPC-EGRESS-02` | 0.476 |  | Dwelling-unit exit door clear width |
| 3 | `SPC-EGRESS-10` | 0.463 |  | Exit-access headroom |

## G08 — pass

**Question:** Does the hall-to-kitchen cased opening meet the exit-access opening width rule?

**Should retrieve:** `SPC-EGRESS-09`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-EGRESS-09` | 0.586 | yes | Cased opening in the exit access |
| 2 | `SPC-EGRESS-10` | 0.524 |  | Exit-access headroom |
| 3 | `SPC-EGRESS-02` | 0.464 |  | Dwelling-unit exit door clear width |

## G09 — pass

**Question:** Does the private hall meet the dwelling-unit hall width rule?

**Should retrieve:** `SPC-EGRESS-11`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-EGRESS-11` | 0.589 | yes | Dwelling-unit hall width |
| 2 | `SPC-EGRESS-04` | 0.468 |  | Interior door to a habitable room |
| 3 | `SPC-EGRESS-03` | 0.465 |  | Public corridor width |

## G10 — 6 persons

**Question:** What is the occupant load of this dwelling unit?

**Should retrieve:** `SPC-LOAD-01`, `SPC-LOAD-02`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-LOAD-01` | 0.564 | yes | Occupant load, dwelling unit |
| 2 | `SPC-LOAD-02` | 0.428 | yes | Floor area included in occupant load |
| 3 | `SPC-ADMIN-02` | 0.337 |  | R-2 dwelling-unit occupancy |

## G11 — pass

**Question:** Is a second unit exit required?

**Should retrieve:** `SPC-EGRESS-07`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-EGRESS-07` | 0.604 | yes | Single unit exit permitted |
| 2 | `SPC-WINDOW-07` | 0.544 |  | Exception: two remote unit exits |
| 3 | `SPC-EGRESS-08` | 0.426 |  | Unit exit door swing |

## G12 — undetermined

**Question:** Does the bathroom meet the ventilation rule?

**Should retrieve:** `SPC-BATH-01`

**recall@3:** 1.00

| rank | clause | cosine | gold hit | title |
| --- | --- | --- | --- | --- |
| 1 | `SPC-BATH-01` | 0.649 | yes | Bathroom ventilation required |
| 2 | `SPC-BATH-02` | 0.563 |  | Bathroom window used for ventilation |
| 3 | `SPC-BATH-03` | 0.550 |  | Bathroom mechanical exhaust |
