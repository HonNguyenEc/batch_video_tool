from abc import ABC, abstractmethod
from pathlib import Path

from app.domain.entities.video_metadata import VideoMetadata


class FFprobeGateway(ABC):
    @abstractmethod
    def probe(self, input_path: Path) -> VideoMetadata:
        raise NotImplementedError
