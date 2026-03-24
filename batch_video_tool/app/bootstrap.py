from app.application.use_cases.process_batch_videos import ProcessBatchVideosUseCase
from app.infrastructure.config.settings import Settings
from app.infrastructure.ffmpeg.ffmpeg_executor import FFmpegExecutor
from app.infrastructure.ffmpeg.ffprobe_executor import FFprobeExecutor
from app.infrastructure.filesystem.video_scanner import LocalVideoScanner
from app.infrastructure.logging.file_logger import FileLogger
from app.presentation.controllers.main_controller import MainController
from app.presentation.main_window import MainWindow


def create_app() -> MainWindow:
    """Compose infrastructure + use case + presentation objects."""
    settings = Settings.load_default()
    ffmpeg_executor = FFmpegExecutor(
        ffmpeg_path=settings.ffmpeg_path,
        timeout_seconds=settings.subprocess_timeout_seconds,
        retry_count=settings.subprocess_retry_count,
        retry_delay_seconds=settings.subprocess_retry_delay_seconds,
    )
    ffprobe_executor = FFprobeExecutor(
        ffprobe_path=settings.ffprobe_path,
        timeout_seconds=settings.subprocess_timeout_seconds,
        retry_count=settings.subprocess_retry_count,
        retry_delay_seconds=settings.subprocess_retry_delay_seconds,
    )
    video_scanner = LocalVideoScanner()
    logger = FileLogger(log_file_path=settings.log_file_path, log_level=settings.log_level)
    process_batch_videos_use_case = ProcessBatchVideosUseCase(
        ffmpeg_gateway=ffmpeg_executor,
        ffprobe_gateway=ffprobe_executor,
        video_scanner_gateway=video_scanner,
        logger=logger,
    )

    view = MainWindow()
    controller = MainController(view=view, process_batch_videos_use_case=process_batch_videos_use_case)
    controller.bind()
    return view
