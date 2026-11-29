import hashlib
import re
import time
from pathlib import Path
from .hardware import HardwareMonitor
from .naming import proposal_from_text, unique_name
from .ollama import OllamaClient, OllamaError
from .router import ModelRouter
from .store import RuntimeStore
from .types import FileContext, ResourceSnapshot, TaskType

class SAARRuntime:
    """Proposal-only runtime; the host application owns all file mutations."""
    def __init__(self, router: ModelRouter, ollama: OllamaClient | None = None,
                 store: RuntimeStore | None = None, monitor: HardwareMonitor | None = None):
        self.router = router
        self.ollama = ollama or OllamaClient()
        self.store = store or RuntimeStore()
        self.monitor = monitor or HardwareMonitor()

    def propose(self, path: str | Path, extracted_text: str = "",
                resources: ResourceSnapshot | None = None) -> dict:
        file_path = Path(path)
        if not file_path.exists() or not file_path.is_file():
            raise FileNotFoundError(file_path)
        task = self.router.classify(str(file_path))
        context = FileContext(file_path, file_path.suffix.lower(), task, extracted_text)
        snapshot = resources or self.monitor.snapshot(file_path.parent)
        installed = None
        try: installed = self.ollama.list_models()
        except OllamaError: pass
        decision = self.router.route(context, snapshot, installed)
        model, response = decision.model, ""
        started = time.perf_counter()
        if model:
            prompt = ("Suggest one concise, factual filename stem. Use only supplied evidence. "
                      "Return only the stem, no extension.\n\n" + extracted_text[:12000])
            try:
                response = self.ollama.generate(model, prompt)
            except OllamaError:
                decision = type(decision)(decision.task, None, "rules",
                    "Ollama unavailable; deterministic fallback used.", True)
        if not response.strip(): response = self._fallback_stem(file_path, extracted_text)
        proposed = proposal_from_text(response, file_path.name)
        proposed = unique_name(file_path.parent, Path(proposed).stem, file_path.suffix)
        hasher = hashlib.sha256()
        with file_path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                hasher.update(chunk)
        digest = hasher.hexdigest()
        elapsed = (time.perf_counter()-started)*1000
        self.store.record_proposal(str(file_path), digest, proposed,
                                   model if not decision.fallback else None, elapsed)
        return {"original_path":str(file_path), "proposed_name":proposed,
                "model":model if not decision.fallback else None, "backend":decision.backend,
                "reason":decision.reason, "fallback":decision.fallback,
                "duration_ms":round(elapsed,2), "requires_user_approval":True}

    @staticmethod
    def _fallback_stem(path: Path, text: str) -> str:
        words = [w for w in re.findall(r"[A-Za-z0-9]+", text[:3000]) if len(w)>3]
        stop = {"this","that","with","from","have","which","about","there","their","will","into","then","than","also"}
        counts = {}
        for word in words:
            key = word.lower()
            if key not in stop: counts[key] = counts.get(key,0)+1
        ranked = sorted(counts, key=lambda w:(-counts[w],w))[:5]
        return "_".join(w.title() for w in ranked) or path.stem
