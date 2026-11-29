import re
from pathlib import Path

_INVALID = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}

def sanitize_stem(value: str, max_length: int = 100, style: str = "snake_case") -> str:
    value = _INVALID.sub(" ", value).strip().strip(". ")
    if style == "snake_case": value = re.sub(r"[\s-]+", "_", value)
    elif style == "kebab-case": value = re.sub(r"[\s_]+", "-", value)
    else: value = re.sub(r"\s+", " ", value)
    value = re.sub(r"[_-]{2,}", "_" if style == "snake_case" else "-", value)
    value = value.strip(" ._-")[:max_length].rstrip(" ._-") or "Untitled"
    if value.upper() in _RESERVED: value = "_" + value
    return value

def unique_name(directory: str | Path, stem: str, suffix: str, max_length: int = 100) -> str:
    directory = Path(directory)
    candidate = sanitize_stem(stem, max_length) + suffix
    if not (directory / candidate).exists(): return candidate
    for i in range(2, 10000):
        tail = f"_{i}"
        candidate = sanitize_stem(stem, max(1, max_length-len(tail))) + tail + suffix
        if not (directory / candidate).exists(): return candidate
    raise RuntimeError("Could not find a collision-free filename.")

def proposal_from_text(text: str, original: str, max_length: int = 100) -> str:
    path = Path(original)
    stem = text.splitlines()[0] if text.strip() else path.stem
    return sanitize_stem(stem, max_length) + path.suffix
