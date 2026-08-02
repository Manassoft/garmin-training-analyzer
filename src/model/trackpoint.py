from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class TrackPoint:
    time: datetime
    latitude: Optional[float]
    longitude: Optional[float]
    altitude: Optional[float]
    distance: float
    heart_rate: Optional[int]
    cadence: Optional[int]