from model.thresholds import Thresholds
from model.workout import Workout


def create_thresholds(
    workout: Workout,
    lt1_hr: int,
    lt2_hr: int,
    method: str = "DFA-a1"
) -> Thresholds:

    if lt1_hr >= lt2_hr:
        raise ValueError(
            "LT1 musí být nižší než LT2."
        )

    # ---------------------------------------------------------
    # hranice zón
    # ---------------------------------------------------------

    z1_max = int(lt1_hr * 0.90)

    middle = lt1_hr + (lt2_hr - lt1_hr) // 2

    thresholds = Thresholds(
        lt1_hr=lt1_hr,
        lt2_hr=lt2_hr,
        method=method,
        z1_max=z1_max,
        z2_max=lt1_hr,
        z3_max=middle,
        z4_max=lt2_hr,
    )

    workout.thresholds = thresholds

    return thresholds