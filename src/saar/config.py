from __future__ import annotations
import tomllib
from pathlib import Path
from .types import Profile

DEFAULT_CONFIG = Path("config/default.toml")

class RuntimeConfig:
    def __init__(self, data: dict):
        self.data = data

    @classmethod
    def load(cls, path: str | Path = DEFAULT_CONFIG) -> "RuntimeConfig":
        config_path = Path(path)
        with config_path.open("rb") as stream:
            data = tomllib.load(stream)
        profile = data.get("runtime", {}).get("profile", "BALANCED")
        Profile(profile)
        return cls(data)

    @property
    def profile(self) -> Profile:
        return Profile(self.data.get("runtime", {}).get("profile", "BALANCED"))

    @property
    def models(self) -> dict[str, str]:
        return dict(self.data.get("models", {}))

    @property
    def resources(self) -> dict:
        return dict(self.data.get("resources", {}))

    @property
    def ollama_url(self) -> str:
        url = str(self.data.get("models", {}).get("ollama_url", "http://127.0.0.1:11434"))
        if self.data.get("runtime", {}).get("offline_only", True):
            from urllib.parse import urlparse
            host = urlparse(url).hostname
            if host not in {"127.0.0.1", "localhost", "::1"}:
                raise ValueError("offline_only requires a localhost Ollama endpoint")
        return url
