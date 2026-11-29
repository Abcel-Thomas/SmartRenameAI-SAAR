# SmartRenameAI — Smart Adaptive AI Runtime (SAAR)

SAAR is an offline-first, hardware-aware runtime layer for SmartRenameAI. It selects an appropriate local model, observes available resources, manages Ollama model residency, records local runtime history, and produces safe filename proposals.

> **Repository status:** This repository was empty at setup. The first implementation is being built as a standalone, testable SAAR package with integration interfaces. It does not yet modify SmartRenameAI Lite's existing pipeline or GUI because those source files are not present here.

## Design principles

- Local-first: Ollama runs locally; runtime metadata is stored in SQLite.
- Safe by default: SAAR proposes names; it never renames, moves, overwrites, or deletes files.
- Resource-aware: SAFE, BALANCED, and PERFORMANCE profiles use live RAM/VRAM information where available.
- Graceful degradation: CPU-only operation and missing optional GPU monitoring are supported.
- Honest capability boundaries: Ollama keep-alive/model switching is not tensor-level expert streaming. Advanced selective streaming remains a future backend investigation.

## Initial setup

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Ollama is optional for unit tests and deterministic fallback. Install it separately and pull `qwen2.5vl:3b` only when you choose to use model inference.

## Quick start

```powershell
saar status
saar models
saar propose .\sample.txt --text-file
```

See `docs/ARCHITECTURE.md` and `docs/INTEGRATION.md` before connecting SAAR to an existing SmartRenameAI pipeline.

## Current implementation status

The initial foundation focuses on resource snapshots, task routing, Ollama API access, model lifecycle controls, SQLite telemetry/cache metadata, filename validation, and a proposal-only runtime. Hardware-dependent behavior must be verified on the target Windows laptop; no performance or accuracy benchmark is claimed until measured.
