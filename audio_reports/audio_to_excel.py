import argparse
from pathlib import Path
from typing import Iterable, Optional
import tkinter as tk
from tkinter import filedialog, messagebox

from mutagen import File as MutagenFile
from openpyxl import Workbook


SUPPORTED_EXTENSIONS = {
    ".mp3",
    ".wav",
    ".m4a",
    ".flac",
    ".aac",
    ".ogg",
    ".wma",
    ".opus",
}


def iter_audio_files(folder: Path, recursive: bool) -> Iterable[Path]:
    pattern = "**/*" if recursive else "*"
    for path in folder.glob(pattern):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            yield path


def get_duration_seconds(audio_path: Path) -> Optional[float]:
    """Return duration in seconds or None if the file cannot be read."""
    try:
        audio = MutagenFile(audio_path)
        if audio is None or not hasattr(audio, "info") or audio.info is None:
            return None
        length = getattr(audio.info, "length", None)
        if length is None:
            return None
        return float(length)
    except Exception:
        return None


def export_audio_report(input_folder: Path, output_file: Path, recursive: bool) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Audio Report"
    sheet.append(["file_name", "length_by_minute", "length_by_second", "full_path"])

    total_files = 0
    failed_files = 0

    for audio_file in iter_audio_files(input_folder, recursive=recursive):
        total_files += 1
        duration_seconds = get_duration_seconds(audio_file)

        if duration_seconds is None:
            failed_files += 1
            continue

        duration_minutes = duration_seconds / 60
        sheet.append(
            [
                audio_file.name,
                round(duration_minutes, 2),
                round(duration_seconds, 2),
                str(audio_file.resolve()),
            ]
        )

    output_file.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output_file)

    print(f"Done. Scanned {total_files} audio files.")
    print(f"Saved report to: {output_file.resolve()}")
    if failed_files:
        print(f"Skipped {failed_files} file(s) because duration could not be read.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scan audio files in a folder and export filename + duration to an Excel file."
    )
    parser.add_argument(
        "input_folder",
        nargs="?",
        help="Folder containing voice/audio files.",
    )
    parser.add_argument(
        "output_excel",
        nargs="?",
        default="audio_report.xlsx",
        help="Output Excel file path (default: audio_report.xlsx)",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Include subfolders while scanning.",
    )
    parser.add_argument(
        "--ui",
        action="store_true",
        help="Open a simple graphical UI.",
    )
    return parser.parse_args()


def run_simple_ui() -> None:
    root = tk.Tk()
    root.title("Audio to Excel")
    root.geometry("620x230")

    input_var = tk.StringVar()
    output_var = tk.StringVar(value=str((Path.cwd() / "audio_report.xlsx").resolve()))
    recursive_var = tk.BooleanVar(value=True)
    status_var = tk.StringVar(value="Select a folder and click Export")

    def pick_input_folder() -> None:
        selected = filedialog.askdirectory(title="Choose input folder")
        if selected:
            input_var.set(selected)

    def pick_output_file() -> None:
        selected = filedialog.asksaveasfilename(
            title="Save Excel file as",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile="audio_report.xlsx",
        )
        if selected:
            output_var.set(selected)

    def export_action() -> None:
        input_value = input_var.get().strip()
        output_value = output_var.get().strip()

        if not input_value:
            messagebox.showwarning("Missing input", "Please choose an input folder.")
            return
        if not output_value:
            messagebox.showwarning("Missing output", "Please choose an output Excel file.")
            return

        input_folder = Path(input_value)
        output_file = Path(output_value)

        if not input_folder.exists() or not input_folder.is_dir():
            messagebox.showerror("Invalid folder", "Input folder does not exist or is not a directory.")
            return

        try:
            status_var.set("Exporting...")
            root.update_idletasks()
            export_audio_report(
                input_folder=input_folder,
                output_file=output_file,
                recursive=recursive_var.get(),
            )
            status_var.set(f"Done: {output_file}")
            messagebox.showinfo("Success", f"Excel file created:\n{output_file}")
        except Exception as exc:
            status_var.set("Export failed")
            messagebox.showerror("Error", f"Export failed:\n{exc}")

    # Row 1 - input folder
    tk.Label(root, text="Input folder:").grid(row=0, column=0, padx=10, pady=12, sticky="w")
    tk.Entry(root, textvariable=input_var, width=60).grid(row=0, column=1, padx=6, pady=12)
    tk.Button(root, text="Browse", command=pick_input_folder, width=10).grid(
        row=0, column=2, padx=10, pady=12
    )

    # Row 2 - output excel
    tk.Label(root, text="Output Excel:").grid(row=1, column=0, padx=10, pady=6, sticky="w")
    tk.Entry(root, textvariable=output_var, width=60).grid(row=1, column=1, padx=6, pady=6)
    tk.Button(root, text="Browse", command=pick_output_file, width=10).grid(
        row=1, column=2, padx=10, pady=6
    )

    # Row 3 - options
    tk.Checkbutton(root, text="Scan subfolders (recursive)", variable=recursive_var).grid(
        row=2, column=1, sticky="w", padx=6, pady=8
    )

    # Row 4 - export button
    tk.Button(root, text="Export to Excel", command=export_action, width=20).grid(
        row=3, column=1, sticky="w", padx=6, pady=8
    )

    # Row 5 - status
    tk.Label(root, textvariable=status_var, fg="blue").grid(
        row=4, column=0, columnspan=3, sticky="w", padx=10, pady=10
    )

    root.mainloop()


def main() -> None:
    args = parse_args()

    if args.ui:
        run_simple_ui()
        return

    if not args.input_folder:
        raise SystemExit("Please provide input_folder (or run with --ui).")

    input_folder = Path(args.input_folder)
    output_file = Path(args.output_excel)

    if not input_folder.exists() or not input_folder.is_dir():
        raise SystemExit(f"Input folder not found or not a directory: {input_folder}")

    export_audio_report(input_folder, output_file, recursive=args.recursive)


if __name__ == "__main__":
    main()
