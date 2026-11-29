# SmartRenameAI Lite integration

This repository was empty at implementation start, so no existing pipeline, extractor, GUI or CLI source could be inspected or safely modified. SAAR is therefore being developed as a standalone package first.

When the SmartRenameAI Lite source is available:
- Reuse the existing extractor; do not introduce a duplicate extraction engine.
- Construct ModelRouter and SAARRuntime once during application startup.
- Pass extracted text and metadata into SAAR.
- Adapt the returned proposal into the host application's existing proposal type.
- Keep approval, collision handling, atomic rename, operation journal and rollback in the existing safe pipeline.
- Run inference in a worker thread/task so the GUI event loop stays responsive.
- Match the actual GUI framework and pipeline interfaces after inspecting their source.
