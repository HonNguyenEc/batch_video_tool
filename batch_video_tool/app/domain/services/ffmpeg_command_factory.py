from app.domain.entities.processing_mode import ProcessingMode
from app.domain.entities.rotation_policy import RotationPolicy
from app.domain.entities.video_job import VideoJob


class FFmpegCommandFactory:
    @staticmethod
    def build(job: VideoJob) -> list[str]:
        if job.mode == ProcessingMode.BLUR_BACKGROUND:
            return FFmpegCommandFactory._build_blur_background_command(job)

        overwrite_flag = "-y" if job.overwrite else "-n"
        video_filter = FFmpegCommandFactory._build_simple_video_filter(job)
        command = [
            overwrite_flag,
            "-i",
            str(job.input_path),
            "-vf",
            video_filter,
            "-c:v",
            "libx264",
            "-preset",
            job.preset_name,
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(job.output_path),
        ]
        return command

    @staticmethod
    def _build_simple_video_filter(job: VideoJob) -> str:
        filters: list[str] = []

        rotate_filter = FFmpegCommandFactory._rotation_filter(
            metadata_rotation_degrees=job.metadata.rotation_degrees,
            rotation_policy=job.rotation_policy,
        )
        if rotate_filter:
            filters.append(rotate_filter)

        width = job.target_width
        height = job.target_height

        if job.mode == ProcessingMode.ROTATE_ONLY:
            return ",".join(filters) if filters else "null"

        if job.mode == ProcessingMode.COVER:
            filters.append(
                f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}"
            )
        elif job.mode == ProcessingMode.CONTAIN:
            filters.append(
                f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black"
            )

        return ",".join(filters) if filters else "null"

    @staticmethod
    def _build_blur_background_command(job: VideoJob) -> list[str]:
        width = job.target_width
        height = job.target_height
        overwrite_flag = "-y" if job.overwrite else "-n"
        rotation_filter = FFmpegCommandFactory._rotation_filter(
            metadata_rotation_degrees=job.metadata.rotation_degrees,
            rotation_policy=job.rotation_policy,
        )
        rotate_part = f"{rotation_filter}," if rotation_filter else ""

        filter_complex = (
            f"[0:v]{rotate_part}split=2[fg][bg];"
            f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},"
            "boxblur=20:10[bg_blur];"
            f"[fg]scale={width}:{height}:force_original_aspect_ratio=decrease[fg_scaled];"
            "[bg_blur][fg_scaled]overlay=(W-w)/2:(H-h)/2[vout]"
        )

        return [
            overwrite_flag,
            "-i",
            str(job.input_path),
            "-filter_complex",
            filter_complex,
            "-map",
            "[vout]",
            "-map",
            "0:a?",
            "-c:v",
            "libx264",
            "-preset",
            job.preset_name,
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(job.output_path),
        ]

    @staticmethod
    def _rotation_filter(metadata_rotation_degrees: int, rotation_policy: RotationPolicy) -> str:
        if rotation_policy == RotationPolicy.CLOCKWISE_90:
            return "transpose=1"
        if rotation_policy == RotationPolicy.CLOCKWISE_180:
            return "hflip,vflip"
        if rotation_policy == RotationPolicy.CLOCKWISE_270:
            return "transpose=2"

        normalized = metadata_rotation_degrees % 360
        if normalized == 90:
            return "transpose=1"
        if normalized == 180:
            return "hflip,vflip"
        if normalized == 270:
            return "transpose=2"
        return ""
