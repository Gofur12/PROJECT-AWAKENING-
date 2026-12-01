"""Optional local LLM bridge. Defaults to Ollama on loopback; no cloud calls."""
from __future__ import annotations
import json
import os
import urllib.request
from typing import Any

class LocalAssistant:
    def __init__(self, endpoint: str | None = None, model: str | None = None, timeout: int = 90) -> None:
        self.endpoint = (endpoint or os.environ.get("AWAKENING_LLM_URL", "http://127.0.0.1:11434")).rstrip("/")
        self.model = model or os.environ.get("AWAKENING_LLM_MODEL", "llama3.2:1b")
        self.timeout = timeout
        self.history: list[dict[str, str]] = []

    def chat(self, message: str, system: str = "You are the local assistant inside PROJECT AWAKENING. Be honest about limitations; do not claim consciousness.") -> str:
        if not message.strip():
            raise ValueError("Message cannot be empty.")
        if not (self.endpoint.startswith("http://127.0.0.1") or self.endpoint.startswith("http://localhost") or self.endpoint.startswith("http://[::1]")):
            raise ValueError("For safety, the local assistant only connects to loopback addresses.")
        messages = [{"role": "system", "content": system}, *self.history[-12:], {"role": "user", "content": message}]
        body = json.dumps({"model": self.model, "messages": messages, "stream": False}).encode()
        req = urllib.request.Request(self.endpoint + "/api/chat", data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                data: dict[str, Any] = json.loads(response.read().decode("utf-8"))
        except Exception as exc:
            raise RuntimeError("Tidak dapat menghubungi Ollama lokal. Pastikan Ollama berjalan dan model sudah diunduh. Detail: " + str(exc)) from exc
        answer = str(data.get("message", {}).get("content", "")).strip()
        if not answer:
            raise RuntimeError("Model lokal tidak mengembalikan jawaban.")
        self.history.extend([{"role": "user", "content": message}, {"role": "assistant", "content": answer}])
        return answer

    def clear(self) -> None:
        self.history.clear()
