from datetime import timedelta

from model.training_phase import TrainingPhase
from model.workout import Workout






def detect_training_phases(
    workout: Workout
) -> list[TrainingPhase]:
    """
    Automaticky rozpozná základní fáze tréninku.
    """

    points = workout.points

    if len(points) < 3:
        return []

    warmup_end = _detect_warmup_end(workout)
    cooldown_start = _detect_cooldown_start(workout)

    if cooldown_start <= warmup_end:
        return []

    phases = [
        TrainingPhase(
            name="Rozklus",
            start_index=0,
            end_index=warmup_end - 1
        ),
        TrainingPhase(
            name="Hlavní část",
            start_index=warmup_end,
            end_index=cooldown_start - 1
        ),
        TrainingPhase(
            name="Výklus",
            start_index=cooldown_start,
            end_index=len(points) - 1
        )
    ]

    workout.phases = phases

    return phases

def print_phase_diagnostics(workout: Workout) -> None:
    """
    Diagnostika vývoje TF a tempa po 2minutových oknech.
    Slouží pouze k návrhu algoritmu detekce fází.
    """

    points = workout.points

    if not points:
        return

    start_time = points[0].time
    end_time = points[-1].time

    window_seconds = 120

    current_start = start_time

    print()
    print("PHASE DIAGNOSTICS")
    print(
        "Time        HR avg   HR min   HR max   "
        "Pace avg   Points"
    )

    while current_start < end_time:

        current_end = (
            current_start
            + timedelta(seconds=window_seconds)
        )

        window = [
            p for p in points
            if current_start <= p.time < current_end
        ]

        if window:

            hr = [
                p.heart_rate
                for p in window
                if p.heart_rate is not None
            ]

            speeds = [
                p.speed
                for p in window
                if p.speed is not None
                and p.speed > 0
            ]

            if hr:
                hr_avg = sum(hr) / len(hr)
                hr_min = min(hr)
                hr_max = max(hr)
            else:
                hr_avg = 0
                hr_min = 0
                hr_max = 0

            if speeds:
                speed_avg = sum(speeds) / len(speeds)
                pace_avg = (
                    1000 / speed_avg
                )
            else:
                pace_avg = 0

            print(
                f"{current_start.strftime('%H:%M')}  "
                f"{hr_avg:7.1f}  "
                f"{hr_min:7}  "
                f"{hr_max:7}  "
                f"{pace_avg:8.1f}  "
                f"{len(window):6}"
            )

        current_start = current_end

def _window_stats(points):
    """
    Vrátí základní statistiky jednoho časového okna.
    """

    hr = [
        p.heart_rate
        for p in points
        if p.heart_rate is not None
    ]

    speed = [
        p.speed
        for p in points
        if p.speed is not None
        and p.speed > 0
    ]

    if not hr or not speed:
        return None

    return {
        "hr": sum(hr) / len(hr),
        "speed": sum(speed) / len(speed),
    }

def _detect_warmup_end(workout: Workout) -> int:
    """
    Najde přechod z rozklusu do hlavní části.

    Hledáme první okamžik, kdy:
    - TF dosáhne vyšší stabilní úrovně,
    - rychlost se již výrazně nemění,
    - tato situace přetrvá několik po sobě jdoucích oken.

    Používáme pouze diagnostická 2minutová okna.
    """

    points = workout.points

    if len(points) < 10:
        return 0

    window_seconds = 120

    start_time = points[0].time

    windows = []

    current_start = start_time

    while current_start < points[-1].time:

        current_end = (
            current_start
            + timedelta(seconds=window_seconds)
        )

        window = [
            p for p in points
            if current_start <= p.time < current_end
        ]

        stats = _window_stats(window)

        if stats is not None:
            windows.append(
                (
                    current_start,
                    stats
                )
            )

        current_start = current_end

    if len(windows) < 5:
        return 0

    # ---------------------------------------------------------
    # Hledáme stabilní náběh do hlavní části.
    #
    # TF musí být alespoň 148 bpm.
    # Rychlost se mezi sousedními okny nesmí měnit
    # o více než 0.30 m/s.
    #
    # Požadujeme 3 po sobě jdoucí stabilní okna.
    # ---------------------------------------------------------

    min_hr = 148.0
    max_speed_change = 0.30
    required_windows = 3

    for i in range(1, len(windows)):

        stable = True

        for j in range(
            i,
            min(
                i + required_windows,
                len(windows)
            )
        ):

            current = windows[j][1]
            previous = windows[j - 1][1]

            hr_ok = (
                current["hr"] >= min_hr
            )

            speed_change = abs(
                current["speed"]
                - previous["speed"]
            )

            speed_ok = (
                speed_change <= max_speed_change
            )

            if not hr_ok or not speed_ok:
                stable = False
                break

        if stable:

            boundary_time = windows[i][0]

            for index, point in enumerate(points):

                if point.time >= boundary_time:
                    return index

    return 0

