from dataclasses import dataclass
from typing import Optional


@dataclass(slots=True)
class Thresholds:
    """
    Tréninkové prahy a hranice tepových zón.
    """

    lt1_hr: Optional[int] = None
    lt2_hr: Optional[int] = None

    # metoda určení prahů
    method: Optional[str] = None

    # horní hranice zón
    z1_max: Optional[int] = None
    z2_max: Optional[int] = None
    z3_max: Optional[int] = None
    z4_max: Optional[int] = None

