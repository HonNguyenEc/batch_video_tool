import subprocess

from app.application.ports.ffmpeg_gateway import FFmpegGateway
from app.domain.entities.process_result import ProcessResult
from app.domain.entities.video_job import VideoJob
from app.infrastructure.ffmpeg.subprocess_runner import CommandExecutionError, SubprocessRunner


class FFmpegExecutor(FFmpegGateway):
    """FFmpeg adapter with retry-aware subprocess execution."""

    def __init__(
        self,
        ffmpeg_path: str = "ffmpeg",
        timeout_seconds: int = 300,
        retry_count: int = 2,
        retry_delay_seconds: float = 1.5,
    ) -> None:
        self._ffmpeg_path = ffmpeg_path
        self._runner = SubprocessRunner(
            timeout_seconds=timeout_seconds,
            retry_count=retry_count,
            retry_delay_seconds=retry_delay_seconds,
        )

    def execute(self, job: VideoJob, command_args: list[str]) -> ProcessResult:
        command = [self._ffmpeg_path, *command_args]
        try:
            result = self._runner.run(command)
            success = result.returncode == 0
            message = result.stderr if result.stderr else result.stdout
            if not message:
                message = f"ffmpeg exited with code {result.returncode}"
        except (CommandExecutionError, subprocess.SubprocessError) as exc:
            success = False
            message = f"ffmpeg process error: {exc}"

        return ProcessResult(
            input_path=job.input_path,
            output_path=job.output_path,
            success=success,
            message=message.strip() if message else "",
            ffmpeg_args=command_args,
        )
