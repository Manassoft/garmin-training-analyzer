from model.summary import Summary
from model.workout import Workout


def create_summary(workout: Workout) -> Summary:
    """
    Vypočítá souhrnné statistiky tréninku.
    """

    points = workout.points

    if not points:
        raise ValueError("Workout neobsahuje žádné trackpointy.")

    summary = Summary()

    # ---------------------------------------------------------
    # čas
    # ---------------------------------------------------------

    summary.duration = (
        points[-1].time - points[0].time
    ).total_seconds()

    # ---------------------------------------------------------
    # vzdálenost
    # ---------------------------------------------------------

    summary.distance = points[-1].distance

    # ---------------------------------------------------------
    # tempo
    # ---------------------------------------------------------

    if summary.distance > 0:

        distance_km = summary.distance / 1000.0

        summary.average_pace = (
            summary.duration / distance_km
        )

        summary.average_speed = (
            distance_km /
            (summary.duration / 3600.0)
        )

    # ---------------------------------------------------------
    # tep
    # ---------------------------------------------------------

    heart_rates = [
        p.heart_rate
        for p in points
        if p.heart_rate is not None
    ]

    if heart_rates:
        summary.average_hr = round(
            sum(heart_rates) / len(heart_rates)
        )
        summary.max_hr = max(heart_rates)

    # ---------------------------------------------------------
    # kadence
    # ---------------------------------------------------------

    cadences = [
        p.cadence
        for p in points
        if p.cadence is not None
    ]

    if cadences:
        summary.average_cadence = (
            sum(cadences) / len(cadences)
        )
        summary.max_cadence = max(cadences)

    # ---------------------------------------------------------
    # nadmořská výška
    # ---------------------------------------------------------

    altitudes = [
        p.altitude
        for p in points
        if p.altitude is not None
    ]

    if altitudes:

        summary.min_altitude = min(altitudes)
        summary.max_altitude = max(altitudes)

        ascent = 0.0
        descent = 0.0

        previous = altitudes[0]

        for altitude in altitudes[1:]:

            diff = altitude - previous

            if diff > 0:
                ascent += diff
            else:
                descent += abs(diff)

            previous = altitude

        summary.ascent = round(ascent, 1)
        summary.descent = round(descent, 1)

    workout.summary = summary

    return summary