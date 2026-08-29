"""Read a floor-plan PNG with Qwen2.5-VL and return structured facts JSON.

    python src/vision/read_plan.py
    python src/vision/read_plan.py path/to/plan.png
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import FACTS_PATH, PLAN_IMAGE_PATH

DEFAULT_MODEL = "Qwen/Qwen2.5-VL-3B-Instruct"

SYSTEM_PROMPT = (
    "You read architectural floor plans. Extract ONLY what is written or clearly shown "
    "on the drawing. Do not invent measurements. "
    "If a window is marked SIZE NOT NOTED or has no dimensions, set width_mm, height_mm, "
    "and clear_opening_m2 to null and noted_on_drawing to false. "
    "Return ONLY valid JSON matching the schema — no markdown, no explanation."
)

USER_PROMPT = """Read this floor plan and return JSON with this shape:
{
  "unit_id": "unit_a",
  "occupancy_group": "R-2",
  "storey_above_grade": 2,
  "rooms": [{"id": "bedroom", "type": "bedroom", "area_m2": 13.12}, ...],
  "doors": [
    {"id": "D1", "clear_width_mm": 700, "role": "unit_exit"},
    {"id": "D2", "clear_width_mm": 800, "role": "interior"},
    {"id": "D3", "clear_width_mm": 700, "role": "interior"},
    {"id": "O1", "clear_width_mm": 900, "role": "cased_opening"}
  ],
  "windows": [
    {"id": "W1", "room": "bedroom", "width_mm": 900, "height_mm": 700, "clear_opening_m2": 0.63, "noted_on_drawing": true},
    {"id": "W2", "room": "living", "width_mm": 1800, "height_mm": 1200, "clear_opening_m2": 2.16, "noted_on_drawing": true},
    {"id": "W3", "room": "bathroom", "width_mm": null, "height_mm": null, "clear_opening_m2": null, "noted_on_drawing": false}
  ],
  "missing_measurements": [{"id": "W3", "what": "...", "why": "..."}]
}

Use the labels on the drawing (D1, D2, D3, O1, W1, W2, W3). Include all five rooms."""

GENERIC_USER_PROMPT = """Read this floor plan image and return JSON with this shape:
{
  "source_file": "<filename>",
  "plan_type": "apartment|house|multi_unit|unknown",
  "rooms": [{"label": "...", "type": "bedroom|living|kitchen|bathroom|hall|other"}],
  "openings": [{"kind": "door|window|opening", "label": "...", "width_mm": null, "notes": "..."}],
  "dimensions_noted": [{"what": "...", "value": "..."}],
  "missing_or_unclear": ["..."]
}

