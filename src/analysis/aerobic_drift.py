from typing import Optional

from model.workout import Workout
from model.training_phase import TrainingPhase


def calculate_aerobic_drift(
    workout: Workout,
    phase: Optional[TrainingPhase] = None,
) -> Optional[float]:
    """
    Vypočítá aerobní drift pro rovnoměrnou hlavní část tréninku.

    Drift je změna poměru TF / rychlost mezi první
    a druhou polovinou hlavní části.

    Pokud je hlavní část příliš proměnlivá,
    drift se nevyhodnotí.
    """

    if phase is None:
        return None

    points = workout.points[
        phase.start_index:phase.end_index + 1
    ]

    if len(points) < 300:
        return None

    valid = [
        p for p in points
        if p.heart_rate is not None
        and p.speed is not None
        and p.speed > 0
    ]

    if len(valid) < 300:
        return None

    # ---------------------------------------------------------
    # Rozdělíme hlavní část na časová okna.
    #
    # Každé okno má 2 minuty.
    # ---------------------------------------------------------

    window_size = 120

    windows = []

    for start in range(
        0,
        len(valid),
        window_size
    ):
        window = valid[
            start:start + window_size
        ]

        if len(window) < 60:
            continue

        avg_hr = (
            sum(p.heart_rate for p in window)
            / len(window)
        )

        avg_speed = (
            sum(p.speed for p in window)
            / len(window)
        )

        if avg_speed <= 0:
            continue

        windows.append(
            {
                "hr": avg_hr,
                "speed": avg_speed,
                "ratio": avg_hr / avg_speed,
            }
        )

    # Potřebujeme dostatek oken
    if len(windows) < 6:
        return None

    # ---------------------------------------------------------
    # Kontrola stability rychlosti.
    #
    # Nepoužíváme min/max, protože jednotlivý artefakt
    # by mohl celý výpočet znehodnotit.
    #
    # Porovnáváme medián rychlosti v jednotlivých oknech.
    # ---------------------------------------------------------

    speeds = [
        w["speed"]
        for w in windows
    ]

    sorted_speeds = sorted(speeds)

    median_speed = sorted_speeds[
        len(sorted_speeds) // 2
    ]

    if median_speed <= 0:
        return None

    deviations = [
        abs(speed - median_speed)
        / median_speed
        for speed in speeds
    ]

    stable_windows = [
        deviation
        for deviation in deviations
        if deviation <= 0.15
    ]

    # alespoň 70 % oken musí být relativně stabilních
    if len(stable_windows) < len(windows) * 0.70:
        return None

    # ---------------------------------------------------------
    # První a druhá polovina.
    # ---------------------------------------------------------

    midpoint = len(windows) // 2

    first_half = windows[:midpoint]
    second_half = windows[midpoint:]

    if not first_half or not second_half:
        return None

    first_ratio = (
        sum(w["ratio"] for w in first_half)
        / len(first_half)
    )

    second_ratio = (
        sum(w["ratio"] for w in second_half)
        / len(second_half)
    )

    if first_ratio <= 0:
        return None

    drift = (
        (second_ratio - first_ratio)
        / first_ratio
    ) * 100.0

    return drift