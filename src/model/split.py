from dataclasses import dataclass
from datetime import timedelta


@dataclass
class Split:
    number: int

    distance_m: float

    duration: timedelta

    pace_sec_per_km: float

    avg_hr: int

    max_hr: int

    avg_cadence: int

    ascent: float

    descent: float