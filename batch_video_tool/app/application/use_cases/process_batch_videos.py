from collections.abc import Callable

from app.application.dto.batch_request import BatchRequest
from app.application.dto.batch_summary import BatchSummary
from app.application.ports.ffmpeg_gateway import FFmpegGateway
from app.application.ports.ffprobe_gateway import FFprobeGateway
from app.application.ports.logger_gateway import LoggerGateway
from app.application.ports.video_scanner_gateway import VideoScannerGateway
from app.domain.entities.process_result import ProcessResult
from app.domain.entities.orientation import Orientation
from app.domain.services.ffmpeg_command_factory import FFmpegCommandFactory
from app.domain.services.output_naming import build_output_filename
from app.domain.entities.video_job import VideoJob


class ProcessBatchVideosUseCase:
    """Orchestrate full batch workflow while isolating per-file failures."""

    def __init__(
        self,
        ffmpeg_gateway: FFmpegGateway,
        ffprobe_gateway: FFprobeGateway,
        video_scanner_gateway: VideoScannerGateway,
        logger: LoggerGateway,
    ) -> None:
        self._ffmpeg_gateway = ffmpeg_gateway
        self._ffprobe_gateway = ffprobe_gateway
        self._video_scanner_gateway = video_scanner_gateway
        self._logger = logger

    def execute(
        self,
        request: BatchRequest,
        on_progress: Callable[[str], None] | None = None,
        on_progress_percent: Callable[[int, int], None] | None = None,
    ) -> BatchSummary:
        """Process all videos in folder and never crash batch because of one file."""
        request.output_dir.mkdir(parents=True, exist_ok=True)
        input_files = self._video_scanner_gateway.scan(
            input_dir=request.input_dir,
            recursive=request.recursive,
        )

        self._log(on_progress, f"Scan được {len(input_files)} video từ: {request.input_dir}")
        if on_progress_percent is not None:
            on_progress_percent(0, len(input_files))

        results: list[ProcessResult] = []
        for index, input_file in enumerate(input_files, start=1):
            self._log(on_progress, f"[{index}/{len(input_files)}] Probe metadata: {input_file.name}")

            try:
                metadata = self._ffprobe_gateway.probe(input_path=input_file)
                self._log(
                    on_progress,
                    (
                        f"  metadata: {metadata.display_width}x{metadata.display_height}, "
                        f"rotate={metadata.rotation_degrees}, orientation={metadata.orientation.value}"
                    ),
                )

                job = VideoJob(
                    input_path=input_file,
                    output_dir=request.output_dir,
                    preset_name=request.preset_name,
                    mode=request.mode,
                    target_width=request.target_width,
                    target_height=request.target_height,
                    metadata=metadata,
                    overwrite=request.overwrite,
                    rotation_policy=request.rotation_policy,
                )

                if request.skip_portrait and metadata.orientation == Orientation.PORTRAIT:
                    result = ProcessResult(
                        input_path=input_file,
                        output_path=job.output_path,
                        success=True,
                        message="Skipped portrait video",
                        ffmpeg_args=[],
                        skipped=True,
                    )
                    self._log(on_progress, "  [SKIPPED] portrait video")
                    self._logger.info(f"SKIPPED portrait {input_file}")
                    results.append(result)
                    if on_progress_percent is not None:
                        on_progress_percent(len(results), len(input_files))
                    continue

                command = FFmpegCommandFactory.build(job)
                result = self._ffmpeg_gateway.execute(job=job, command_args=command)
                status = "OK" if result.success else "FAILED"
                self._log(on_progress, f"  [{status}] {job.output_path.name}")
                if result.success:
                    self._logger.info(f"{status} {input_file} -> {job.output_path}")
                else:
                    self._logger.error(
                        f"{status} {input_file} -> {job.output_path} | reason={result.message}"
                    )
            except Exception as ex:
                message = f"Unhandled error for {input_file.name}: {ex}"
                self._logger.exception(message)
                self._log(on_progress, f"  [FAILED] {message}")
                fallback_name = build_output_filename(input_file.stem, request.mode.value)
                result = ProcessResult(
                    input_path=input_file,
                    output_path=request.output_dir / fallback_name,
                    success=False,
                    message=message,
                    ffmpeg_args=[],
                )

            results.append(result)
            if on_progress_percent is not None:
                on_progress_percent(len(results), len(input_files))

        skipped_count = len([item for item in results if item.skipped])
        success_count = len([item for item in results if item.success and not item.skipped])
        failed_count = len([item for item in results if not item.success])
        self._logger.info(
            f"Batch summary | total={len(results)} success={success_count} "
            f"skipped={skipped_count} failed={failed_count}"
        )
        return BatchSummary(
            total=len(results),
            success=success_count,
            failed=failed_count,
            skipped=skipped_count,
            results=results,
        )

    def _log(self, on_progress: Callable[[str], None] | None, message: str) -> None:
        self._logger.info(message)
        if on_progress is not None:
            on_progress(message)
