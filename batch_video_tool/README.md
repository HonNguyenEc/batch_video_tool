# Batch Video Tool (FFmpeg + CustomTkinter)

Desktop tool xử lý batch video trên Windows theo clean architecture nhẹ.

## Tính năng chính

- Chọn thư mục input/output
- Batch mode: `rotate_only`, `cover`, `contain`, `blur_background`
- Rotation policy thủ công: `auto`, `clockwise_90`, `clockwise_180`, `clockwise_270`
- Resolution selector
- Overwrite / Skip portrait
- Progress bar + realtime log
- Mở nhanh thư mục output
- Retry subprocess cho ffmpeg/ffprobe

## Cấu trúc

- `app/domain`: entity + rule xử lý
- `app/application`: use case + ports
- `app/infrastructure`: adapter ffmpeg/ffprobe/filesystem/logging/config
- `app/presentation`: UI + controller (tách business khỏi GUI)

## Yêu cầu

- Python 3.10+
- FFmpeg + FFprobe có trong `PATH` hoặc set env:
  - `FFMPEG_PATH`
  - `FFPROBE_PATH`

## Cài đặt

```bash
pip install -r batch_video_tool/requirements.txt
```

## Chạy app

```bash
python batch_video_tool/run.py
```

## Biến môi trường (tuỳ chọn)

- `FFMPEG_PATH=ffmpeg`
- `FFPROBE_PATH=ffprobe`
- `BATCH_VIDEO_LOG_FILE=logs/batch_video_tool.log`
- `BATCH_VIDEO_LOG_LEVEL=INFO`
- `BATCH_VIDEO_SUBPROCESS_TIMEOUT=300`
- `BATCH_VIDEO_SUBPROCESS_RETRIES=2`
- `BATCH_VIDEO_SUBPROCESS_RETRY_DELAY=1.5`

## Logging

- File log mặc định: `logs/batch_video_tool.log`
