from dataclasses import dataclass


@dataclass(slots=True)
class TrainingPhase:
    """
    Jedna fáze tréninku.

    start_index a end_index označují rozsah trackpointů.
    """

    name: str
    start_index: int
    end_index: int

    @property
    def point_count(self) -> int:
        return self.end_index - self.start_index + 1