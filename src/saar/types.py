from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

class Profile(str, Enum):
    SAFE = "SAFE"
    BALANCED = "BALANCED"
    PERFORMANCE = "PERFORMANCE"

class TaskType(str, Enum):
    DOCUMENT = "document"
    IMAGE = "image"
    CODE = "code"
    TEXT = "text"
    UNKNOWN = "unknown"

@dataclass(frozen=True)
class ResourceSnapshot:
    cpu_percent: float | None = None
    ram_total_mb: int | None = None
    ram_available_mb: int | None = None
    gpu_name: str | None = None
    gpu_util_percent: float | None = None
    vram_total_mb: int | None = None
    vram_free_mb: int | None = None
    gpu_available: bool = False
    disk_free_gb: float | None = None

@dataclass(frozen=True)
class FileContext:
    path: Path
    extension: str
    task: TaskType
    text: str = ""
    mime_type: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class RouteDecision:
    task: TaskType
    model: str | None
    backend: str
    reason: str
    fallback: bool = False
