from enum import Enum


class ProcessingMode(str, Enum):
    ROTATE_ONLY = "rotate_only"
    COVER = "cover"
    CONTAIN = "contain"
    BLUR_BACKGROUND = "blur_background"
