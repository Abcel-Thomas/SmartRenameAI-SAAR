import shutil
from pathlib import Path
from .types import ResourceSnapshot

class HardwareMonitor:
    """Best-effort resource monitor; GPU telemetry is optional."""
    def snapshot(self, path: str | Path = ".") -> ResourceSnapshot:
        cpu = ram_total = ram_available = None
        try:
            import psutil
            cpu = float(psutil.cpu_percent(interval=0.0))
            vm = psutil.virtual_memory()
            ram_total, ram_available = int(vm.total / 2**20), int(vm.available / 2**20)
        except Exception:
            pass
        gpu_name = None
        gpu_util = vram_total = vram_free = None
        gpu_available = False
        try:
            import pynvml
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            mem, util = pynvml.nvmlDeviceGetMemoryInfo(handle), pynvml.nvmlDeviceGetUtilizationRates(handle)
            raw = pynvml.nvmlDeviceGetName(handle)
            gpu_name = raw.decode(errors="replace") if isinstance(raw, bytes) else str(raw)
            gpu_util, vram_total, vram_free = float(util.gpu), int(mem.total/2**20), int(mem.free/2**20)
            gpu_available = True
        except Exception:
            pass
        disk = shutil.disk_usage(Path(path).resolve())
        return ResourceSnapshot(cpu, ram_total, ram_available, gpu_name, gpu_util,
                                vram_total, vram_free, gpu_available, disk.free/2**30)
