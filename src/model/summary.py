from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class Summary:
    """
    Souhrnné statistiky tréninku.
    Hodnoty jsou vypočítány po načtení TCX.
    """

    # čas
    duration: float = 0.0          # s

    # vzdálenost
    distance: float = 0.0          # m

    # tempo
    average_pace: Optional[float] = None     # s/km
    moving_pace: Optional[float] = None      # s/km

    # rychlost
    average_speed: Optional[float] = None    # km/h
    max_speed: Optional[float] = None        # km/h

    # tep
    average_hr: Optional[int] = None
    max_hr: Optional[int] = None

    # kadence
    average_cadence: Optional[float] = None
    max_cadence: Optional[int] = None

    # výška
    ascent: float = 0.0
    descent: float = 0.0
    min_altitude: Optional[float] = None
    max_altitude: Optional[float] = None

    # výkon (Garmin Extensions)
    average_power: Optional[float] = None
    max_power: Optional[int] = None

    # energetický výdej
    calories: Optional[int] = None

    @property
    def distance_km(self) -> float:
        return self.distance / 1000.0

    @property
    def duration_minutes(self) -> float:
        return self.duration / 60.0

    @property
    def duration_hours(self) -> float:
        return self.duration / 3600.0

    def __repr__(self) -> str:
        return (
            f"Summary("
            f"distance={self.distance_km:.2f} km, "
            f"time={self.duration:.0f} s, "
            f"avg_hr={self.average_hr})"
        )