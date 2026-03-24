import customtkinter as ctk


class JobForm(ctk.CTkFrame):
    RESOLUTION_OPTIONS = [
        "1080x1920",
        "720x1280",
        "1920x1080",
        "1280x720",
        "1080x1080",
    ]

    ROTATION_OPTIONS = ["auto", "clockwise_90", "clockwise_180", "clockwise_270"]

    def __init__(
        self,
        master,
        on_pick_input_dir,
        on_pick_output_dir,
        on_start,
        on_open_output,
    ):
        super().__init__(master)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(3, weight=1)

        self.input_label = ctk.CTkLabel(self, text="Input folder:")
        self.input_label.grid(row=0, column=0, padx=8, pady=8, sticky="w")
        self.input_value = ctk.CTkLabel(self, text="(chưa chọn)", anchor="w")
        self.input_value.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        self.pick_input_btn = ctk.CTkButton(self, text="Chọn input", command=on_pick_input_dir)
        self.pick_input_btn.grid(row=0, column=2, padx=8, pady=8)

        self.output_label = ctk.CTkLabel(self, text="Output folder:")
        self.output_label.grid(row=1, column=0, padx=8, pady=8, sticky="w")
        self.output_value = ctk.CTkLabel(self, text="(chưa chọn)", anchor="w")
        self.output_value.grid(row=1, column=1, padx=8, pady=8, sticky="ew")
        self.pick_output_btn = ctk.CTkButton(self, text="Chọn output", command=on_pick_output_dir)
        self.pick_output_btn.grid(row=1, column=2, padx=8, pady=8)

        self.open_output_btn = ctk.CTkButton(self, text="Mở output", command=on_open_output)
        self.open_output_btn.grid(row=1, column=3, padx=8, pady=8, sticky="w")

        self.mode_label = ctk.CTkLabel(self, text="Mode:")
        self.mode_label.grid(row=2, column=0, padx=8, pady=8, sticky="w")
        self.mode_option = ctk.CTkOptionMenu(
            self,
            values=["rotate_only", "cover", "contain", "blur_background"],
        )
        self.mode_option.set("cover")
        self.mode_option.grid(row=2, column=1, padx=8, pady=8, sticky="w")

        self.rotation_label = ctk.CTkLabel(self, text="Rotation:")
        self.rotation_label.grid(row=2, column=2, padx=8, pady=8, sticky="w")
        self.rotation_option = ctk.CTkOptionMenu(self, values=self.ROTATION_OPTIONS)
        self.rotation_option.set("auto")
        self.rotation_option.grid(row=2, column=3, padx=8, pady=8, sticky="w")

        self.resolution_label = ctk.CTkLabel(self, text="Resolution:")
        self.resolution_label.grid(row=3, column=0, padx=8, pady=8, sticky="w")
        self.resolution_option = ctk.CTkOptionMenu(self, values=self.RESOLUTION_OPTIONS)
        self.resolution_option.set("1080x1920")
        self.resolution_option.grid(row=3, column=1, padx=8, pady=8, sticky="w")

        self.recursive_var = ctk.BooleanVar(value=False)
        self.recursive_check = ctk.CTkCheckBox(
            self,
            text="Scan recursive",
            variable=self.recursive_var,
            onvalue=True,
            offvalue=False,
        )
        self.recursive_check.grid(row=4, column=0, padx=8, pady=8, sticky="w")

        self.overwrite_var = ctk.BooleanVar(value=True)
        self.overwrite_check = ctk.CTkCheckBox(
            self,
            text="Overwrite output",
            variable=self.overwrite_var,
            onvalue=True,
            offvalue=False,
        )
        self.overwrite_check.grid(row=4, column=1, padx=8, pady=8, sticky="w")

        self.skip_portrait_var = ctk.BooleanVar(value=False)
        self.skip_portrait_check = ctk.CTkCheckBox(
            self,
            text="Skip portrait",
            variable=self.skip_portrait_var,
            onvalue=True,
            offvalue=False,
        )
        self.skip_portrait_check.grid(row=4, column=2, padx=8, pady=8, sticky="w")

        self.start_btn = ctk.CTkButton(self, text="Bắt đầu batch", command=on_start)
        self.start_btn.grid(row=4, column=3, padx=8, pady=8, sticky="e")

        self.progress = ctk.CTkProgressBar(self)
        self.progress.set(0)
        self.progress.grid(row=5, column=0, columnspan=4, padx=8, pady=(8, 4), sticky="ew")

        self.progress_text = ctk.CTkLabel(self, text="0 / 0")
        self.progress_text.grid(row=6, column=0, columnspan=4, padx=8, pady=(0, 8), sticky="w")

    def set_input_dir(self, value: str) -> None:
        self.input_value.configure(text=value)

    def set_output_dir(self, value: str) -> None:
        self.output_value.configure(text=value)

    def set_progress(self, done: int, total: int) -> None:
        if total <= 0:
            self.progress.set(0)
            self.progress_text.configure(text="0 / 0")
            return

        value = done / total
        if value < 0:
            value = 0
        if value > 1:
            value = 1
        self.progress.set(value)
        self.progress_text.configure(text=f"{done} / {total}")

    def set_controls_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self.pick_input_btn.configure(state=state)
        self.pick_output_btn.configure(state=state)
        self.open_output_btn.configure(state=state)
        self.mode_option.configure(state=state)
        self.rotation_option.configure(state=state)
        self.resolution_option.configure(state=state)
        self.recursive_check.configure(state=state)
        self.overwrite_check.configure(state=state)
        self.skip_portrait_check.configure(state=state)
        self.start_btn.configure(state=state)
