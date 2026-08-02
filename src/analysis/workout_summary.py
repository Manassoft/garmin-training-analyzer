from dataclasses import dataclass
from datetime import timedelta
from typing import List

from parser.tcx_parser import TrackPoint


@dataclass
class WorkoutSummary:
    start_time: str
    duration: timedelta
    distance_km: float
    point_count: int
    avg_hr: int
    max_hr: int


def create_summary(points: List[TrackPoint]) -> WorkoutSummary:
    if not points:
        raise ValueError("Soubor neobsahuje žádné trackpointy.")

    start = points[0].time
    end = points[-1].time

    duration = end - start

    distance = points[-1].distance / 1000.0

    heart_rates = [
        p.heart_rate
        for p in points
        if p.heart_rate is not None
    ]

    avg_hr = round(sum(heart_rates) / len(heart_rates)) if heart_rates else 0
    max_hr = max(heart_rates) if heart_rates else 0

    return WorkoutSummary(
        start_time=start.strftime("%Y-%m-%d %H:%M:%S"),
        duration=duration,
        distance_km=distance,
        point_count=len(points),
        avg_hr=avg_hr,
        max_hr=max_hr,
    )