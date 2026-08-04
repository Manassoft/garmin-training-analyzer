from dataclasses import dataclass
from datetime import timedelta
from typing import Optional


@dataclass(slots=True)
class Split:
    """
    Jeden kilometr (nebo jiný úsek) aktivity.
    """

    # pořadí splitu
    number: int

    # délka úseku [m]
    distance_m: float

    # čas úseku
    duration: timedelta

    # tempo [s/km]
    pace_sec_per_km: float

    # rychlost [km/h]
    average_speed: float

    # tep
    avg_hr: Optional[int] = None
    max_hr: Optional[int] = None

    # kadence
    avg_cadence: Optional[float] = None

    # převýšení
    ascent: float = 0.0
    descent: float = 0.0

    # výška
    min_altitude: Optional[float] = None
    max_altitude: Optional[float] = None

    @property
    def pace_min_per_km(self) -> str:
        """
        Tempo ve formátu MM:SS.
        """

        total = int(round(self.pace_sec_per_km))

        minutes = total // 60
        seconds = total % 60

        return f"{minutes}:{seconds:02d}"

    @property
    def duration_seconds(self) -> float:
        return self.duration.total_seconds()

    def __repr__(self) -> str:
        return (
            f"Split("
            f"{self.number}, "
            f"{self.distance_m:.0f} m, "
            f"{self.pace_min_per_km}/km)"
        )