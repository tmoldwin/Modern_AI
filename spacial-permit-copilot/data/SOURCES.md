# Data sources (block 0)

Reference material only. Do **not** index `references/` in RAG. The mini-code we write later is original.

## Floor plans

| File | Source | License |
| --- | --- | --- |
| `floor_plans/apartment_simple.png` | [Apartment.png](https://commons.wikimedia.org/wiki/File:Apartment.png) (Jan Křivka, 2008) | Public domain |
| `floor_plans/tyneside_flats.png` | [Tyneside_flat_floorplan.png](https://commons.wikimedia.org/wiki/File:Tyneside_flat_floorplan.png) (Andy Dingley, 2018) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| `floor_plans/unit_a_labeled.png` | Drawn by us (`draw_unit_a.py`) | Original |
| `floor_plans/unit_a_legend.png` | Drawn by us (`draw_unit_a.py`) | Original |
| `floor_plans/unit_a_facts.json` | Ground truth for Unit A (same numbers as the drawing) | Original |

## Code references (flavor only, not the corpus)

| File | Source | Notes |
| --- | --- | --- |
| `references/osha_1910.36.html` | [29 CFR 1910.36](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.36) | US federal; public domain. Exit width/height. |
| `references/nyc_bb_2023-009.pdf` | [NYC Buildings Bulletin 2023-009](https://www.nyc.gov/assets/buildings/bldgs_bulletins/bb_2023-009.pdf) | Sleeping-room emergency openings. |
| `references/nyc_fdny_chapter10_means_of_egress.pdf` | [NYC FDNY Ch. 10](https://www.nyc.gov/assets/fdny/downloads/pdf/about/Chapter-10.pdf) | Means of egress maintenance. |

## Mini-code (RAG corpus)

| File | Source | License |
| --- | --- | --- |
| `mini_code/clauses.json` | Written by us. IBC/OSHA-flavored numbers, original wording. | Original synthetic. Not a real code. |
| `mini_code/clauses.md` | Same corpus, markdown for reading and RAG chunking | Original synthetic. |

Index `mini_code/` in RAG. Do **not** index `references/`.

## Golden set

| File | Source |
| --- | --- |
| `eval/golden.json` | Written by us. 12 items, Unit A, hard answers. |
| `eval/golden.md` | Same set, table form. |

