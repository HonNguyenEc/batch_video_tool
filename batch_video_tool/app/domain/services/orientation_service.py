from app.domain.entities.orientation import Orientation


def detect_orientation(width: int, height: int, rotation_degrees: int) -> Orientation:
    display_width = height if rotation_degrees in (90, 270) else width
    display_height = width if rotation_degrees in (90, 270) else height

    if display_width > display_height:
        return Orientation.LANDSCAPE
    if display_width < display_height:
        return Orientation.PORTRAIT
    return Orientation.SQUARE
