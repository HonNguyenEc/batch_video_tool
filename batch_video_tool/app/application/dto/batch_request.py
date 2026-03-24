from dataclasses import dataclass
from pathlib import Path

from app.domain.entities.processing_mode import ProcessingMode
from app.domain.entities.rotation_policy import RotationPolicy


@dataclass(frozen=True)
class BatchRequest:
    input_dir: Path
    output_dir: Path
    mode: ProcessingMode
    target_width: int
    target_height: int
    recursive: bool = False
    preset_name: str = "medium"
    overwrite: bool = True
    skip_portrait: bool = False
    rotation_policy: RotationPolicy = RotationPolicy.AUTO
