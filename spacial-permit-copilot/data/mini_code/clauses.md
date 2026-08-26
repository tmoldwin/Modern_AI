# SPC Mini-Code

*Corpus:* spc-mini-code-v1.
*Units:* mm and m² unless noted.

Synthetic pocket code for the Permit Copilot assignment. Not a real statute. Do not use for actual permits. Numbers are IBC/OSHA-flavored and original in wording.

JSON source of truth: clauses.json. This file is the readable / RAG-chunk copy.

## Contents

- **admin:** [SPC-ADMIN-01](#spc-admin-01)
- **occupancy:** [SPC-ADMIN-02](#spc-admin-02)
- **egress:** [SPC-EGRESS-01](#spc-egress-01), [SPC-EGRESS-02](#spc-egress-02), [SPC-EGRESS-03](#spc-egress-03), [SPC-EGRESS-04](#spc-egress-04), [SPC-EGRESS-05](#spc-egress-05), [SPC-EGRESS-06](#spc-egress-06), [SPC-EGRESS-07](#spc-egress-07), [SPC-EGRESS-08](#spc-egress-08), [SPC-EGRESS-09](#spc-egress-09), [SPC-EGRESS-10](#spc-egress-10), [SPC-EGRESS-11](#spc-egress-11)
- **window:** [SPC-WINDOW-01](#spc-window-01), [SPC-WINDOW-02](#spc-window-02), [SPC-WINDOW-03](#spc-window-03), [SPC-WINDOW-04](#spc-window-04), [SPC-WINDOW-05](#spc-window-05), [SPC-WINDOW-06](#spc-window-06), [SPC-WINDOW-07](#spc-window-07), [SPC-WINDOW-08](#spc-window-08)
- **bath:** [SPC-BATH-01](#spc-bath-01), [SPC-BATH-02](#spc-bath-02), [SPC-BATH-03](#spc-bath-03)
- **load:** [SPC-LOAD-01](#spc-load-01), [SPC-LOAD-02](#spc-load-02)
- **stair:** [SPC-STAIR-01](#spc-stair-01), [SPC-STAIR-02](#spc-stair-02), [SPC-STAIR-03](#spc-stair-03)
- **fire:** [SPC-FIRE-01](#spc-fire-01), [SPC-FIRE-02](#spc-fire-02)
- **mech:** [SPC-MECH-01](#spc-mech-01)

## Admin

### SPC-ADMIN-01 — Determine compliance only from shown dimensions

A reviewer shall decide pass or fail only from dimensions and notes that appear on the drawings. If a required measurement is not shown, the item shall be recorded as undetermined. The reviewer shall not assume, interpolate, or invent a missing value.

## Occupancy

### SPC-ADMIN-02 — R-2 dwelling-unit occupancy


A self-contained apartment used as a residence, with cooking and sanitary facilities, is occupancy group R-2 for this code. Group R-2 dwelling units on storeys 1 through 3 above grade shall meet the sleeping-room escape and unit-exit rules in this code.

## Egress

### SPC-EGRESS-01 — Means of egress, defined


A means of egress is a continuous, unobstructed path from any occupied point in the dwelling unit to a public corridor or public way. It includes the unit exit door and the exit-access rooms and openings that lead to that door.

### SPC-EGRESS-02 — Dwelling-unit exit door clear width


The door that discharges from an R-2 dwelling unit into a public corridor shall provide not less than 810 mm clear width when standing open. Clear width is the unobstructed opening between stops, not the door-leaf size on the schedule.

**Limits:** min_clear_width_mm = 810

### SPC-EGRESS-03 — Public corridor width


A public corridor serving R-2 dwelling units shall be not less than 1100 mm wide in the clear. This requirement applies to the corridor outside the unit, not to the unit exit door.

**Limits:** min_clear_width_mm = 1100

### SPC-EGRESS-04 — Interior door to a habitable room


A door from a hall into a habitable room (living room or bedroom) shall provide not less than 800 mm clear width.

**Limits:** min_clear_width_mm = 800

### SPC-EGRESS-05 — Bathroom door clear width


A door to a bathroom or water-closet room shall provide not less than 700 mm clear width.

**Limits:** min_clear_width_mm = 700

### SPC-EGRESS-06 — Egress path kept clear


Required egress openings, including the unit exit door, shall remain unobstructed. Furniture, gates, or stored items shall not reduce the clear width below the minimum in this chapter.

### SPC-EGRESS-07 — Single unit exit permitted


An R-2 dwelling unit with occupant load not more than 8 may have a single unit exit, provided that exit complies with SPC-EGRESS-02 and each sleeping room complies with the emergency-escape rules.

### SPC-EGRESS-08 — Unit exit door swing


The dwelling-unit exit door may swing into the unit. It shall not swing into the public corridor in a way that reduces the corridor clear width below SPC-EGRESS-03 while the door is fully open.

### SPC-EGRESS-09 — Cased opening in the exit access


A cased opening (no door) that forms part of the exit access inside the unit shall be not less than 800 mm wide in the clear.

**Limits:** min_clear_width_mm = 800

### SPC-EGRESS-10 — Exit-access headroom


Headroom on the exit-access path shall be not less than 2100 mm. This clause does not set door width.

**Limits:** min_headroom_mm = 2100

### SPC-EGRESS-11 — Dwelling-unit hall width


A private hall inside an R-2 dwelling unit that leads to the unit exit shall be not less than 1000 mm wide in the clear.

**Limits:** min_clear_width_mm = 1000

## Window

### SPC-WINDOW-01 — Emergency escape required in sleeping rooms


Each sleeping room in an R-2 dwelling unit on a storey less than four storeys above grade shall have at least one emergency escape and rescue opening to the exterior. A living-room window does not satisfy this rule for the bedroom.

### SPC-WINDOW-02 — Emergency-escape net clear area


An emergency escape and rescue opening shall provide a net clear opening of not less than 0.50 m². Net clear area is the actual openable area, width times height of the clear opening.

**Limits:** min_clear_opening_m2 = 0.5

### SPC-WINDOW-03 — Emergency-escape minimum width and height


The net clear opening shall be not less than 500 mm wide and not less than 600 mm high. Meeting the area in SPC-WINDOW-02 does not waive either dimension.

**Limits:** min_width_mm = 500, min_height_mm = 600

### SPC-WINDOW-04 — Emergency-escape sill height


The sill of an emergency escape opening shall be not more than 1100 mm above the finished floor of the sleeping room.

**Limits:** max_sill_height_mm = 1100

### SPC-WINDOW-05 — Escape opening operable from inside


The emergency escape opening shall be operable from inside the sleeping room without a key, tool, or special knowledge.

### SPC-WINDOW-06 — Daylight in living rooms


A living room shall have glazing of not less than 8 percent of the floor area of that room. This is a daylight rule. It does not replace the sleeping-room emergency-escape requirements.

**Limits:** min_glazing_fraction_of_floor = 0.08

### SPC-WINDOW-07 — Exception: two remote unit exits


Emergency escape openings are not required in a sleeping room that has a door opening directly to a public way, or that is served by two remote unit-exit doors leading in opposite directions. A single door to a public corridor does not qualify.

### SPC-WINDOW-08 — Escape opening may be a door


An exterior door from the sleeping room that meets SPC-WINDOW-02 through SPC-WINDOW-05 may serve as the emergency escape opening. An interior door to a hall does not qualify.

## Bath

### SPC-BATH-01 — Bathroom ventilation required


Each bathroom shall be ventilated by mechanical exhaust or by an openable exterior window. One of the two methods shall be provided. A window that is drawn but not dimensioned cannot be used to demonstrate compliance.

### SPC-BATH-02 — Bathroom window used for ventilation


Where a bathroom relies on a window instead of mechanical exhaust, the window shall provide a net openable area of not less than 0.15 m².

**Limits:** min_openable_m2 = 0.15

### SPC-BATH-03 — Bathroom mechanical exhaust


Where a bathroom relies on mechanical exhaust instead of an openable window, the fan shall provide not less than 6 air changes per hour and shall discharge to the exterior. Exhaust equipment that is not shown on the drawings shall not be assumed to exist.

**Limits:** min_air_changes_per_hour = 6

## Load

### SPC-LOAD-01 — Occupant load, dwelling unit


Occupant load for an R-2 dwelling unit shall be the unit floor area divided by 9 m² per person, rounded up to the next whole person, but not less than 2 persons.

**Limits:** m2_per_person = 9, minimum_persons = 2

### SPC-LOAD-02 — Floor area included in occupant load


For SPC-LOAD-01, include habitable rooms and the kitchen. Do not include the bathroom. Include the private hall.

## Stair

### SPC-STAIR-01 — Stair riser height


Where stairs are provided, the riser height shall be not more than 175 mm. This clause applies only if a stair is shown.

**Limits:** max_riser_mm = 175

### SPC-STAIR-02 — Stair tread depth


Where stairs are provided, the tread depth (run) shall be not less than 250 mm.

**Limits:** min_run_mm = 250

### SPC-STAIR-03 — Stair clear width


A stair serving a dwelling unit shall be not less than 900 mm wide in the clear.

**Limits:** min_clear_width_mm = 900

## Fire

### SPC-FIRE-01 — Unit entry-door fire rating


The door from an R-2 dwelling unit to a public corridor shall be a fire door assembly with a fire-resistance rating of not less than 30 minutes. This clause does not set clear width.

**Limits:** min_rating_minutes = 30

### SPC-FIRE-02 — Public-corridor fire rating


Walls of a public corridor serving R-2 units shall have a fire-resistance rating of not less than 60 minutes. This clause does not apply to partitions inside the dwelling unit.

**Limits:** min_rating_minutes = 60

## Mech

### SPC-MECH-01 — Kitchen exhaust


A kitchen in an R-2 dwelling unit shall have either an openable exterior window or a mechanical range hood discharging to the exterior. This clause does not govern bathroom ventilation.
