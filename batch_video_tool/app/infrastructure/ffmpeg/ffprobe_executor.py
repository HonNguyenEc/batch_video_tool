import json
from pathlib import Path

from app.application.ports.ffprobe_gateway import FFprobeGateway
from app.domain.entities.video_metadata import VideoMetadata
from app.domain.services.orientation_service import detect_orientation
from app.infrastructure.ffmpeg.subprocess_runner import CommandExecutionError, SubprocessRunner


class FFprobeExecutor(FFprobeGateway):
    """FFprobe adapter with retry + strict metadata parsing."""

    def __init__(
        self,
        ffprobe_path: str = "ffprobe",
        timeout_seconds: int = 60,
        retry_count: int = 2,
        retry_delay_seconds: float = 1.5,
    ) -> None:
        self._ffprobe_path = ffprobe_path
        self._runner = SubprocessRunner(
            timeout_seconds=timeout_seconds,
            retry_count=retry_count,
            retry_delay_seconds=retry_delay_seconds,
        )

    def probe(self, input_path: Path) -> VideoMetadata:
        """Probe basic metadata with broad ffprobe compatibility."""
        command = [
            self._ffprobe_path,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "format=duration:stream=width,height:stream_tags=rotate",
            "-of",
            "json",
            str(input_path),
        ]

        try:
            result = self._runner.run(command)
        except CommandExecutionError as exc:
            raise RuntimeError(f"ffprobe process error: {exc}") from exc

        if result.returncode != 0:
            raise RuntimeError(f"ffprobe failed ({result.returncode}): {result.stderr}")

        try:
            payload = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"ffprobe invalid JSON: {exc}") from exc
        streams = payload.get("streams", [])
        if not streams:
            raise RuntimeError("No video stream found")

        stream = streams[0]
        width = int(stream.get("width") or 0)
        height = int(stream.get("height") or 0)
        if width <= 0 or height <= 0:
            raise RuntimeError("Invalid width/height from ffprobe")

        duration_seconds = float(payload.get("format", {}).get("duration") or 0.0)
        rotation_degrees = self._extract_rotation(stream)
        if rotation_degrees == 0:
            rotation_degrees = self._probe_rotation_side_data(input_path)
        orientation = detect_orientation(width=width, height=height, rotation_degrees=rotation_degrees)

        return VideoMetadata(
            width=width,
            height=height,
            duration_seconds=duration_seconds,
            rotation_degrees=rotation_degrees,
            orientation=orientation,
        )

    @staticmethod
    def _extract_rotation(stream: dict) -> int:
        tags = stream.get("tags", {})
        if "rotate" in tags:
            return int(float(tags["rotate"])) % 360

        side_data_list = stream.get("side_data_list", [])
        for side_data in side_data_list:
            if "rotation" in side_data:
                return int(float(side_data["rotation"])) % 360

        return 0

    def _probe_rotation_side_data(self, input_path: Path) -> int:
        """Try optional side_data rotation query; return 0 if unsupported/unavailable."""
        command = [
            self._ffprobe_path,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream_side_data=rotation",
            "-of",
            "json",
            str(input_path),
        ]
        try:
            result = self._runner.run(command)
            if result.returncode != 0 or not result.stdout:
                return 0

            payload = json.loads(result.stdout)
            streams = payload.get("streams", [])
            if not streams:
                return 0

            side_data_list = streams[0].get("side_data_list", [])
            for side_data in side_data_list:
                if "rotation" in side_data:
                    return int(float(side_data["rotation"])) % 360
        except Exception:
            return 0

        return 0
