import re


_INVALID_FILENAME_CHARS = re.compile(r"[<>:\"/\\|?*\x00-\x1F]")


def sanitize_filename_stem(stem: str, max_length: int = 80) -> str:
    """Return a filesystem-safe filename stem for Windows/macOS/Linux."""
    cleaned = _INVALID_FILENAME_CHARS.sub("_", stem).strip(" ._")
    if not cleaned:
        cleaned = "video"
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length].rstrip(" ._")
    return cleaned or "video"


def build_output_filename(input_stem: str, mode_name: str, extension: str = ".mp4") -> str:
    """Create deterministic + safe output filename."""
    safe_stem = sanitize_filename_stem(input_stem)
    safe_mode = sanitize_filename_stem(mode_name, max_length=24)
    return f"{safe_stem}_{safe_mode}{extension}"
