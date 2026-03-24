from abc import ABC, abstractmethod
from pathlib import Path


class VideoScannerGateway(ABC):
    @abstractmethod
    def scan(self, input_dir: Path, recursive: bool = False) -> list[Path]:
        raise NotImplementedError
