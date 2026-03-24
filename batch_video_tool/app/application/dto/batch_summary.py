from dataclasses import dataclass

from app.domain.entities.process_result import ProcessResult


@dataclass(frozen=True)
class BatchSummary:
    total: int
    success: int
    failed: int
    skipped: int
    results: list[ProcessResult]
