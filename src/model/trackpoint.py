from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass(slots=True)
class TrackPoint:
    """
    Jeden bod záznamu aktivity (TCX Trackpoint).

    Všechny hodnoty, které nemusí být v souboru přítomny,
    jsou Optional.
    """

    # čas
    time: datetime

    # GPS
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    # metry nad mořem
    altitude: Optional[float] = None

    # vzdálenost od startu [m]
    distance: float = 0.0

    # tepová frekvence
    heart_rate: Optional[int] = None

    # kadence
    cadence: Optional[int] = None

    # rychlost [m/s]
    speed: Optional[float] = None

    # výkon [W]
    power: Optional[int] = None

    @property
    def has_position(self) -> bool:
        """Vrací True pokud je k dispozici GPS pozice."""
        return (
            self.latitude is not None
            and self.longitude is not None
        )

    @property
    def has_hr(self) -> bool:
        """Vrací True pokud je k dispozici tepová frekvence."""
        return self.heart_rate is not None

    @property
    def has_altitude(self) -> bool:
        """Vrací True pokud je k dispozici nadmořská výška."""
        return self.altitude is not None

    def __repr__(self) -> str:
        return (
            f"TrackPoint("
            f"time={self.time}, "
            f"distance={self.distance:.1f} m, "
            f"hr={self.heart_rate}, "
            f"cad={self.cadence})"
        )