from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Runtime configuration loaded from environment variables."""

    ffmpeg_path: str
    ffprobe_path: str
    log_file_path: str
    log_level: str
    subprocess_timeout_seconds: int
    subprocess_retry_count: int
    subprocess_retry_delay_seconds: float

    @staticmethod
    def load_default() -> "Settings":
        """Load app settings from environment with safe defaults + validation."""
        ffmpeg_path = _get_env_str("FFMPEG_PATH", "ffmpeg")
        ffprobe_path = _get_env_str("FFPROBE_PATH", "ffprobe")
        log_file_path = _get_env_str("BATCH_VIDEO_LOG_FILE", "logs/batch_video_tool.log")
        log_level = _get_env_str("BATCH_VIDEO_LOG_LEVEL", "INFO").upper()
        return Settings(
            ffmpeg_path=ffmpeg_path,
            ffprobe_path=ffprobe_path,
            log_file_path=log_file_path,
            log_level=log_level,
            subprocess_timeout_seconds=_get_env_int("BATCH_VIDEO_SUBPROCESS_TIMEOUT", 300),
            subprocess_retry_count=_get_env_int("BATCH_VIDEO_SUBPROCESS_RETRIES", 2),
            subprocess_retry_delay_seconds=_get_env_float("BATCH_VIDEO_SUBPROCESS_RETRY_DELAY", 1.5),
        )


def _get_env_str(key: str, default: str) -> str:
    value = os.getenv(key)
    if value is None:
        return default
    value = value.strip()
    return value if value else default


def _get_env_int(key: str, default: int) -> int:
    raw = os.getenv(key)
    if raw is None:
        return default
    try:
        value = int(raw.strip())
        return value if value >= 0 else default
    except (TypeError, ValueError):
        return default


def _get_env_float(key: str, default: float) -> float:
    raw = os.getenv(key)
    if raw is None:
        return default
    try:
        value = float(raw.strip())
        return value if value >= 0 else default
    except (TypeError, ValueError):
        return default
