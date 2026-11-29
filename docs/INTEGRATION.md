# SmartRenameAI Lite integration guide

## Existing host project inspected

The related repository is Abcel-Thomas/SmartRenameAI-Lite (main branch). Its current documented structure includes:

- main.py: dry-run command-line workflow and per-file orchestration.
- engines/text_engine.py: text, code, PDF, DOCX and PPTX extraction.
- engines/image_engine.py: image preparation and optional Tesseract OCR.
- engines/ollama_client.py: local Ollama chat API.
- intelligence/analyzer.py: content summary generation.
- intelligence/filename_generator.py: filename generation and shortening.
- intelligence/validator.py: deterministic cleanup and preview-batch collision handling.
- file_manager/scanner.py, hasher.py and inventory.py: read-only discovery, streaming SHA-256 and SQLite inventory.
- database/: persistence and approval-gated operation records.

The host project currently has no GUI or pipeline.py in the inspected main-branch source. Its main.py workflow remains dry-run and does not rename or move files.

## Correct integration seam

SAAR should not replace or duplicate the host project's extraction, filename validation, inventory, or file-safety code.

1. Keep engines.text_engine.extract_text and engines.image_engine.ocr_image/load_image_b64 as the extraction layer.
2. In main.py process_file, after file type and extracted text are known, create a SAAR FileContext and collect a HardwareMonitor snapshot.
3. Ask ModelRouter for the appropriate local model using the configured model registry and installed-model list.
4. Use the route decision to choose the existing args.model, args.code_model or args.vision_model before calling intelligence.analyzer.get_summary.
5. Keep intelligence.filename_generator.get_name/shorten_name and intelligence.validator.clean_name/unique_filename as the authoritative naming and validation pipeline initially. Compare their output against SAAR proposals before considering a migration.
6. Use ModelLifecycleManager around batches or task transitions, not by warming/unloading before every individual inference. Verify unload through Ollama /api/ps.
7. Keep the current dry-run and approval-gated operation boundary. SAAR must never directly rename or move files.
8. Reuse file_manager.hasher.calculate_sha256 and the existing SQLite database when integrating persistent file identity/history; do not create a second file inventory database in the host project.

## Compatibility notes

The host project's Ollama client calls the local /api/chat endpoint. SAAR's lifecycle manager uses Ollama's /api/tags, /api/ps and /api/generate endpoints for model inventory, residency and keep-alive control. These responsibilities can coexist, but they should share one configured localhost base URL and timeout policy.

The host's current filename validator applies its own 2-4 word policy, removes unsupported numbers and generic words, and ensures uniqueness within a preview batch. SAAR's standalone sanitizer has a separate Windows-safe policy. During integration, run both validators and retain the host validator until labelled tests show a safe migration.

## GUI integration

The inspected host main branch is CLI-only. If a desktop GUI is added later, run Ollama calls in a worker thread/task and communicate progress through the GUI framework's supported signals. Do not invent a Qt integration until the actual GUI framework exists in the host branch.

## Current limitation

This SAAR repository remains a standalone package. This PR does not modify the SmartRenameAI-Lite repository. The integration points above are based on source files inspected from its main branch and should be implemented in a separate, reviewable integration change.
