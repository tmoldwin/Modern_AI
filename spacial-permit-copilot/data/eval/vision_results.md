# Vision eval — Unit A floor plan

**Image:** `unit_a_labeled.png`
**Reference:** `unit_a_facts.json`
**Score:** 20/22 fields match (91%)

| Field | Expected | Predicted | OK? |
| --- | --- | --- | --- |
| `occupancy_group` | "R-2" | "R-2" | yes |
| `storey_above_grade` | 2 | 2 | yes |
| `room.bedroom.area_m2` | 13.12 | 13.12 | yes |
| `room.living.area_m2` | 19.68 | 19.68 | yes |
| `room.kitchen.area_m2` | 11.52 | 11.52 | yes |
| `room.bathroom.area_m2` | 4.32 | 11.52 | **no** |
| `room.hall.area_m2` | 3.36 | null | **no** |
| `door.D1.clear_width_mm` | 700 | 700 | yes |
| `door.D2.clear_width_mm` | 800 | 800 | yes |
| `door.D3.clear_width_mm` | 700 | 700 | yes |
| `door.O1.clear_width_mm` | 900 | 900 | yes |
| `window.W1.width_mm` | 900 | 900 | yes |
| `window.W1.height_mm` | 700 | 700 | yes |
| `window.W1.clear_opening_m2` | 0.63 | 0.63 | yes |
| `window.W1.noted_on_drawing` | true | true | yes |
| `window.W2.width_mm` | 1800 | 1800 | yes |
| `window.W2.height_mm` | 1200 | 1200 | yes |
| `window.W2.clear_opening_m2` | 2.16 | 2.16 | yes |
| `window.W2.noted_on_drawing` | true | true | yes |
| `window.W3.width_mm` | null | null | yes |
| `window.W3.height_mm` | null | null | yes |
| `window.W3.noted_on_drawing` | false | false | yes |

**Misses (2):**

- `room.bathroom.area_m2`: expected 4.32, got 11.52
- `room.hall.area_m2`: expected 3.36, got None

## Raw model output

```
```json
{
  "unit_id": "unit_a",
  "occupancy_group": "R-2",
  "storey_above_grade": 2,
  "rooms": [
    {
      "id": "bedroom",
      "type": "bedroom",
      "area_m2": 13.12
    },
    {
      "id": "living",
      "type": "living",
      "area_m2": 19.68
    },
    {
      "id": "kitchen",
      "type": "kitchen",
      "area_m2": 11.52
    },
    {
      "id": "hall",
      "type": "hallway",
      "area_m2": null
    },
    {
      "id": "bath",
      "type": "bathroom",
      "area_m2": 4.80 * 2.40
    }
  ],
  "doors": [
    {
      "id": "D1",
      "clear_width_mm": 700,
      "role": "unit_exit"
    },
    {
      "id": "D2",
      "clear_width_mm": 800,
      "role": "interior"
    },
    {
      "id": "D3",
      "clear_width_mm": 700,
      "role": "interior"
    },
    {
      "id": "O1",
      "clear_width_mm": 900,
      "role": "cased_opening"
    }
  ],
  "windows": [
    {
      "id": "W1",
      "room": "bedroom",
      "width_mm": 900,
      "height_mm": 700,
      "clear_opening_m2": 0.63,
      "noted_on_drawing": true
    },
    {
      "id": "W2",
      "room": "living",
      "width_mm": 1800,
      "height_mm": 1200,
      "clear_opening_m2": 2.16,
      "noted_on_drawing": true
    },
    {
      "id": "W3",
      "room": "bathroom",
      "width_mm": null,
      "height_mm": null,
      "clear_opening_m2": null,
      "noted_on_drawing": false
    }
  ],
  "missing_measurements": [
    {
      "id": "W3",
      "what": "...",
      "why": "..."
    }
  ]
}
```
```
