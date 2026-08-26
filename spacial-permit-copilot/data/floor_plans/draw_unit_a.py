"""Draw Unit A and write matching ground-truth JSON.

Run from anywhere:
    python spacial-permit-copilot/data/floor_plans/draw_unit_a.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle

HERE = Path(__file__).resolve().parent
PNG_PATH = HERE / "unit_a_labeled.png"
LEGEND_PATH = HERE / "unit_a_legend.png"
JSON_PATH = HERE / "unit_a_facts.json"

# Geometry in metres (outer face of exterior walls).
X_BATH = 1.80
X_HALL = 3.20
X_MAX = 8.00
Y_SOUTH = 2.40
Y_MAX = 6.50

FACTS = {
    "unit_id": "unit_a",
    "title": "Unit A — 1-bedroom dwelling",
    "jurisdiction_flavor": "Tel Aviv / IBC-style (synthetic; not a real code)",
    "occupancy_group": "R-2",
    "storey_above_grade": 2,
    "drawing_units": "mm",
    "scale": "1:50",
    "overall_size_m": {"x": X_MAX, "y": Y_MAX},
    "rooms": [
        {
            "id": "bedroom",
            "type": "bedroom",
            "width_m": X_HALL,
            "depth_m": round(Y_MAX - Y_SOUTH, 2),
            "area_m2": round(X_HALL * (Y_MAX - Y_SOUTH), 2),
        },
        {
            "id": "living",
            "type": "living",
            "width_m": round(X_MAX - X_HALL, 2),
            "depth_m": round(Y_MAX - Y_SOUTH, 2),
            "area_m2": round((X_MAX - X_HALL) * (Y_MAX - Y_SOUTH), 2),
        },
        {
            "id": "kitchen",
            "type": "kitchen",
            "width_m": round(X_MAX - X_HALL, 2),
            "depth_m": Y_SOUTH,
            "area_m2": round((X_MAX - X_HALL) * Y_SOUTH, 2),
        },
        {
            "id": "bathroom",
            "type": "bathroom",
            "width_m": X_BATH,
            "depth_m": Y_SOUTH,
            "area_m2": round(X_BATH * Y_SOUTH, 2),
        },
        {
            "id": "hall",
            "type": "hall",
            "width_m": round(X_HALL - X_BATH, 2),
            "depth_m": Y_SOUTH,
            "area_m2": round((X_HALL - X_BATH) * Y_SOUTH, 2),
        },
    ],
    "doors": [
        {
            "id": "D1",
            "from": "hall",
            "to": "public_corridor",
            "clear_width_mm": 700,
            "role": "unit_exit",
        },
        {
            "id": "D2",
            "from": "hall",
            "to": "bedroom",
            "clear_width_mm": 800,
            "role": "interior",
        },
        {
            "id": "D3",
            "from": "hall",
            "to": "bathroom",
            "clear_width_mm": 700,
            "role": "interior",
        },
        {
            "id": "O1",
            "from": "hall",
            "to": "kitchen",
            "clear_width_mm": 900,
            "role": "cased_opening",
        },
    ],
    "windows": [
        {
            "id": "W1",
            "room": "bedroom",
            "width_mm": 900,
            "height_mm": 700,
            "sill_height_mm": 900,
            "clear_opening_m2": 0.63,
            "operable": True,
            "noted_on_drawing": True,
            "role": "emergency_escape",
        },
        {
            "id": "W2",
            "room": "living",
            "width_mm": 1800,
            "height_mm": 1200,
            "sill_height_mm": 900,
            "clear_opening_m2": 2.16,
            "operable": True,
            "noted_on_drawing": True,
            "role": "daylight",
        },
        {
            "id": "W3",
            "room": "bathroom",
            "width_mm": None,
            "height_mm": None,
            "sill_height_mm": None,
            "clear_opening_m2": None,
            "operable": None,
            "noted_on_drawing": False,
            "role": "bathroom_ventilation",
        },
    ],
    "missing_measurements": [
        {
            "id": "W3",
            "what": "bathroom window clear opening (width × height)",
            "why": "cannot decide bathroom exhaust / ventilation compliance",
        }
    ],
}


def _wall(ax, x1, y1, x2, y2, lw):
    ax.plot([x1, x2], [y1, y2], color="black", lw=lw, solid_capstyle="butt", zorder=2)


def _gap(ax, x, y, w, h):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor="none", zorder=3))


def _dim_h(ax, x1, x2, y, text, color="#1f4e79"):
    ax.annotate(
        "",
        xy=(x2, y),
        xytext=(x1, y),
        arrowprops=dict(arrowstyle="<->", color=color, lw=0.8),
        zorder=5,
    )
    ax.text(
        (x1 + x2) / 2,
        y + 0.08,
        text,
        ha="center",
        va="bottom",
        fontsize=8,
        color=color,
        zorder=5,
    )


def _dim_v(ax, y1, y2, x, text, color="#1f4e79"):
    ax.annotate(
        "",
        xy=(x, y2),
        xytext=(x, y1),
        arrowprops=dict(arrowstyle="<->", color=color, lw=0.8),
        zorder=5,
    )
    ax.text(
        x - 0.08,
        (y1 + y2) / 2,
        text,
        ha="right",
        va="center",
        fontsize=8,
        color=color,
        rotation=90,
        zorder=5,
    )


def draw_legend() -> None:
    fig, ax = plt.subplots(figsize=(6.4, 8.4), dpi=160)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 6.4)
    ax.set_ylim(0, 8.4)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(3.2, 8.05, "UNIT A  —  LEGEND", ha="center", fontsize=14, fontweight="bold")
    ax.text(
        3.2,
        7.62,
        "How to read the floor-plan markings",
        ha="center",
        fontsize=9,
        color="#333333",
    )

    rows = [
        ("exterior", "Exterior wall"),
        ("interior", "Interior wall (partition)"),
        ("open_plan", "Open plan — dashed line, no wall"),
        ("door", "Door. Arc = swing; hinge is the pivot"),
        ("opening", "Cased opening (gap in the wall, no door)"),
        ("window", "Window in the wall"),
        ("dim", "Dimension — a size that is on the drawing"),
        ("missing", "Missing size — do not invent a number"),
        ("ids", "D = door    W = window    O = opening"),
        ("north", "North — top of the plan sheet is north"),
    ]
    y = 6.95
    xs, xt = 0.45, 1.70
    for kind, label in rows:
        if kind == "exterior":
            ax.plot([xs, xs + 0.95], [y, y], color="black", lw=6.0, solid_capstyle="butt")
        elif kind == "interior":
            ax.plot([xs, xs + 0.95], [y, y], color="black", lw=2.8, solid_capstyle="butt")
        elif kind == "open_plan":
            ax.plot([xs, xs + 0.95], [y, y], color="#666666", lw=1.4, ls=(0, (4, 3)))
        elif kind == "door":
            ax.plot([xs, xs + 0.28], [y, y], color="black", lw=2.6)
            ax.plot([xs + 0.67, xs + 0.95], [y, y], color="black", lw=2.6)
            ax.add_patch(Arc((xs + 0.28, y), 0.78, 0.78, theta1=0, theta2=90, color="black", lw=1.1))
        elif kind == "opening":
            ax.plot([xs, xs + 0.28], [y, y], color="black", lw=2.6)
            ax.plot([xs + 0.67, xs + 0.95], [y, y], color="black", lw=2.6)
        elif kind == "window":
            ax.plot([xs, xs + 0.18], [y, y], color="black", lw=3.4)
            ax.add_patch(
                Rectangle(
                    (xs + 0.18, y - 0.10),
                    0.58,
                    0.20,
                    facecolor="#cfe8ff",
                    edgecolor="#1f4e79",
                    lw=1.1,
                )
            )
            ax.plot([xs + 0.76, xs + 0.95], [y, y], color="black", lw=3.4)
        elif kind == "dim":
            ax.annotate(
                "",
                xy=(xs + 0.95, y),
                xytext=(xs, y),
                arrowprops=dict(arrowstyle="<->", color="#1f4e79", lw=1.0),
            )
        elif kind == "missing":
            ax.text(xs + 0.48, y, "W3 ?", ha="center", va="center", fontsize=11, color="#b00020")
        elif kind == "ids":
            ax.text(xs + 0.48, y, "D1  W1  O1", ha="center", va="center", fontsize=10)
        elif kind == "north":
            ax.annotate(
                "",
                xy=(xs + 0.48, y + 0.22),
                xytext=(xs + 0.48, y - 0.22),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2, mutation_scale=12),
            )
            ax.text(xs + 0.48, y + 0.28, "N", ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.text(xt, y, label, ha="left", va="center", fontsize=10)
        y -= 0.68

    ax.text(
        3.2,
        0.28,
        "Companion to unit_a_labeled.png",
        ha="center",
        fontsize=8,
        color="#555555",
    )
    fig.tight_layout()
    fig.savefig(LEGEND_PATH, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw(facts: dict) -> None:
    fig, ax = plt.subplots(figsize=(11.5, 9.2), dpi=160)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    ext, inn = 5.5, 2.8

    _wall(ax, 0, 0, X_MAX, 0, ext)
    _wall(ax, X_MAX, 0, X_MAX, Y_MAX, ext)
    _wall(ax, X_MAX, Y_MAX, 0, Y_MAX, ext)
    _wall(ax, 0, Y_MAX, 0, 0, ext)
    _wall(ax, X_HALL, 0, X_HALL, Y_MAX, inn)
    _wall(ax, 0, Y_SOUTH, X_HALL, Y_SOUTH, inn)
    _wall(ax, X_BATH, 0, X_BATH, Y_SOUTH, inn)
    ax.plot(
        [X_HALL, X_MAX],
        [Y_SOUTH, Y_SOUTH],
        color="#666666",
        lw=1.2,
        ls=(0, (4, 3)),
        zorder=2,
    )

    # D1 unit exit on south wall of hall, 700 mm, hinge at west jamb, swing in.
    d1_w = 0.70
    d1_x = X_BATH + 0.35
    _gap(ax, d1_x, -0.08, d1_w, 0.16)
    ax.add_patch(
        Arc(
            (d1_x, 0),
            2 * d1_w,
            2 * d1_w,
            theta1=0,
            theta2=90,
            color="black",
            lw=1.0,
            zorder=4,
        )
    )
    ax.plot([d1_x, d1_x + d1_w], [0, 0.02], color="black", lw=1.2, zorder=4)
    ax.text(d1_x + d1_w / 2, -0.42, "D1 EXIT\n700 mm", ha="center", va="top", fontsize=8)

    # D2 bedroom, 800 mm, in hall/bedroom wall, hinge at east jamb, swing into bedroom.
    d2_w = 0.80
    d2_x = X_HALL - 1.10
    _gap(ax, d2_x, Y_SOUTH - 0.08, d2_w, 0.16)
    ax.add_patch(
        Arc(
            (d2_x + d2_w, Y_SOUTH),
            2 * d2_w,
            2 * d2_w,
            theta1=90,
            theta2=180,
            color="black",
            lw=1.0,
            zorder=4,
        )
    )
    ax.text(d2_x + d2_w / 2, Y_SOUTH + 0.18, "D2  800 mm", ha="center", va="bottom", fontsize=8)

    # D3 bathroom, 700 mm, in bath/hall wall, hinge at south jamb, swing into bath.
    d3_w = 0.70
    d3_y = 0.45
    _gap(ax, X_BATH - 0.08, d3_y, 0.16, d3_w)
    ax.add_patch(
        Arc(
            (X_BATH, d3_y),
            2 * d3_w,
            2 * d3_w,
            theta1=90,
            theta2=180,
            color="black",
            lw=1.0,
            zorder=4,
        )
    )
    ax.text(X_BATH + 0.16, d3_y + d3_w / 2, "D3\n700 mm", ha="left", va="center", fontsize=7.5)

    # O1 hall → kitchen, 900 mm cased opening (no door).
    o1_h = 0.90
    o1_y = 1.20
    _gap(ax, X_HALL - 0.08, o1_y, 0.16, o1_h)
    ax.text(X_HALL + 0.18, o1_y + o1_h / 2, "O1  900 mm OPEN", ha="left", va="center", fontsize=7.5)

    def window_slot(x, y, w, h):
        ax.add_patch(
            Rectangle((x, y), w, h, facecolor="#cfe8ff", edgecolor="#1f4e79", lw=1.1, zorder=4)
        )

    # W1 bedroom north wall 900 mm.
    w1_w = 0.90
    w1_x = 1.15
    window_slot(w1_x, Y_MAX - 0.10, w1_w, 0.20)
    ax.text(
        w1_x + w1_w / 2,
        Y_MAX + 0.18,
        "W1  900 × 700 mm  (0.63 m²)",
        ha="center",
        va="bottom",
        fontsize=8,
        color="#1f4e79",
    )

    # W2 living north wall 1800 mm.
    w2_w = 1.80
    w2_x = 4.70
    window_slot(w2_x, Y_MAX - 0.10, w2_w, 0.20)
    ax.text(
        w2_x + w2_w / 2,
        Y_MAX + 0.18,
        "W2  1800 × 1200 mm",
        ha="center",
        va="bottom",
        fontsize=8,
        color="#1f4e79",
    )

    # W3 bathroom west wall — present but not dimensioned.
    window_slot(-0.10, 0.85, 0.20, 0.70)
    ax.annotate(
        "W3  SIZE NOT NOTED\nON DRAWING",
        xy=(-0.12, 1.20),
        xytext=(-1.55, 1.55),
        fontsize=8,
        color="#b00020",
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="->", color="#b00020", lw=0.9),
    )

    ax.text(X_HALL / 2, (Y_SOUTH + Y_MAX) / 2 + 0.25, "BEDROOM", ha="center", fontsize=12, fontweight="bold")
    ax.text(X_HALL / 2, (Y_SOUTH + Y_MAX) / 2 - 0.15, "3.20 × 4.10 m   13.12 m²", ha="center", fontsize=8)
    ax.text((X_HALL + X_MAX) / 2, (Y_SOUTH + Y_MAX) / 2 + 0.35, "LIVING", ha="center", fontsize=12, fontweight="bold")
    ax.text((X_HALL + X_MAX) / 2, (Y_SOUTH + Y_MAX) / 2 - 0.05, "4.80 × 4.10 m   19.68 m²", ha="center", fontsize=8)
    ax.text((X_HALL + X_MAX) / 2, Y_SOUTH / 2 + 0.22, "KITCHEN", ha="center", fontsize=12, fontweight="bold")
    ax.text((X_HALL + X_MAX) / 2, Y_SOUTH / 2 - 0.18, "4.80 × 2.40 m   11.52 m²", ha="center", fontsize=8)
    ax.text(X_BATH / 2, Y_SOUTH / 2 + 0.22, "BATH", ha="center", fontsize=11, fontweight="bold")
    ax.text(X_BATH / 2, Y_SOUTH / 2 - 0.18, "1.80 × 2.40 m", ha="center", fontsize=8)
    ax.text((X_BATH + X_HALL) / 2, Y_SOUTH / 2 + 0.55, "HALL", ha="center", fontsize=10, fontweight="bold")

    _dim_h(ax, 0, X_HALL, -1.05, "3200 mm")
    _dim_h(ax, X_HALL, X_MAX, -1.05, "4800 mm")
    _dim_h(ax, 0, X_MAX, -1.45, "8000 mm overall")
    _dim_v(ax, 0, Y_SOUTH, -0.55, "2400")
    _dim_v(ax, Y_SOUTH, Y_MAX, -0.55, "4100")
    _dim_v(ax, 0, Y_MAX, X_MAX + 0.55, "6500 mm")

    ax.plot([0.15, 1.15], [-1.85, -1.85], color="black", lw=2.2)
    ax.plot([0.15, 0.15], [-1.92, -1.78], color="black", lw=1.2)
    ax.plot([1.15, 1.15], [-1.92, -1.78], color="black", lw=1.2)
    ax.text(0.65, -1.95, "1 m", ha="center", va="top", fontsize=8)

    ax.annotate(
        "",
        xy=(X_MAX + 1.15, 5.55),
        xytext=(X_MAX + 1.15, 4.55),
        arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2, mutation_scale=12),
    )
    ax.text(X_MAX + 1.15, 5.70, "N", ha="center", va="bottom", fontsize=11, fontweight="bold")

    ax.text(
        0,
        7.55,
        "UNIT A  —  1-BEDROOM DWELLING",
        fontsize=14,
        fontweight="bold",
    )
    ax.text(
        0,
        7.18,
        "Permit Copilot fixture   ·   occupancy R-2   ·   storey 2 above grade   ·   scale 1:50   ·   millimetres",
        fontsize=8.5,
        color="#333333",
    )
    ax.text(
        0,
        -2.35,
        "Notes: D1 is the unit exit to the public corridor.  "
        "W1 is the bedroom emergency-escape opening.  "
        "W3 size is not on this drawing — do not invent a measurement.",
        fontsize=7.5,
        color="#333333",
    )

    ax.set_xlim(-1.85, 9.55)
    ax.set_ylim(-2.55, 7.85)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(PNG_PATH, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    JSON_PATH.write_text(json.dumps(FACTS, indent=2) + "\n", encoding="utf-8")
    draw(FACTS)
    draw_legend()
    print(f"Wrote {PNG_PATH}")
    print(f"Wrote {LEGEND_PATH}")
    print(f"Wrote {JSON_PATH}")


if __name__ == "__main__":
    main()
