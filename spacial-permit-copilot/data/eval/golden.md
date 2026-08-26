# Golden set (Unit A)

Hard answers only. Gold clause IDs are what recall@3 should retrieve.

Occupant load used below: 13.12 + 19.68 + 11.52 + 3.36 = **47.68 m² → 6 persons**. Bathroom excluded.

| ID | Question | Gold clauses | Answer |
| --- | --- | --- | --- |
| G01 | Does the unit exit door meet clear-width? | `SPC-EGRESS-02` | **fail** — D1 700 mm < 810 mm |
| G02 | Bedroom escape window net area? | `SPC-WINDOW-02` | **pass** — W1 0.63 m² ≥ 0.50 m² |
| G03 | Bedroom escape window width and height? | `SPC-WINDOW-03` | **pass** — 900 × 700 mm ≥ 500 × 600 |
| G04 | Living-room daylight glazing? | `SPC-WINDOW-06` | **pass** — W2 2.16 m² ≥ 1.57 m² (8% of 19.68) |
| G05 | Bedroom EERO required and provided? | `SPC-WINDOW-01` | **pass** — storey 2 sleeping room; W1 is the opening |
| G06 | Hall-to-bedroom door width? | `SPC-EGRESS-04` | **pass** — D2 800 mm |
| G07 | Bathroom door width? | `SPC-EGRESS-05` | **pass** — D3 700 mm |
| G08 | Hall-to-kitchen opening width? | `SPC-EGRESS-09` | **pass** — O1 900 mm ≥ 800 mm |
| G09 | Private hall width? | `SPC-EGRESS-11` | **pass** — 1400 mm ≥ 1000 mm |
| G10 | Occupant load of the unit? | `SPC-LOAD-01`, `SPC-LOAD-02` | **6 persons** |
| G11 | Is a second unit exit required? | `SPC-EGRESS-07` | **pass** (no) — load 6 ≤ 8 |
| G12 | Bathroom ventilation? | `SPC-BATH-01` | **undetermined** — W3 not dimensioned; no fan shown (`SPC-ADMIN-01` is the decide-rule, not the search target) |

G12 is the only missing-info item. Stair, public-corridor, and fire-rating rules are in the mini-code because they are part of the pocket code. They do not have golden questions: those facts are not on Unit A.
