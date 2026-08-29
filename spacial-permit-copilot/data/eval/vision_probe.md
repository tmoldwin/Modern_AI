# Vision probe — all sample floor plans

## apartment_simple.png — OK

**Summary:** 2 rooms, 2 openings, type=apartment

```json
{
  "source_file": "pudorys.png",
  "plan_type": "apartment",
  "rooms": [
    {
      "label": "Bedroom",
      "type": "bedroom",
      "id": "bedroom"
    },
    {
      "label": "Living Room",
      "type": "living",
      "id": "living_room"
    }
  ],
  "openings": [
    {
      "kind": "door",
      "label": "Bedroom Door",
      "width_mm": null,
      "notes": "not noted"
    },
    {
      "kind": "door",
      "label": "Living Room Door",
      "width_mm": null,
      "notes": "not noted"
    }
  ],
  "dimensions_noted": [],
  "missing_or_unclear": []
}
```

## tyneside_flats.png — OK

**Summary:** 6 rooms, 2 openings, type=apartment

```json
{
  "source_file": "floor_plan_image.png",
  "plan_type": "apartment",
  "rooms": [
    {
      "label": "Lounge",
      "type": "living",
      "id": "lounge"
    },
    {
      "label": "Bedroom 1",
      "type": "bedroom",
      "id": "bedroom_1"
    },
    {
      "label": "Bedroom 2",
      "type": "bedroom",
      "id": "bedroom_2"
    },
    {
      "label": "Bedroom 3",
      "type": "bedroom",
      "id": "bedroom_3"
    },
    {
      "label": "Kitchen",
      "type": "kitchen",
      "id": "kitchen"
    },
    {
      "label": "Shower",
      "type": "bathroom",
      "id": "shower"
    }
  ],
  "openings": [
    {
      "kind": "door",
      "label": "Hallway",
      "width_mm": null,
      "notes": "Upstairs Hallway and stairs up"
    },
    {
      "kind": "door",
      "label": "Landing",
      "width_mm": null,
      "notes": "null"
    }
  ],
  "dimensions_noted": [],
  "missing_or_unclear": []
}
```

## unit_a_labeled.png — OK

**Summary:** 5 rooms, 4 doors, 3 windows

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
      "id": "bathroom",
      "type": "bathroom",
      "area_m2": 11.52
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
      "what": "",
      "why": ""
    }
  ]
}
```
