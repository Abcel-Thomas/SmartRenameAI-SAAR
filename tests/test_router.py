from pathlib import Path
from saar.router import ModelRouter
from saar.types import FileContext, ResourceSnapshot, TaskType

def test_image_route():
    router = ModelRouter({"image":"vision:small"})
    ctx = FileContext(Path("photo.jpg"), ".jpg", TaskType.IMAGE)
    assert router.route(ctx, ResourceSnapshot(ram_available_mb=8000)).model == "vision:small"

def test_low_memory_fallback():
    router = ModelRouter({"text":"text:small"}, min_free_ram_mb=4000)
    ctx = FileContext(Path("notes.txt"), ".txt", TaskType.TEXT)
    result = router.route(ctx, ResourceSnapshot(ram_available_mb=900))
    assert result.backend == "rules" and result.fallback
