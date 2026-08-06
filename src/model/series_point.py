from dataclasses import dataclass


@dataclass(slots=True)
class SeriesPoint:
    """
    Univerzální bod datové řady.

    distance ... vzdálenost od startu [m]
    value ..... hodnota měřené veličiny
    """

    distance: float
    value: float | None
