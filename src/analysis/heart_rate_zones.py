from model.heart_rate_zones import HeartRateZone
from model.workout import Workout


def calculate_heart_rate_zones(
    workout: Workout,
) -> list[HeartRateZone]:

    if workout.thresholds is None:
        raise ValueError(
            "Pro výpočet tepových zón musí být nastaveny prahy."
        )

    thresholds = workout.thresholds

    if thresholds.z1_max is None:
        raise ValueError("Hranice Z1 není nastavena.")

    if thresholds.z2_max is None:
        raise ValueError("Hranice Z2 není nastavena.")

    if thresholds.z3_max is None:
        raise ValueError("Hranice Z3 není nastavena.")

    if thresholds.z4_max is None:
        raise ValueError("Hranice Z4 není nastavena.")

    zones = [
        HeartRateZone(
            number=1,
            name="Z1",
            min_hr=0,
            max_hr=thresholds.z1_max,
        ),
        HeartRateZone(
            number=2,
            name="Z2",
            min_hr=thresholds.z1_max + 1,
            max_hr=thresholds.z2_max,
        ),
        HeartRateZone(
            number=3,
            name="Z3",
            min_hr=thresholds.z2_max + 1,
            max_hr=thresholds.z3_max,
        ),
        HeartRateZone(
            number=4,
            name="Z4",
            min_hr=thresholds.z3_max + 1,
            max_hr=thresholds.z4_max,
        ),
        HeartRateZone(
            number=5,
            name="Z5",
            min_hr=thresholds.z4_max + 1,
            max_hr=250,
        ),
    ]

    for previous, current in zip(
        workout.points,
        workout.points[1:]
    ):

        if current.heart_rate is None:
            continue

        duration = (
            current.time - previous.time
        ).total_seconds()

        distance = (
            current.distance - previous.distance
        )

        hr = current.heart_rate

        for zone in zones:

            if zone.min_hr <= hr <= zone.max_hr:

                zone.duration += duration
                zone.distance += distance

                break

    return zones