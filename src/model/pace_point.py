from dataclasses import dataclass


@dataclass
class PacePoint:
    distance: float
    pace: float | None