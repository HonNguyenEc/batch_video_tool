import os
from pathlib import Path
import queue
import threading
import traceback
from typing import Any

from app.application.dto.batch_request import BatchRequest
from app.application.use_cases.process_batch_videos import ProcessBatchVideosUseCase
from app.domain.entities.processing_mode import ProcessingMode
from app.domain.entities.rotation_policy import RotationPolicy
from app.presentation.main_window import MainWindow


class MainController:
    """Presentation controller: validates user input and delegates to use case."""

    def __init__(self, view: MainWindow, process_batch_videos_use_case: ProcessBatchVideosUseCase) -> None:
        self._view = view
        self._use_case = process_batch_videos_use_case
        self._input_dir: Path | None = None
        self._output_dir: Path | None = None
        self._is_processing = False
        self._event_queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        self._worker_thread: threading.Thread | None = None

    def bind(self) -> None:
        self._view.bind_actions(
            on_pick_input_dir=self.on_pick_input_dir,
            on_pick_output_dir=self.on_pick_output_dir,
            on_start=self.on_start,
            on_open_output=self.on_open_output,
        )

    def on_pick_input_dir(self) -> None:
        selected = self._view.ask_input_directory()
        if not selected:
            return

        self._input_dir = Path(selected)
        self._view.set_input_dir(str(self._input_dir))
        self._view.append_log(f"Input: {self._input_dir}")

    def on_pick_output_dir(self) -> None:
        selected = self._view.ask_output_directory()
        if not selected:
            return

        self._output_dir = Path(selected)
        self._view.set_output_dir(str(self._output_dir))
        self._view.append_log(f"Output: {self._output_dir}")

    def on_open_output(self) -> None:
        if self._output_dir is None:
            self._view.show_warning("Thiếu output", "Vui lòng chọn thư mục output trước")
            return

        if not self._output_dir.exists():
            self._view.show_warning("Output chưa tồn tại", f"Không tìm thấy thư mục: {self._output_dir}")
            return

        os.startfile(str(self._output_dir))

    def on_start(self) -> None:
        if self._is_processing:
            self._view.show_warning("Đang xử lý", "Batch đang chạy, vui lòng chờ hoàn tất")
            return

        if self._input_dir is None:
            self._view.show_warning("Thiếu input", "Vui lòng chọn thư mục input")
            return
        if self._output_dir is None:
            self._view.show_warning("Thiếu output", "Vui lòng chọn thư mục output")
            return

        try:
            target_width, target_height = self._view.get_target_resolution()
        except ValueError:
            self._view.show_warning("Sai resolution", "Resolution phải có dạng WIDTHxHEIGHT (vd: 1080x1920)")
            return

        mode_raw = self._view.get_mode()
        try:
            mode = ProcessingMode(mode_raw)
        except ValueError:
            self._view.show_warning("Sai mode", f"Mode không hợp lệ: {mode_raw}")
            return

        rotation_raw = self._view.get_rotation_policy()
        try:
            rotation_policy = RotationPolicy(rotation_raw)
        except ValueError:
            self._view.show_warning("Sai rotation", f"Rotation không hợp lệ: {rotation_raw}")
            return

        request = BatchRequest(
            input_dir=self._input_dir,
            output_dir=self._output_dir,
            mode=mode,
            target_width=target_width,
            target_height=target_height,
            recursive=self._view.get_recursive(),
            preset_name="medium",
            overwrite=self._view.get_overwrite(),
            skip_portrait=self._view.get_skip_portrait(),
            rotation_policy=rotation_policy,
        )

        self._is_processing = True
        self._view.set_controls_enabled(False)
        self._view.clear_log()
        self._view.set_progress(0, 0)
        self._view.append_log("Bắt đầu xử lý batch...")
        self._view.append_log(f"Rotation policy: {rotation_policy.value}")

        self._worker_thread = threading.Thread(
            target=self._run_batch_worker,
            args=(request,),
            daemon=True,
        )
        self._worker_thread.start()
        self._view.root.after(100, self._drain_worker_events)

    def _run_batch_worker(self, request: BatchRequest) -> None:
        """Run heavy batch task off the UI thread and send events back safely."""
        try:
            summary = self._use_case.execute(
                request=request,
                on_progress=lambda msg: self._event_queue.put(("log", msg)),
                on_progress_percent=lambda done, total: self._event_queue.put(
                    ("progress", (done, total))
                ),
            )
            self._event_queue.put(("done", summary))
        except Exception as exc:
            self._event_queue.put(("fatal", (str(exc), traceback.format_exc())))

    def _drain_worker_events(self) -> None:
        """Consume worker events and update UI on main thread."""
        done_received = False
        fatal_received = False

        while True:
            try:
                event_type, payload = self._event_queue.get_nowait()
            except queue.Empty:
                break

            if event_type == "log":
                self._view.append_log(str(payload))
            elif event_type == "progress":
                done, total = payload
                self._view.set_progress(int(done), int(total))
            elif event_type == "done":
                done_received = True
                self._handle_done(payload)
            elif event_type == "fatal":
                fatal_received = True
                message, stacktrace = payload
                self._view.append_log(f"[FATAL] Batch error: {message}")
                self._view.append_log(stacktrace)
                self._view.show_warning(
                    "Lỗi xử lý",
                    "Đã xảy ra lỗi nghiêm trọng trong quá trình batch. Xem log để biết chi tiết.",
                )

        if done_received or fatal_received:
            self._is_processing = False
            self._view.set_controls_enabled(True)
            return

        self._view.root.after(100, self._drain_worker_events)

    def _handle_done(self, summary: Any) -> None:
        """Render final summary after worker finished."""
        if summary.total == 0:
            self._view.show_info("Không có file", "Không tìm thấy video hợp lệ trong thư mục input")
            return

        for result in summary.results:
            if result.skipped:
                status = "SKIPPED"
            else:
                status = "OK" if result.success else "FAILED"
            self._view.append_log(f"[{status}] {result.input_path.name} -> {result.output_path.name}")

        self._view.show_info(
            "Hoàn tất",
            (
                f"Tổng: {summary.total}, "
                f"Thành công: {summary.success}, "
                f"Skip: {summary.skipped}, "
                f"Thất bại: {summary.failed}"
            ),
        )
