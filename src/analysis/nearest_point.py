from model.workout import Workout
from model.trackpoint import TrackPoint


def find_nearest_point(
    workout: Workout,
    distance_km: float
) -> TrackPoint:

    return min(
        (
            p for p in workout.points
            if p.heart_rate is not None
        ),
        key=lambda p: abs(
            p.distance / 1000 - distance_km
        )
    )