from typing import Optional


def format_duration(seconds: float) -> str:
    """
    Převede sekundy na HH:MM:SS.
    """

    total = int(round(seconds))

    hours = total // 3600
    minutes = (total % 3600) // 60
    secs = total % 60

    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def format_pace(seconds_per_km: Optional[float]) -> str:
    """
    Tempo MM:SS /km.
    """

    if seconds_per_km is None:
        return "-"

    total = int(round(seconds_per_km))

    minutes = total // 60
    seconds = total % 60

    return f"{minutes}:{seconds:02d} /km"


def format_speed(speed: Optional[float]) -> str:

    if speed is None:
        return "-"

    return f"{speed:.2f} km/h"


def format_hr(hr: Optional[int]) -> str:

    if hr is None:
        return "-"

    return str(hr)


def format_float(value: Optional[float], decimals: int = 1) -> str:

    if value is None:
        return "-"

    return f"{value:.{decimals}f}"