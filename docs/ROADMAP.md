# Implementation status and roadmap

## Implemented in the foundation branch
- File-category routing with RAM guard and configured model registry.
- Best-effort CPU/RAM/disk monitoring and optional NVIDIA telemetry.
- Local Ollama HTTP client for installed/running model inspection, generation and verified unload.
- Model lifecycle wrapper that does not download models.
- SQLite proposal/event history and bounded LRU metadata index.
- Windows-safe filename sanitization and collision-aware proposals.
- Proposal-only runtime; no file mutations.
- CLI foundation and unit tests for routing, naming and cache index.

## Not yet implemented or verified
- Existing SmartRenameAI Lite pipeline/GUI integration (source absent from this repository).
- Real async task queue, cancellation and GUI worker integration.
- Full adaptive learning and user-acceptance feedback loop.
- Config-file loader and profile recommendation logic.
- Actual content extraction/OCR/transcription (must reuse the host project extractors).
- Three-tier physical model cache; model weights remain owned by Ollama.
- Advanced Colibri-like tensor/expert streaming.
- Benchmark results, semantic accuracy scores and target-laptop hardware validation.
- Production-grade database migrations beyond the initial schema version marker.

No accuracy, speed, RAM or VRAM performance claims should be made until benchmarked on labelled data and the target machine.
