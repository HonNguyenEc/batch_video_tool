import logging
from pathlib import Path

from app.application.ports.logger_gateway import LoggerGateway


class FileLogger(LoggerGateway):
    """File-based logger adapter with consistent formatter and level."""

    def __init__(
        self,
        log_file_path: str,
        logger_name: str = "batch_video_tool",
        log_level: str = "INFO",
    ) -> None:
        self._logger = logging.getLogger(logger_name)
        self._logger.setLevel(_parse_log_level(log_level))
        self._logger.propagate = False

        if not self._logger.handlers:
            file_path = Path(log_file_path)
            file_path.parent.mkdir(parents=True, exist_ok=True)

            formatter = logging.Formatter(
                fmt="%(asctime)s | %(levelname)s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )

            file_handler = logging.FileHandler(file_path, encoding="utf-8")
            file_handler.setFormatter(formatter)
            self._logger.addHandler(file_handler)

    def info(self, message: str) -> None:
        self._logger.info(message)

    def error(self, message: str) -> None:
        self._logger.error(message)

    def exception(self, message: str) -> None:
        self._logger.exception(message)


def _parse_log_level(log_level: str) -> int:
    normalized = (log_level or "INFO").upper()
    return {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }.get(normalized, logging.INFO)
