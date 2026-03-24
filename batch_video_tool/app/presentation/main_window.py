from collections.abc import Callable
import tkinter.filedialog as fd
import tkinter.messagebox as mb

import customtkinter as ctk

from app.presentation.ui.job_form import JobForm


class MainWindow:
    def __init__(self) -> None:
        ctk.set_appearance_mode("system")
        self.root = ctk.CTk()
        self.root.title("Batch Video Tool - FFmpeg")
        self.root.geometry("980x620")

        self.form = JobForm(
            self.root,
            on_pick_input_dir=lambda: None,
            on_pick_output_dir=lambda: None,
            on_start=lambda: None,
            on_open_output=lambda: None,
        )
        self.form.pack(fill="x", padx=16, pady=16)

        self.log_box = ctk.CTkTextbox(self.root)
        self.log_box.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def run(self) -> None:
        self.root.mainloop()

    def bind_actions(
        self,
        on_pick_input_dir: Callable[[], None],
        on_pick_output_dir: Callable[[], None],
        on_start: Callable[[], None],
        on_open_output: Callable[[], None],
    ) -> None:
        self.form.pick_input_btn.configure(command=on_pick_input_dir)
        self.form.pick_output_btn.configure(command=on_pick_output_dir)
        self.form.start_btn.configure(command=on_start)
        self.form.open_output_btn.configure(command=on_open_output)

    def ask_input_directory(self) -> str:
        return str(fd.askdirectory(title="Chọn thư mục input chứa video"))

    def ask_output_directory(self) -> str:
        return str(fd.askdirectory(title="Chọn thư mục output"))

    def get_mode(self) -> str:
        return self.form.mode_option.get().strip()

    def get_target_resolution(self) -> tuple[int, int]:
        raw = self.form.resolution_option.get().strip().lower()
        width_raw, height_raw = raw.split("x", maxsplit=1)
        width = int(width_raw)
        height = int(height_raw)
        if width <= 0 or height <= 0:
            raise ValueError("Resolution must be positive")
        return width, height

    def get_rotation_policy(self) -> str:
        return self.form.rotation_option.get().strip()

    def get_recursive(self) -> bool:
        return bool(self.form.recursive_var.get())

    def get_overwrite(self) -> bool:
        return bool(self.form.overwrite_var.get())

    def get_skip_portrait(self) -> bool:
        return bool(self.form.skip_portrait_var.get())

    def set_input_dir(self, value: str) -> None:
        self.form.set_input_dir(value)

    def set_output_dir(self, value: str) -> None:
        self.form.set_output_dir(value)

    def set_progress(self, done: int, total: int) -> None:
        self.form.set_progress(done, total)
        self.root.update_idletasks()

    def set_controls_enabled(self, enabled: bool) -> None:
        self.form.set_controls_enabled(enabled)
        self.root.update_idletasks()

    def append_log(self, message: str) -> None:
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.root.update_idletasks()

    def clear_log(self) -> None:
        self.log_box.delete("1.0", "end")

    @staticmethod
    def show_warning(title: str, message: str) -> None:
        mb.showwarning(title, message)

    @staticmethod
    def show_info(title: str, message: str) -> None:
        mb.showinfo(title, message)
