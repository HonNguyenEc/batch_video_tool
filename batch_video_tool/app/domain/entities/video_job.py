from dataclasses import dataclass
from pathlib import Path

from app.domain.entities.processing_mode import ProcessingMode
from app.domain.entities.rotation_policy import RotationPolicy
from app.domain.entities.video_metadata import VideoMetadata
from app.domain.services.output_naming import build_output_filename


@dataclass(frozen=True)
class VideoJob:
    """Immutable processing descriptor for one input video."""

    input_path: Path
    output_dir: Path
    preset_name: str
    mode: ProcessingMode
    target_width: int
    target_height: int
    metadata: VideoMetadata
    overwrite: bool
    rotation_policy: RotationPolicy

    @property
    def output_path(self) -> Path:
        filename = build_output_filename(self.input_path.stem, self.mode.value)
        return self.output_dir / filename