Extract ONLY what is visible or labeled. Use null when not shown. Return ONLY valid JSON."""


ROOM_ID_ALIASES = {"bath": "bathroom", "hallway": "hall", "wc": "bathroom"}


def normalize_facts(facts: dict) -> dict:
    out = json.loads(json.dumps(facts))
    for room in out.get("rooms") or []:
        rid = room.get("id") or room.get("label")
        if rid in ROOM_ID_ALIASES:
            room["id"] = ROOM_ID_ALIASES[rid]
        elif "id" not in room and room.get("label"):
            room["id"] = str(room["label"]).lower().replace(" ", "_")
    return out


def _is_unit_a(image_path: Path) -> bool:
    return "unit_a" in image_path.stem.lower()


def load_dotenv() -> None:
    path = ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def _json_blob(text: str) -> str:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"No JSON object in model output:\n{text[:500]}")
    return text[start : end + 1]


def _repair_json(text: str) -> str:
    text = re.sub(r",\s*([}\]])", r"\1", text)
    text = re.sub(r"\.\.\.", "", text)
    text = re.sub(r"\bNone\b", "null", text)
    text = re.sub(r"\bTrue\b", "true", text)
    text = re.sub(r"\bFalse\b", "false", text)

    def _mul(m: re.Match[str]) -> str:
        return str(round(float(m.group(1)) * float(m.group(2)), 4))

    text = re.sub(r"(\d+(?:\.\d+)?)\s*\*\s*(\d+(?:\.\d+)?)", _mul, text)
    return text


def parse_json(text: str) -> dict:
    blob = _json_blob(text)
    try:
        return json.loads(blob)
    except json.JSONDecodeError:
        return json.loads(_repair_json(blob))


def _resolve_device():
    import torch

    if os.environ.get("CUDA_VISIBLE_DEVICES") == "-1":
        print(
            "WARNING: CUDA_VISIBLE_DEVICES=-1 hides the GPU. "
            "Unset it in this shell: Remove-Item Env:CUDA_VISIBLE_DEVICES"
        )
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type == "cpu":
        print(
            "WARNING: Running vision on CPU is very slow (~10+ min). "
            "Check CUDA_VISIBLE_DEVICES and GPU drivers."
        )
    return device


class PlanReader:
    def __init__(self, model_name: str | None = None):
        import torch
        from qwen_vl_utils import process_vision_info
        from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

        load_dotenv()
        self.model_name = model_name or os.environ.get("LOCAL_VISION_MODEL", DEFAULT_MODEL)
        self._process_vision_info = process_vision_info
        self.device = _resolve_device()
        dtype = torch.float16 if self.device.type == "cuda" else torch.float32
        where = (
            f"GPU ({torch.cuda.get_device_name(0)})"
            if self.device.type == "cuda"
            else "CPU"
        )
        print(f"Loading {self.model_name} on {where}...")
        # Smaller max_pixels keeps vision tokens (and VRAM) down on 8 GB GPUs.
        pixel = 28
        self.processor = AutoProcessor.from_pretrained(
            self.model_name,
            min_pixels=256 * pixel * pixel,
            max_pixels=768 * pixel * pixel,
        )
        load_kwargs: dict = {"torch_dtype": dtype, "low_cpu_mem_usage": True}
        if self.device.type == "cuda":
            load_kwargs["device_map"] = {"": 0}
        self.model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
            self.model_name,
            **load_kwargs,
        )
        if self.device.type == "cpu":
            self.model.to(self.device)
        self.model.eval()

    def read(
        self,
        image_path: Path,
        max_new_tokens: int = 1024,
        *,
        generic: bool | None = None,
    ) -> tuple[dict, str]:
        import torch

        image_path = Path(image_path)
        if generic is None:
            generic = not _is_unit_a(image_path)
        user_prompt = GENERIC_USER_PROMPT if generic else USER_PROMPT
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image", "image": str(image_path.resolve())},
                    {
                        "type": "text",
                        "text": SYSTEM_PROMPT + "\n\n" + user_prompt,
                    },
                ],
            },
        ]
        text = self.processor.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        image_inputs, video_inputs = self._process_vision_info(messages)
        inputs = self.processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        )
        inputs = inputs.to(self.model.device)
        if self.device.type == "cuda":
            torch.cuda.empty_cache()
        with torch.inference_mode():
            generated = self.model.generate(**inputs, max_new_tokens=max_new_tokens)
        trimmed = [
            out[len(inp) :]
            for inp, out in zip(inputs.input_ids, generated)
        ]
        raw = self.processor.batch_decode(
            trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
        )[0]
        try:
            return normalize_facts(parse_json(raw)), raw
        except (json.JSONDecodeError, ValueError) as exc:
            dump = ROOT / "data" / "eval" / "vision_raw.txt"
            dump.write_text(raw, encoding="utf-8")
            raise ValueError(f"{exc}\n(raw saved to {dump})") from exc


def main() -> None:
    image = Path(sys.argv[1]) if len(sys.argv) > 1 else PLAN_IMAGE_PATH
    reader = PlanReader()
    facts, _raw = reader.read(image)
    print(json.dumps(facts, indent=2))


if __name__ == "__main__":
    main()
