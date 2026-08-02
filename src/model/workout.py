from dataclasses import dataclass, field
from typing import List, Optional

from model.trackpoint import TrackPoint
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from analysis.workout_summary import WorkoutSummary


@dataclass
class Workout:
    points: List[TrackPoint]

    summary: Optional["WorkoutSummary"] = None

    splits: list = field(default_factory=list)

    intervals: list = field(default_factory=list)

    drift: Optional[float] = None