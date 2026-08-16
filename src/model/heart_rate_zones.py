from dataclasses import dataclass


@dataclass(slots=True)
class HeartRateZone:
    number: int
    name: str
    min_hr: int
    max_hr: int
    duration: float = 0.0
    distance: float = 0.0


    @property
    def duration_minutes(self) -> float:
        return self.duration / 60.0


    @property
    def distance_km(self) -> float:
        return self.distance / 1000.0


    def duration_percent(self, total_duration: float) -> float:
        if total_duration <= 0:
            return 0.0

        return (
            self.duration / total_duration
        ) * 100.0