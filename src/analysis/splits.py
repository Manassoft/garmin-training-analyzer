from datetime import timedelta

from model.split import Split
from model.workout import Workout


def calculate_splits(workout: Workout) -> list[Split]:
    """
    Vypočítá kilometrové splity.

    Výsledek uloží do workout.splits.
    """

    points = workout.points

    workout.splits.clear()

    if len(points) < 2:
        return []

    split_start = 0
    next_km = 1000.0

    split_number = 1

    while split_start < len(points) - 1:

        split_end = None

        for i in range(split_start + 1, len(points)):

            if points[i].distance >= next_km:
                split_end = i
                break

        if split_end is None:
            break

        start = points[split_start]
        end = points[split_end]

        duration = end.time - start.time

        distance = end.distance - start.distance

        if distance <= 0:
            split_start = split_end
            next_km += 1000
            continue

        seconds = duration.total_seconds()

        pace = seconds / (distance / 1000.0)

        speed = (
            distance / seconds
        ) * 3.6 if seconds > 0 else 0.0

        hr = [
            p.heart_rate
            for p in points[split_start:split_end + 1]
            if p.heart_rate is not None
        ]

        cad = [
            p.cadence
            for p in points[split_start:split_end + 1]
            if p.cadence is not None
        ]

        altitudes = [
            p.altitude
            for p in points[split_start:split_end + 1]
            if p.altitude is not None
        ]

        ascent = 0.0
        descent = 0.0

        if len(altitudes) > 1:

            previous = altitudes[0]

            for altitude in altitudes[1:]:

                diff = altitude - previous

                if diff > 0:
                    ascent += diff
                else:
                    descent += abs(diff)

                previous = altitude

        split = Split(
            number=split_number,
            distance_m=distance,
            duration=duration,
            pace_sec_per_km=pace,
            average_speed=speed,
            avg_hr=round(sum(hr) / len(hr)) if hr else None,
            max_hr=max(hr) if hr else None,
            avg_cadence=round(sum(cad) / len(cad), 1) if cad else None,
            ascent=round(ascent, 1),
            descent=round(descent, 1),
            min_altitude=min(altitudes) if altitudes else None,
            max_altitude=max(altitudes) if altitudes else None,
        )

        workout.splits.append(split)

        split_number += 1
        split_start = split_end
        next_km += 1000.0

    return workout.splits