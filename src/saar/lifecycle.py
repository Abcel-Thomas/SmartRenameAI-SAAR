from __future__ import annotations
import time
from .ollama import OllamaClient, OllamaError
from .store import RuntimeStore

class ModelLifecycleManager:
    """Thin verified lifecycle controller for models already installed in Ollama."""
    def __init__(self, client: OllamaClient, store: RuntimeStore,
                 keep_alive: str | int = "5m"):
        self.client, self.store, self.keep_alive = client, store, keep_alive

    def installed(self) -> set[str]:
        return self.client.list_models()

    def running(self) -> set[str]:
        return self.client.running_models()

    def ensure_available(self, model: str) -> bool:
        return model in self.installed()

    def warm(self, model: str) -> float:
        if not self.ensure_available(model):
            raise OllamaError(f"Model is not installed: {model}")
        started = time.perf_counter()
        # A minimal generation request makes Ollama load the model; no model pull occurs.
        self.client.generate(model, "Reply with OK.", keep_alive=self.keep_alive)
        elapsed = (time.perf_counter()-started)*1000
        self.store.record_model_event(model, "loaded_or_reused", elapsed)
        return elapsed

    def unload(self, model: str) -> bool:
        started = time.perf_counter()
        verified = self.client.unload(model)
        elapsed = (time.perf_counter()-started)*1000
        self.store.record_model_event(model, "unloaded" if verified else "unload_unverified", elapsed)
        return verified

    def unload_inactive(self, keep: set[str] | None = None) -> dict[str, bool]:
        keep = keep or set()
        results = {}
        for model in self.running():
            if model not in keep:
                try: results[model] = self.unload(model)
                except OllamaError: results[model] = False
        return results
