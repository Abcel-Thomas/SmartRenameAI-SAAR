# SAAR architecture

The host SmartRenameAI pipeline remains responsible for scanning, extraction, user approval, file operations, operation history and rollback. SAAR is a separate decision and inference layer. It accepts a path and already-extracted text, then returns a structured proposal.

Runtime sequence:
1. Host extractor supplies text.
2. Hardware monitor captures best-effort CPU, RAM, optional NVIDIA VRAM and disk state.
3. Router classifies the file and checks resource headroom and installed model availability.
4. Ollama client uses the local HTTP API; it never pulls models.
5. Filename sanitizer validates the suggestion and checks collisions.
6. SQLite stores proposal metadata and timing.

The SQLite database is the persistent runtime history layer. Ollama owns model weights and its resident-model cache. This version does not duplicate model files or claim that a three-tier model cache is already implemented.

Ollama keep-alive controls provide model residency management, not tensor-level selective expert streaming. Colibri-inspired selective streaming remains a separate experimental backend investigation.

SAAR never renames, moves, overwrites or deletes files. The returned proposal always requires explicit user approval.
