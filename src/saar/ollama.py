import json
import urllib.error
import urllib.request
from typing import Any

class OllamaError(RuntimeError):
    pass

class OllamaClient:
    def __init__(self, base_url: str = "http://127.0.0.1:11434", timeout: int = 120):
        self.base_url, self.timeout = base_url.rstrip("/"), timeout

    def _request(self, endpoint: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        data = None if payload is None else json.dumps(payload).encode()
        req = urllib.request.Request(self.base_url + endpoint, data=data,
            headers={"Content-Type": "application/json"}, method="GET" if data is None else "POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as res:
                return json.loads(res.read().decode())
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise OllamaError(f"Ollama request failed at {endpoint}: {exc}") from exc

    def list_models(self) -> set[str]:
        return {m.get("name", "") for m in self._request("/api/tags").get("models", []) if m.get("name")}

    def running_models(self) -> set[str]:
        return {m.get("name", "") for m in self._request("/api/ps").get("models", []) if m.get("name")}

    def generate(self, model: str, prompt: str, keep_alive: str | int = "5m") -> str:
        result = self._request("/api/generate", {"model": model, "prompt": prompt,
                                                  "stream": False, "keep_alive": keep_alive})
        return str(result.get("response", ""))

    def unload(self, model: str) -> bool:
        self._request("/api/generate", {"model": model, "prompt": "", "keep_alive": 0})
        return model not in self.running_models()
