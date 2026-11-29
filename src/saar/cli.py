import argparse
import json
from pathlib import Path
from .hardware import HardwareMonitor
from .ollama import OllamaClient, OllamaError
from .router import ModelRouter
from .runtime import SAARRuntime
from .types import Profile

MODELS = {"general":"qwen2.5vl:3b","document":"qwen2.5vl:3b",
          "image":"qwen2.5vl:3b","code":"qwen2.5vl:3b","text":"qwen2.5vl:3b"}

def main():
    parser = argparse.ArgumentParser(prog="saar")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    sub.add_parser("models")
    p = sub.add_parser("propose")
    p.add_argument("path")
    p.add_argument("--text-file", action="store_true")
    p.add_argument("--profile", choices=[x.value for x in Profile], default="BALANCED")
    args = parser.parse_args()
    if args.command == "status":
        print(json.dumps(HardwareMonitor().snapshot().__dict__, indent=2))
    elif args.command == "models":
        try: print("\n".join(sorted(OllamaClient().list_models())) or "No models found.")
        except OllamaError as exc: print(f"Ollama unavailable: {exc}")
    elif args.command == "propose":
        path = Path(args.path)
        text = path.read_text(encoding="utf-8", errors="replace") if args.text_file else ""
        runtime = SAARRuntime(ModelRouter(MODELS, Profile(args.profile)))
        print(json.dumps(runtime.propose(path, text), indent=2))

if __name__ == "__main__":
    main()
