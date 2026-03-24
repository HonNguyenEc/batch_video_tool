from pathlib import Path


SUPPORTED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".wmv", ".flv"}


def filter_video_files(paths: list[str]) -> list[Path]:
    return sorted(
        Path(raw_path)
        for raw_path in paths
        if Path(raw_path).suffix.lower() in SUPPORTED_VIDEO_EXTENSIONS
    )


def scan_video_files(input_dir: Path, recursive: bool = False) -> list[Path]:
    if not input_dir.exists() or not input_dir.is_dir():
        return []

    pattern = "**/*" if recursive else "*"
    candidates = (path for path in input_dir.glob(pattern) if path.is_file())
    return sorted(path for path in candidates if path.suffix.lower() in SUPPORTED_VIDEO_EXTENSIONS)
