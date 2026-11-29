from pathlib import Path
from .types import FileContext, Profile, ResourceSnapshot, RouteDecision, TaskType

IMAGE = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
DOC = {".pdf", ".docx", ".doc", ".odt", ".rtf", ".pptx", ".xlsx"}
CODE = {".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".html", ".css", ".sql", ".sh", ".ps1"}
TEXT = {".txt", ".md", ".rst", ".log", ".csv", ".json", ".xml", ".yaml", ".yml"}

class ModelRouter:
    def __init__(self, models: dict[str, str], profile: Profile = Profile.BALANCED,
                 min_free_ram_mb: int = 4096, min_free_vram_mb: int = 512):
        self.models, self.profile = models, profile
        self.min_free_ram_mb, self.min_free_vram_mb = min_free_ram_mb, min_free_vram_mb

    def classify(self, path: str) -> TaskType:
        ext = Path(path).suffix.lower()
        if ext in IMAGE: return TaskType.IMAGE
        if ext in DOC: return TaskType.DOCUMENT
        if ext in CODE: return TaskType.CODE
        if ext in TEXT: return TaskType.TEXT
        return TaskType.UNKNOWN

    def route(self, file: FileContext, resources: ResourceSnapshot,
              installed_models: set[str] | None = None) -> RouteDecision:
        task = file.task if file.task != TaskType.UNKNOWN else self.classify(str(file.path))
        if resources.ram_available_mb is not None and resources.ram_available_mb < self.min_free_ram_mb:
            return RouteDecision(task, None, "rules", "Free RAM below configured threshold.", True)
        model = self.models.get(task.value) or self.models.get("general")
        if not model:
            return RouteDecision(task, None, "rules", "No model configured.", True)
        if installed_models is not None and model not in installed_models:
            return RouteDecision(task, None, "rules", f"Model {model} is not installed.", True)
        if self.profile == Profile.SAFE and resources.ram_available_mb is not None and resources.ram_available_mb < self.min_free_ram_mb * 1.25:
            return RouteDecision(task, None, "rules", "SAFE profile: limited RAM headroom.", True)
        reason = "Selected by file category and resource snapshot."
        if resources.gpu_available and resources.vram_free_mb is not None and resources.vram_free_mb < self.min_free_vram_mb:
            reason += " GPU VRAM headroom is low; Ollama placement remains backend-managed."
        return RouteDecision(task, model, "ollama", reason)
