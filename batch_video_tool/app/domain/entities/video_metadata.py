from dataclasses import dataclass

from app.domain.entities.orientation import Orientation


@dataclass(frozen=True)
class VideoMetadata:
    width: int
    height: int
    duration_seconds: float
    rotation_degrees: int
    orientation: Orientation

    @property
    def display_width(self) -> int:
        if self.rotation_degrees in (90, 270):
            return self.height
        return self.width

    @property
    def display_height(self) -> int:
        if self.rotation_degrees in (90, 270):
            return self.width
        return self.height
