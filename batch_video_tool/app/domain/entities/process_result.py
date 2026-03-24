from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProcessResult:
    input_path: Path
    output_path: Path
    success: bool
    message: str
    ffmpeg_args: list[str]
    skipped: bool = False
