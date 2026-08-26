"""Chat with the local instruct model (same weights as the reviewer).

    python src/rag/chat.py
    python src/rag/chat.py --model Qwen/Qwen2.5-3B-Instruct
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.rag.generate import load_dotenv


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Chat with local HF instruct model")
    parser.add_argument(
        "--model",
        default=os.environ.get("LOCAL_MODEL", "Qwen/Qwen2.5-3B-Instruct"),
    )
    parser.add_argument("--max-tokens", type=int, default=256)
    args = parser.parse_args()

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    print(f"Loading {args.model} (CUDA if available)...")
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dtype = torch.float16 if device.type == "cuda" else torch.float32
    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=dtype,
        low_cpu_mem_usage=True,
    )
    model.eval()
    model.to(device)
    where = (
        f"GPU ({torch.cuda.get_device_name(0)})"
        if device.type == "cuda"
        else "CPU"
    )
    print(f"Ready on {where}. Type a message (empty line or Ctrl+C to quit).\n")

    messages: list[dict[str, str]] = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Keep answers concise.",
        }
    ]
    while True:
        try:
            user = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user:
            break
        messages.append({"role": "user", "content": user})
        text = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer(text, return_tensors="pt").to(device)
        with torch.no_grad():
            out = model.generate(
                **inputs,
                max_new_tokens=args.max_tokens,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
                pad_token_id=tokenizer.eos_token_id,
            )
        new = out[0, inputs["input_ids"].shape[-1] :]
        reply = tokenizer.decode(new, skip_special_tokens=True).strip()
        messages.append({"role": "assistant", "content": reply})
        print(f"qwen> {reply}\n")


if __name__ == "__main__":
    main()
