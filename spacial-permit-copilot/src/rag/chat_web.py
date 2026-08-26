"""Browser chat for the local Qwen model (no terminal typing needed).

    python src/rag/chat_web.py

Then open http://127.0.0.1:7860
"""

from __future__ import annotations

import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.rag.generate import load_dotenv

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Local Qwen chat</title>
  <style>
    :root { color-scheme: light; --bg:#f3f1eb; --ink:#1c1a16; --accent:#0f5c4c; --card:#fffdf8; }
    * { box-sizing: border-box; }
    body { margin:0; font-family: "Segoe UI", system-ui, sans-serif; background:
      radial-gradient(1200px 600px at 10% -10%, #d9efe8 0%, transparent 55%),
      radial-gradient(900px 500px at 100% 0%, #f0e2c8 0%, transparent 50%),
      var(--bg); color: var(--ink); min-height:100vh; }
    main { max-width: 720px; margin: 0 auto; padding: 28px 18px 40px; }
    h1 { font-size: 1.4rem; margin: 0 0 6px; letter-spacing: -0.02em; }
    p.sub { margin: 0 0 18px; opacity: 0.75; font-size: 0.95rem; }
    #log { background: var(--card); border: 1px solid #ddd4c4; border-radius: 14px;
      min-height: 420px; max-height: 60vh; overflow: auto; padding: 16px; }
    .msg { margin: 0 0 14px; line-height: 1.45; white-space: pre-wrap; }
    .msg.you { color: #3a342a; }
    .msg.bot { color: var(--accent); }
    .role { font-size: 0.75rem; font-weight: 700; text-transform: uppercase;
      letter-spacing: 0.06em; opacity: 0.65; display:block; margin-bottom: 2px; }
    form { display:flex; gap:10px; margin-top:14px; }
    textarea { flex:1; resize: vertical; min-height: 64px; padding: 12px 14px;
      border-radius: 12px; border: 1px solid #d2c8b6; font: inherit; background: #fff; }
    button { background: var(--accent); color: #f7fffc; border: 0; border-radius: 12px;
      padding: 0 18px; font: inherit; font-weight: 650; cursor: pointer; }
    button:disabled { opacity: 0.55; cursor: wait; }
    #status { margin-top: 10px; font-size: 0.85rem; opacity: 0.7; min-height: 1.2em; }
  </style>
</head>
<body>
  <main>
    <h1>Local Qwen chat</h1>
    <p class="sub">Running on your machine · no API key · uses GPU if CUDA torch is installed</p>
    <div id="log"></div>
    <form id="f">
      <textarea id="t" placeholder="Say something…" autofocus></textarea>
      <button id="b" type="submit">Send</button>
    </form>
    <div id="status"></div>
  </main>
  <script>
    const log = document.getElementById('log');
    const form = document.getElementById('f');
    const ta = document.getElementById('t');
    const btn = document.getElementById('b');
    const status = document.getElementById('status');
    function add(role, text) {
      const d = document.createElement('div');
      d.className = 'msg ' + (role === 'you' ? 'you' : 'bot');
      d.innerHTML = '<span class="role">' + role + '</span>' +
        text.replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
      log.appendChild(d);
      log.scrollTop = log.scrollHeight;
    }
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const msg = ta.value.trim();
      if (!msg) return;
      ta.value = '';
      add('you', msg);
      btn.disabled = true;
      status.textContent = 'Thinking on CPU…';
      try {
        const r = await fetch('/chat', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({message: msg}),
        });
        const data = await r.json();
        if (!r.ok) throw new Error(data.error || r.statusText);
        add('qwen', data.reply);
        status.textContent = '';
      } catch (err) {
        status.textContent = String(err);
      } finally {
        btn.disabled = false;
        ta.focus();
      }
    });
  </script>
</body>
</html>
"""

_lock = threading.Lock()
_messages: list[dict[str, str]] = [
    {"role": "system", "content": "You are a helpful assistant. Keep answers concise."}
]
_tokenizer = None
_model = None
_device = None


def load_model(model_name: str) -> None:
    global _tokenizer, _model, _device
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dtype = torch.float16 if _device.type == "cuda" else torch.float32
    where = (
        f"GPU ({torch.cuda.get_device_name(0)})"
        if _device.type == "cuda"
        else "CPU"
    )
    print(f"Loading {model_name} on {where}…")
    _tokenizer = AutoTokenizer.from_pretrained(model_name)
    _model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=dtype,
        low_cpu_mem_usage=True,
    )
    _model.eval()
    _model.to(_device)
    print("Model ready.")


def generate_reply(user_text: str, max_new_tokens: int = 256) -> str:
    import torch

    with _lock:
        _messages.append({"role": "user", "content": user_text})
        text = _tokenizer.apply_chat_template(
            _messages, tokenize=False, add_generation_prompt=True
        )
        inputs = _tokenizer(text, return_tensors="pt").to(_device)
        with torch.no_grad():
            out = _model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
                pad_token_id=_tokenizer.eos_token_id,
            )
        new = out[0, inputs["input_ids"].shape[-1] :]
        reply = _tokenizer.decode(new, skip_special_tokens=True).strip()
        _messages.append({"role": "assistant", "content": reply})
        return reply


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        print(f"[{self.address_string()}] {fmt % args}")

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404)

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        if path != "/chat":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
            msg = str(payload.get("message", "")).strip()
            if not msg:
                raise ValueError("empty message")
            reply = generate_reply(msg)
            data = json.dumps({"reply": reply}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            data = json.dumps({"error": str(e)}).encode("utf-8")
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)


def main() -> None:
    load_dotenv()
    model_name = os.environ.get("LOCAL_MODEL", "Qwen/Qwen2.5-3B-Instruct")
    host = os.environ.get("CHAT_HOST", "127.0.0.1")
    port = int(os.environ.get("CHAT_PORT", "7860"))
    load_model(model_name)
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Open http://{host}:{port} in your browser")
    server.serve_forever()


if __name__ == "__main__":
    main()
