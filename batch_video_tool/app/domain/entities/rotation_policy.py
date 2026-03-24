from enum import Enum


class RotationPolicy(str, Enum):
    """Manual rotation policy from UI."""

    AUTO = "auto"
    CLOCKWISE_90 = "clockwise_90"
    CLOCKWISE_180 = "clockwise_180"
    CLOCKWISE_270 = "clockwise_270"
