from pathlib import Path

from app.application.ports.video_scanner_gateway import VideoScannerGateway
from app.shared.file_utils import scan_video_files


class LocalVideoScanner(VideoScannerGateway):
    def scan(self, input_dir: Path, recursive: bool = False) -> list[Path]:
        return scan_video_files(input_dir=input_dir, recursive=recursive)
