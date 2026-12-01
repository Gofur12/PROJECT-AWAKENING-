"""Image ingestion and optional local Ollama vision-model analysis."""
from __future__ import annotations
import base64, json, os, struct, urllib.request
from pathlib import Path

def image_info(path: str) -> dict:
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(path)
    data = p.read_bytes()
    width = height = None
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        width, height = struct.unpack(">II", data[16:24])
    elif data[:3] == b"\xff\xd8\xff":
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1; continue
            marker = data[i+1]; size = int.from_bytes(data[i+2:i+4], "big")
            if marker in (0xC0,0xC1,0xC2,0xC3,0xC5,0xC6,0xC7,0xC9,0xCA,0xCB,0xCD,0xCE,0xCF):
                height, width = struct.unpack(">HH", data[i+5:i+9]); break
            i += 2 + max(size, 2)
    return {"path": str(p.resolve()), "name": p.name, "bytes": len(data), "width": width, "height": height}

def analyze_with_local_vision(path: str, model: str | None = None) -> str:
    endpoint = os.environ.get("AWAKENING_LLM_URL", "http://127.0.0.1:11434").rstrip("/")
    if not endpoint.startswith(("http://127.0.0.1", "http://localhost", "http://[::1]")):
        raise ValueError("Only loopback local model endpoints are allowed.")
    payload = {"model": model or os.environ.get("AWAKENING_VISION_MODEL", "llava:7b"),
               "prompt": "Describe the visible contents of this image. State uncertainty; do not infer identity or sensitive traits.",
               "images": [base64.b64encode(Path(path).read_bytes()).decode()], "stream": False}
    req = urllib.request.Request(endpoint + "/api/generate", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as response:
        return str(json.loads(response.read().decode()).get("response", "")).strip()
