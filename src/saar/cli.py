import argparse
import json
from pathlib import Path
from .config import RuntimeConfig
from .hardware import HardwareMonitor
from .ollama import OllamaClient, OllamaError
from .router import ModelRouter
from .runtime import SAARRuntime
from .types import Profile

def main():
    parser = argparse.ArgumentParser(prog="saar")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    sub.add_parser("models")
    p = sub.add_parser("propose")
    p.add_argument("path")
    p.add_argument("--text-file", action="store_true")
    p.add_argument("--profile", choices=[x.value for x in Profile], default=None)
    args = parser.parse_args()

    if args.command == "status":
        print(json.dumps(HardwareMonitor().snapshot().__dict__, indent=2))
    elif args.command == "models":
        try:
            cfg = RuntimeConfig.load()
            print("\\n".join(sorted(OllamaClient(cfg.ollama_url).list_models())) or "No models found.")
        except (OllamaError, OSError, ValueError) as exc:
            print(f"Ollama/config unavailable: {exc}")
    elif args.command == "propose":
        path = Path(args.path)
        text = path.read_text(encoding="utf-8", errors="replace") if args.text_file else ""
        cfg = RuntimeConfig.load()
        profile = Profile(args.profile) if args.profile else cfg.profile
        runtime_settings = cfg.data.get("runtime", {})
        resource_settings = cfg.resources
        router = ModelRouter(cfg.models, profile,
            min_free_ram_mb=int(resource_settings.get("minimum_free_ram_mb", 4096)),
            min_free_vram_mb=int(resource_settings.get("minimum_free_vram_mb", 512)))
        client = OllamaClient(cfg.ollama_url, int(runtime_settings.get("request_timeout_seconds", 120)))
        runtime = SAARRuntime(router, ollama=client)
        print(json.dumps(runtime.propose(path, text), indent=2))

if __name__ == "__main__":
    main()
