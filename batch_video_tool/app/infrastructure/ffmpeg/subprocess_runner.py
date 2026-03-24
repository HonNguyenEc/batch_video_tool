"""Shared subprocess execution with retry strategy for transient failures."""

from __future__ import annotations

from dataclasses import dataclass
import subprocess
import time


@dataclass(frozen=True)
class CommandResult:
    """Normalized command execution result."""

    command: list[str]
    returncode: int
    stdout: str
    stderr: str
    attempt: int


class CommandExecutionError(RuntimeError):
    """Raised when a command repeatedly fails after retries."""


class SubprocessRunner:
    """Execute subprocess commands with timeout + retry behavior."""

    def __init__(self, timeout_seconds: int, retry_count: int, retry_delay_seconds: float) -> None:
        self._timeout_seconds = timeout_seconds
        self._retry_count = retry_count
        self._retry_delay_seconds = retry_delay_seconds

    def run(self, command: list[str]) -> CommandResult:
        """Run command and retry if error appears transient."""
        last_exception: Exception | None = None
        last_result: CommandResult | None = None

        for attempt in range(1, self._retry_count + 2):
            try:
                completed = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    check=False,
                    timeout=self._timeout_seconds,
                )
                result = CommandResult(
                    command=command,
                    returncode=completed.returncode,
                    stdout=completed.stdout.strip(),
                    stderr=completed.stderr.strip(),
                    attempt=attempt,
                )
                if result.returncode == 0:
                    return result

                last_result = result

                if not self._is_transient_failure(result):
                    return result
                last_exception = CommandExecutionError(
                    "Transient command failure "
                    f"(code={result.returncode}, attempt={attempt}, stderr={result.stderr})"
                )
            except subprocess.TimeoutExpired as exc:
                last_exception = exc

            if attempt <= self._retry_count:
                time.sleep(self._retry_delay_seconds)

        if last_exception is None:
            if last_result is not None:
                raise CommandExecutionError(
                    f"Command failed (code={last_result.returncode}): {last_result.stderr}"
                )
            raise CommandExecutionError("Command failed without result")

        raise CommandExecutionError(str(last_exception)) from last_exception

    @staticmethod
    def _is_transient_failure(result: CommandResult) -> bool:
        """Best-effort transient code detection for Windows/common process exits."""
        transient_codes = {
            255,    # generic command failure in many binaries
            -1073741510,  # CTRL+C style interruption code on Windows
        }
        if result.returncode in transient_codes:
            return True

        stderr_lower = (result.stderr or "").lower()
        transient_markers = (
            "resource temporarily unavailable",
            "temporarily unavailable",
            "i/o error",
            "connection reset",
            "timed out",
        )
        return any(marker in stderr_lower for marker in transient_markers)