def _detect_cooldown_start(workout: Workout) -> int:
    """
    Najde začátek skutečného výklusu.

    Hledáme poslední výrazný pokles TF z intenzivní
    části do nízké intenzity. Po tomto přechodu už
    nesmí následovat návrat k vysoké TF.
    """

    points = workout.points

    if len(points) < 10:
        return len(points) - 1

    window_seconds = 120

    windows = []

    current_start = points[0].time
    end_time = points[-1].time

    while current_start < end_time:

        current_end = (
            current_start
            + timedelta(seconds=window_seconds)
        )

        window = [
            p for p in points
            if current_start <= p.time < current_end
        ]

        stats = _window_stats(window)

        if stats is not None:
            windows.append(
                (
                    current_start,
                    stats
                )
            )

        current_start = current_end

    low_hr = 145
    high_hr = 150
    min_hr_drop = 7

    # ---------------------------------------------------------
    # Hledáme kandidáty od konce směrem zpět.
    # ---------------------------------------------------------

    for i in range(len(windows) - 1, 0, -1):

        previous = windows[i - 1][1]
        current = windows[i][1]

        hr_drop = (
            previous["hr"]
            - current["hr"]
        )

        # výrazný přechod z intenzivní části
        # do nízké intenzity
        if (
            previous["hr"] >= high_hr
            and current["hr"] < low_hr
            and hr_drop >= min_hr_drop
        ):

            # -------------------------------------------------
            # Ověříme, že od tohoto místa už není návrat
            # k vysoké intenzitě.
            # -------------------------------------------------

            valid = True

            for _, stats in windows[i:]:

                if stats["hr"] >= high_hr:
                    valid = False
                    break

            if not valid:
                continue

            boundary_time = windows[i][0]

            for index, point in enumerate(points):

                if point.time >= boundary_time:
                    return index

    return len(points) - 1

def segment_phase(
    workout: Workout,
    phase: TrainingPhase,
    window_seconds: int = 120,
) -> list:
    """
    Rozdělí fázi na časová okna a pro každé okno
    vrátí základní statistiky.

    Zatím pouze diagnostická verze.
    """

    points = workout.points[
        phase.start_index:phase.end_index + 1
    ]

    if not points:
        return []

    segments = []

    start_time = points[0].time
    end_time = points[-1].time

    current_start = start_time

    while current_start < end_time:

        current_end = (
            current_start
            + timedelta(seconds=window_seconds)
        )

        window = [
            p for p in points
            if current_start <= p.time < current_end
        ]

        stats = _window_stats(window)

        if stats is not None:

            segments.append({
                "start": current_start,
                "end": current_end,
                "hr": stats["hr"],
                "speed": stats["speed"],
                "points": len(window),
            })

        current_start = current_end

    return segments

def segment_phase(
    workout: Workout,
    phase: TrainingPhase,
    window_seconds: int = 120,
) -> list:
    """
    Rozdělí fázi na dvouminutová časová okna.

    Zatím jde pouze o diagnostickou segmentaci.
    """

    points = workout.points[
        phase.start_index:phase.end_index + 1
    ]

    if not points:
        return []

    segments = []

    start_time = points[0].time
    end_time = points[-1].time

    current_start = start_time

    while current_start < end_time:

        current_end = (
            current_start
            + timedelta(seconds=window_seconds)
        )

        window = [
            p for p in points
            if current_start <= p.time < current_end
        ]

        stats = _window_stats(window)

        if stats is not None:

            segments.append({
                "start": current_start,
                "end": current_end,
                "hr": stats["hr"],
                "speed": stats["speed"],
                "points": len(window),
            })

        current_start = current_end

    return segments