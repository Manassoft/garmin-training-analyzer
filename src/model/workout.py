from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Optional, TYPE_CHECKING
from model.trackpoint import TrackPoint
from model.training_phase import TrainingPhase

if TYPE_CHECKING:
    from model.summary import Summary
    from model.split import Split
    from model.thresholds import Thresholds
    from model.heart_rate_zones import HeartRateZone


@dataclass(slots=True)
class Workout:
    """
    Kompletní načtený trénink.

    Obsahuje všechny TrackPointy a výsledky analýz.
    """

    # všechny body aktivity
    points: List[TrackPoint] = field(default_factory=list)

    # výsledky analýz
    summary: Optional["Summary"] = None
    splits: List["Split"] = field(default_factory=list)

    # budoucí rozšíření
    intervals: list = field(default_factory=list)

    # fáze tréninku
    phases: List[TrainingPhase] = field(
        default_factory=list
    )

    # tréninkové prahy
    thresholds: Optional["Thresholds"] = None

    # tepové zóny
    heart_rate_zones: List["HeartRateZone"] = field(
        default_factory=list
    )

    # ---------------------------------------------------------
    # aerobní drift
    # ---------------------------------------------------------

    # původní drift bez korekce terénu (%)
    drift: Optional[float] = None

    # aerobní drift po korekci terénu (%)
    drift_terrain_corrected: Optional[float] = None

    # R² regrese terén + čas
    drift_terrain_r2: Optional[float] = None

    drift_terrain_time_coefficient: Optional[float] = None
    drift_terrain_grade_coefficient: Optional[float] = None

    @property
    def start_time(self) -> Optional[datetime]:
        """Čas začátku aktivity."""
        if not self.points:
            return None
        return self.points[0].time

    @property
    def end_time(self) -> Optional[datetime]:
        """Čas konce aktivity."""
        if not self.points:
            return None
        return self.points[-1].time

    @property
    def duration(self) -> timedelta:
        """Celková doba aktivity."""
        if len(self.points) < 2:
            return timedelta(0)

        return self.points[-1].time - self.points[0].time

    @property
    def distance(self) -> float:
        """Celková vzdálenost v metrech."""
        if not self.points:
            return 0.0

        return self.points[-1].distance

    @property
    def distance_km(self) -> float:
        """Celková vzdálenost v kilometrech."""
        return self.distance / 1000.0

    @property
    def has_gps(self) -> bool:
        """Vrací True pokud alespoň jeden bod obsahuje GPS."""
        return any(p.has_position for p in self.points)

    @property
    def has_hr(self) -> bool:
        """Vrací True pokud aktivita obsahuje tep."""
        return any(p.has_hr for p in self.points)

    def clear_analysis(self) -> None:
        """
        Vymaže výsledky všech analýz.
        Používá se před novým výpočtem.
        """
        self.summary = None
        self.splits.clear()
        self.intervals.clear()
        self.phases.clear()
        self.thresholds = None
        self.heart_rate_zones.clear()
        self.drift = None
        self.drift_terrain_corrected = None
        self.drift_terrain_r2 = None
        self.drift_terrain_time_coefficient = None
        self.drift_terrain_grade_coefficient = None
        self.drift_reliability = None

    def __len__(self) -> int:
        return len(self.points)

    def __iter__(self):
        return iter(self.points)

    def __repr__(self) -> str:
        return (
            f"Workout("
            f"points={len(self.points)}, "
            f"distance={self.distance_km:.2f} km, "
            f"duration={self.duration})"
        )