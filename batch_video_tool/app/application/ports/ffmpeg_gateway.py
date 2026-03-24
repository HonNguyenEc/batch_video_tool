from abc import ABC, abstractmethod

from app.domain.entities.process_result import ProcessResult
from app.domain.entities.video_job import VideoJob


class FFmpegGateway(ABC):
    @abstractmethod
    def execute(self, job: VideoJob, command_args: list[str]) -> ProcessResult:
        raise NotImplementedError


