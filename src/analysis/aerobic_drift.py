from typing import Optional

from model.workout import Workout
from model.training_phase import TrainingPhase
from datetime import timedelta

MIN_REGRESSION_POINTS = 6

def _calculate_terrain_factor(window):
    """
    Vrátí jednoduchý faktor terénní náročnosti okna.

    Kladný sklon = stoupání
    Záporný sklon = klesání
    Blízko nuly = rovina

    Faktor zatím pouze popisuje terén.
    Nepoužívá se ještě přímo pro výpočet driftu.
    """

    altitude_points = [
        p for p in window
        if p.altitude is not None
    ]

    if len(altitude_points) < 2:
        return None, None

    altitude_start = altitude_points[0]
    altitude_end = altitude_points[-1]

    altitude_delta = (
        altitude_end.altitude
        - altitude_start.altitude
    )

    distance_delta = (
        altitude_end.distance
        - altitude_start.distance
    )

    if distance_delta <= 0:
        return None, altitude_delta

    grade = (
        altitude_delta
        / distance_delta
    ) * 100.0

    return grade, altitude_delta




def _calculate_time_terrain_regression(windows):
    """
    Vícenásobná lineární regrese:

        HR = intercept
             + time_coefficient * time
             + grade_coefficient * grade

    time = pořadí okna
    grade = sklon v %

    Vrací:
        intercept
        time_coefficient
        grade_coefficient
        r_squared
    """

    points = [
        w
        for w in windows
        if w["grade"] is not None
    ]

    if len(points) < MIN_REGRESSION_POINTS:
        return None

    # ---------------------------------------------------------
    # Kontrola, zda je v datech vůbec dostatečná variabilita
    # sklonu.
    #
    # Pokud jsou všechny úseky prakticky rovina, regresní
    # koeficient sklonu nemá dostatečnou informační hodnotu.
    # ---------------------------------------------------------

    grades = [
        w["grade"]
        for w in points
    ]

    grade_range = (
        max(grades) - min(grades)
    )

    if grade_range < 0.5:
        return None

    times = [
        i
        for i, w in enumerate(windows)
        if w["grade"] is not None
    ]

    grades = [
        w["grade"]
        for w in points
    ]

    # ---------------------------------------------------------
    # Diagnostika korelace času a sklonu.
    #
    # Pokud jsou time a grade silně korelované,
    # regresní model může mít problém spolehlivě
    # oddělit časový drift TF od vlivu terénu.
    # ---------------------------------------------------------

    mean_time_corr = sum(times) / len(times)
    mean_grade_corr = sum(grades) / len(grades)

    dt_corr = [
        t - mean_time_corr
        for t in times
    ]

    dg_corr = [
        g - mean_grade_corr
        for g in grades
    ]

    covariance_time_grade = sum(
        t * g
        for t, g in zip(dt_corr, dg_corr)
    )

    variance_time = sum(
        t * t
        for t in dt_corr
    )

    variance_grade = sum(
        g * g
        for g in dg_corr
    )

    if (
        variance_time > 0
        and variance_grade > 0
    ):
        time_grade_correlation = (
            covariance_time_grade
            / (
                variance_time
                * variance_grade
            ) ** 0.5
        )
    else:
        time_grade_correlation = 0.0

    print()
    print("TIME + GRADE CORRELATION DIAGNOSTICS")
    print(
        f"Time/grade correlation: "
        f"{time_grade_correlation:+.3f}"
    )


    heart_rates = [
        w["hr"]
        for w in points
    ]

    n = len(points)

    mean_time = sum(times) / n
    mean_grade = sum(grades) / n
    mean_hr = sum(heart_rates) / n

    # ---------------------------------------------------------
    # Odchylky od průměru
    # ---------------------------------------------------------

    dt = [
        t - mean_time
        for t in times
    ]

    dg = [
        g - mean_grade
        for g in grades
    ]

    dy = [
        hr - mean_hr
        for hr in heart_rates
    ]

    # ---------------------------------------------------------
    # Matice X'X
    #
    # [ dt*dt   dt*dg ]
    # [ dt*dg   dg*dg ]
    # ---------------------------------------------------------

    s_tt = sum(
        x * x
        for x in dt
    )

    s_gg = sum(
        x * x
        for x in dg
    )

    s_tg = sum(
        x * g
        for x, g in zip(dt, dg)
    )

    s_ty = sum(
        x * y
        for x, y in zip(dt, dy)
    )

    s_gy = sum(
        g * y
        for g, y in zip(dg, dy)
    )

    determinant = (
        s_tt * s_gg
        - s_tg * s_tg
    )

    if abs(determinant) < 1e-12:
        return None

    # ---------------------------------------------------------
    # Řešení normálních rovnic
    # ---------------------------------------------------------

    time_coefficient = (
        s_ty * s_gg
        - s_gy * s_tg
    ) / determinant

    grade_coefficient = (
        s_gy * s_tt
        - s_ty * s_tg
    ) / determinant

    intercept = (
        mean_hr
        - time_coefficient * mean_time
        - grade_coefficient * mean_grade
    )

    # ---------------------------------------------------------
    # R²
    # ---------------------------------------------------------

    predictions = [
        intercept
        + time_coefficient * t
        + grade_coefficient * g
        for t, g in zip(times, grades)
    ]

    ss_res = sum(
        (hr - prediction) ** 2
        for hr, prediction
        in zip(heart_rates, predictions)
    )

    ss_tot = sum(
        (hr - mean_hr) ** 2
        for hr in heart_rates
    )

    if ss_tot > 0:
        r_squared = (
            1.0
            - ss_res / ss_tot
        )
    else:
        r_squared = 0.0

    return {
        "intercept": intercept,
        "time_coefficient": time_coefficient,
        "grade_coefficient": grade_coefficient,
        "r_squared": r_squared,
        "count": n,
    }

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
    # Rozdělení hlavní části na skutečná časová okna.
    #
    # Jedno okno = 120 sekund.
    # Nerozdělujeme podle počtu trackpointů, protože
    # vzorkovací frekvence nemusí být vždy přesně 1 Hz.
    # ---------------------------------------------------------

    window_seconds = 120

    windows = []

    start_time = valid[0].time
    end_time = valid[-1].time

    current_start = start_time

    while current_start < end_time:

        current_end = (
            current_start
            + timedelta(seconds=window_seconds)
        )

        window = [
            p
            for p in valid
            if current_start <= p.time < current_end
        ]

        if len(window) >= 60:

            avg_hr = (
                sum(p.heart_rate for p in window)
                / len(window)
            )

            avg_speed = (
                sum(p.speed for p in window)
                / len(window)
            )

            if avg_speed > 0:

                # -------------------------------------------------
                # Nadmořská výška v okně
                # -------------------------------------------------

                grade, altitude_delta = (
                    _calculate_terrain_factor(window)
                )

                # -------------------------------------------------
                # Klasifikace terénu
                # -------------------------------------------------

                if grade is None:
                    terrain = "UNKNOWN"

                elif grade > 0.5:
                    terrain = "UPHILL"

                elif grade < -0.5:
                    terrain = "DOWNHILL"

                else:
                    terrain = "FLAT"

                # -------------------------------------------------
                # Základní hodnoty okna.
                #
                # adjusted_hr se zatím nastaví na naměřenou TF.
                # Skutečná korekce terénu přijde až po regresi.
                # -------------------------------------------------

                adjusted_hr = avg_hr

                windows.append(
                    {
                        "start": current_start,
                        "end": current_end,
                        "hr": avg_hr,
                        "adjusted_hr": adjusted_hr,
                        "speed": avg_speed,
                        "ratio": avg_hr / avg_speed,
                        "adjusted_ratio": (
                            adjusted_hr / avg_speed
                        ),
                        "altitude_delta": altitude_delta,
                        "grade": grade,
                        "terrain": terrain,
                    }
                )

        current_start = current_end
    

    # Potřebujeme dostatek oken
    if len(windows) < 6:
        return None
    
    # ---------------------------------------------------------
    # Diagnostika terénu
    # ---------------------------------------------------------

    print()
    print("TERRAIN WINDOW DIAGNOSTICS")

    print()
    print("TERRAIN CORRECTED HR")


    print(
        "Window   HR      Speed    Δalt     Grade    Terrain"
    )

    for i, window in enumerate(windows):

        altitude_delta = window["altitude_delta"]
        grade = window["grade"]

        altitude_text = (
            f"{altitude_delta:+6.1f} m"
            if altitude_delta is not None
            else "     -"
        )

        grade_text = (
            f"{grade:+6.2f} %"
            if grade is not None
            else "     -"
        )

        print(
            f"{i + 1:3d}     "
            f"{window['hr']:6.1f}  "
            f"{window['speed']:6.3f}  "
            f"{altitude_text}  "
            f"{grade_text}  "
            f"{window['terrain']}"
        )
    # ---------------------------------------------------------
    # Kontrola stability rychlosti.
    #
    # Nepoužíváme min/max, protože jednotlivý artefakt
    # by mohl celý výpočet znehodnotit.
    #
    # Porovnáváme medián rychlosti v jednotlivých oknech.
    # ---------------------------------------------------------

    # ---------------------------------------------------------
    # Kontrolní výpočet bez prvních 10 minut.
    #
    # Jedno okno = 2 minuty -> prvních 5 oken = 10 minut.
    # Tento výpočet je pouze diagnostický.
    # ---------------------------------------------------------

    if len(windows) > 10:
        diagnostic_windows = windows[5:]

        diagnostic_midpoint = len(diagnostic_windows) // 2

        diagnostic_first = diagnostic_windows[
            :diagnostic_midpoint
        ]

        diagnostic_second = diagnostic_windows[
            diagnostic_midpoint:
        ]

        if diagnostic_first and diagnostic_second:

            diagnostic_first_ratio = (
                sum(
                    w["ratio"]
                    for w in diagnostic_first
                )
                / len(diagnostic_first)
            )

            diagnostic_second_ratio = (
                sum(
                    w["ratio"]
                    for w in diagnostic_second
                )
                / len(diagnostic_second)
            )

            diagnostic_drift = (
                (
                    diagnostic_second_ratio
                    - diagnostic_first_ratio
                )
                / diagnostic_first_ratio
            ) * 100.0

            diagnostic_first_hr = (
                sum(
                    w["hr"]
                    for w in diagnostic_first
                )
                / len(diagnostic_first)
            )

            diagnostic_second_hr = (
                sum(
                    w["hr"]
                    for w in diagnostic_second
                )
                / len(diagnostic_second)
            )

            diagnostic_first_speed = (
                sum(
                    w["speed"]
                    for w in diagnostic_first
                )
                / len(diagnostic_first)
            )

            diagnostic_second_speed = (
                sum(
                    w["speed"]
                    for w in diagnostic_second
                )
                / len(diagnostic_second)
            )

            print()
            print(
                "DRIFT WITHOUT FIRST 10 MINUTES"
            )

            print(
                f"First half:  "
                f"HR={diagnostic_first_hr:.1f} bpm  "
                f"Speed={diagnostic_first_speed:.3f} m/s  "
                f"Ratio={diagnostic_first_ratio:.3f}"
            )

            print(
                f"Second half: "
                f"HR={diagnostic_second_hr:.1f} bpm  "
                f"Speed={diagnostic_second_speed:.3f} m/s  "
                f"Ratio={diagnostic_second_ratio:.3f}"
            )

            print(
                f"HR change:    "
                f"{diagnostic_second_hr - diagnostic_first_hr:+.1f} bpm"
            )

            print(
                f"Speed change: "
                f"{diagnostic_second_speed - diagnostic_first_speed:+.3f} m/s"
            )

            print(
                f"Diagnostic drift: "
                f"{diagnostic_drift:.2f} %"
            )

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
    # Terénní diagnostika
    #
    # Zjistíme průměrný sklon a průměrnou rychlost
    # v jednotlivých typech terénu.
    # ---------------------------------------------------------

    terrain_stats = {
        "UPHILL": [],
        "DOWNHILL": [],
        "FLAT": [],
    }

    for w in windows:

        terrain = w["terrain"]

        if terrain in terrain_stats:
            terrain_stats[terrain].append(w)

    print()
    print("TERRAIN EFFECT DIAGNOSTICS")

    for terrain, terrain_windows in terrain_stats.items():

        if not terrain_windows:
            continue

        terrain_hr = (
            sum(w["hr"] for w in terrain_windows)
            / len(terrain_windows)
        )

        terrain_speed = (
            sum(w["speed"] for w in terrain_windows)
            / len(terrain_windows)
        )

        terrain_grade_values = [
            w["grade"]
            for w in terrain_windows
            if w["grade"] is not None
        ]

        if terrain_grade_values:

            terrain_grade = (
                sum(terrain_grade_values)
                / len(terrain_grade_values)
            )

        else:

            terrain_grade = None

        grade_text = (
            f"{terrain_grade:+.2f} %"
            if terrain_grade is not None
            else "-"
        )

        print(
            f"{terrain:10s} "
            f"n={len(terrain_windows):2d}  "
            f"HR={terrain_hr:.1f} bpm  "
            f"Speed={terrain_speed:.3f} m/s  "
            f"Grade={grade_text}"
        )

  
    # ---------------------------------------------------------
    # Regrese TF podle času a sklonu
    # ---------------------------------------------------------

    # ---------------------------------------------------------
    # Výchozí stav výsledků terénní regrese
    # ---------------------------------------------------------

    workout.drift_terrain_time_coefficient = None
    workout.drift_terrain_grade_coefficient = None
    workout.drift_terrain_r2 = None

    regression = _calculate_time_terrain_regression(
        windows
    )

    if regression is not None:

        # ---------------------------------------------------------
        # Uložení výsledků regrese do Workout
        # ---------------------------------------------------------

        workout.drift_terrain_time_coefficient = (
            regression["time_coefficient"]
        )

        workout.drift_terrain_grade_coefficient = (
            regression["grade_coefficient"]
        )

        workout.drift_terrain_r2 = (
            regression["r_squared"]
        )


        print()
        print(
            "TERRAIN + TIME REGRESSION"
        )

        print(
            f"Windows: "
            f"{regression['count']}"
        )

        print(
            f"Time coefficient: "
            f"{regression['time_coefficient']:+.3f} "
            f"bpm/window"
        )

        print(
            f"Grade coefficient: "
            f"{regression['grade_coefficient']:+.3f} "
            f"bpm/%"
        )

        print(
            f"Regression intercept: "
            f"{regression['intercept']:.2f} bpm"
        )

        print(
            f"Regression R²: "
            f"{regression['r_squared']:.3f}"
        )

        # -----------------------------------------------------
        # Terénně korigovaná TF
        #
        # Z modelu odstraníme vliv aktuálního sklonu.
        #
        # HR_model = intercept
        #          + time_coefficient * time
        #          + grade_coefficient * grade
        #
        # Korigovaná TF odpovídá HR při nulovém sklonu
        # ve stejném časovém okamžiku.
        # -----------------------------------------------------

        for time_index, w in enumerate(windows):

            if w["grade"] is None:
                continue

            # -----------------------------------------------------
            # Terénně korigovaná TF
            #
            # Z naměřené TF odstraníme pouze vliv sklonu.
            #
            # HR_model =
            #     intercept
            #     + time_coefficient * time_index
            #     + grade_coefficient * grade
            #
            # Korekce:
            #
            # adjusted_hr =
            #     measured_hr
            #     - grade_coefficient * grade
            #
            # Tím zachováme skutečný časový vývoj TF
            # a pouze odstraníme vliv stoupání/klesání.
            # -----------------------------------------------------

            adjusted_hr = (
                w["hr"]
                - regression["grade_coefficient"]
                * w["grade"]
            )

            w["adjusted_hr"] = adjusted_hr

            w["adjusted_ratio"] = (
                adjusted_hr
                / w["speed"]
            )

        print()
        print("TERRAIN CORRECTED HR TIME COURSE")

        print(
            "Window   HR      Adj HR    Grade"
        )

        for i, w in enumerate(windows):

            grade = w["grade"]

            grade_text = (
                f"{grade:+.2f}%"
                if grade is not None
                else "-"
            )

            print(
                f"{i + 1:3d}     "
                f"{w['hr']:6.1f}  "
                f"{w['adjusted_hr']:7.1f}  "
                f"{grade_text:>7s}"
            )       
   
    # ---------------------------------------------------------
    # První a druhá polovina.
    # ---------------------------------------------------------

    midpoint = len(windows) // 2

    first_half = windows[:midpoint]
    second_half = windows[midpoint:]

    if not first_half or not second_half:
        return None

    first_hr = (
        sum(w["hr"] for w in first_half)
        / len(first_half)
    )

    second_hr = (
        sum(w["hr"] for w in second_half)
        / len(second_half)
    )

    first_adjusted_hr = (
        sum(w["adjusted_hr"] for w in first_half)
        / len(first_half)
    )

    second_adjusted_hr = (
        sum(w["adjusted_hr"] for w in second_half)
        / len(second_half)
    )

    first_speed = (
        sum(w["speed"] for w in first_half)
        / len(first_half)
    )

    second_speed = (
        sum(w["speed"] for w in second_half)
        / len(second_half)
    )

    # ---------------------------------------------------------
    # Terén – první vs. druhá polovina
    # ---------------------------------------------------------

    first_uphill = sum(
        1
        for w in first_half
        if w["terrain"] == "UPHILL"
    )

    first_downhill = sum(
        1
        for w in first_half
        if w["terrain"] == "DOWNHILL"
    )

    first_flat = sum(
        1
        for w in first_half
        if w["terrain"] == "FLAT"
    )

    second_uphill = sum(
        1
        for w in second_half
        if w["terrain"] == "UPHILL"
    )

    second_downhill = sum(
        1
        for w in second_half
        if w["terrain"] == "DOWNHILL"
    )

    second_flat = sum(
        1
        for w in second_half
        if w["terrain"] == "FLAT"
    )

    print()
    print("TERRAIN SUMMARY")

    print(
        "First half: "
        f"uphill={first_uphill}, "
        f"downhill={first_downhill}, "
        f"flat={first_flat}"
    )

    print(
        "Second half: "
        f"uphill={second_uphill}, "
        f"downhill={second_downhill}, "
        f"flat={second_flat}"
    )

    first_ratio = first_hr / first_speed
    second_ratio = second_hr / second_speed

    # ---------------------------------------------------------
    # Poměr TF / rychlost po korekci terénu
    # ---------------------------------------------------------

    first_adjusted_ratio = (
        first_adjusted_hr / first_speed
    )

    second_adjusted_ratio = (
        second_adjusted_hr / second_speed
    )

    # ---------------------------------------------------------
    # Diagnostika aerobního driftu
    # ---------------------------------------------------------

    

    print()
    print("AEROBIC DRIFT DIAGNOSTICS")
    print(
        "Windows:",
        len(windows),
        "| First:",
        len(first_half),
        "| Second:",
        len(second_half)
    )

    print(
        f"First half:  "
        f"HR={first_hr:.1f} bpm  "
        f"Speed={first_speed:.3f} m/s  "
        f"Ratio={first_ratio:.3f}"
    )

    print(
        f"Second half: "
        f"HR={second_hr:.1f} bpm  "
        f"Speed={second_speed:.3f} m/s  "
        f"Ratio={second_ratio:.3f}"
    )

    print(
        f"HR change:    "
        f"{second_hr - first_hr:+.1f} bpm"
    )

    print(
        f"Speed change: "
        f"{second_speed - first_speed:+.3f} m/s"
    )

    print(
        f"Terrain corrected HR: "
        f"{first_adjusted_hr:.1f} -> "
        f"{second_adjusted_hr:.1f} bpm"
    )

    adjusted_hr_change = (
        second_adjusted_hr
        - first_adjusted_hr
    )

    print(
        f"Corrected HR change: "
        f"{adjusted_hr_change:+.1f} bpm"
    )

    print(
        f"Corrected ratio: "
        f"{first_adjusted_ratio:.3f} -> "
        f"{second_adjusted_ratio:.3f}"
    )

    # ---------------------------------------------------------
    # Kontrola změny rychlosti mezi první a druhou polovinou.
    #
    # Pokud se rychlost výrazně změnila, nelze změnu poměru
    # TF / rychlost interpretovat jako čistý aerobní drift.
    # ---------------------------------------------------------

    speed_change = (
        (second_speed - first_speed)
        / first_speed
    ) * 100.0

    if abs(speed_change) > 5.0:

        print(
            f"DRIFT NOT RELIABLE: "
            f"speed changed by {speed_change:+.2f} %"
        )

        return None


    if first_ratio <= 0:
        return None

    if first_adjusted_ratio <= 0:
        return None

    # ---------------------------------------------------------
    # Původní drift
    # ---------------------------------------------------------

    drift = (
        (second_ratio - first_ratio)
        / first_ratio
    ) * 100.0

    # ---------------------------------------------------------
    # Drift po korekci terénu
    # ---------------------------------------------------------

    corrected_drift = (
        (
            second_adjusted_ratio
            - first_adjusted_ratio
        )
        / first_adjusted_ratio
    ) * 100.0

    # ---------------------------------------------------------
    # Uložíme oba výsledky do Workout
    # ---------------------------------------------------------

    workout.drift = drift
    workout.drift_terrain_corrected = corrected_drift

    # R² uložíme pouze pokud byla regrese skutečně provedena.
    # Pokud není k dispozici, zůstane None.
    if regression is not None:
        workout.drift_terrain_r2 = regression["r_squared"]

        workout.drift_terrain_time_coefficient = (
            regression["time_coefficient"]
        )

        workout.drift_terrain_grade_coefficient = (
            regression["grade_coefficient"]
        )

    print(
        f"Corrected drift: "
        f"{corrected_drift:+.2f} %"
    )

    return drift