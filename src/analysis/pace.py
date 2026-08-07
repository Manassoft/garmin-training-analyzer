from model.workout import Workout
from model.series_point import SeriesPoint



def calculate_pace(workout: Workout):

    points = workout.points

    pace = []

    if len(points) < 2:
        return pace

    for previous, current in zip(points[:-1], points[1:]):

        distance = current.distance - previous.distance
        seconds = (
            current.time - previous.time
        ).total_seconds()

        if distance <= 0 or seconds <= 0:
            pace.append(
                SeriesPoint(
                    distance=current.distance,
                    value=None
                )
            )
            continue

        speed = distance / seconds          # m/s

        pace_sec_per_km = 1000 / speed

        pace.append(
            SeriesPoint(
                distance=current.distance,
                value=pace_sec_per_km
            )
        )

    return pace