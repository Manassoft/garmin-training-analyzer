from analysis.nearest_point import find_nearest_point
from gui.base_plot import BasePlot


class AltitudePlot(BasePlot):

    def __init__(self, parent, on_point_changed=None):

        super().__init__(parent)

        self.workout = None
        self.x = []
        self.y = []

        self.on_point_changed = on_point_changed

    def draw(self, workout):

        self.workout = workout

        super().draw(workout)

    def _draw(self):

        self._prepare_data()

        self._draw_curve()

    def _prepare_data(self):

        self.x = [
            p.distance / 1000
            for p in self.workout.points
            if p.altitude is not None
        ]

        self.y = [
            p.altitude
            for p in self.workout.points
            if p.altitude is not None
        ]

    def _draw_curve(self):

        self.axes.plot(
            self.x,
            self.y,
            linewidth=1.8,
            label="Výška"
        )

    def _configure_axes(self):

        self.axes.set_title(
            "Nadmořská výška",
            fontsize=12,
            fontweight="bold"
        )

        self.axes.set_xlabel("Vzdálenost [km]")
        self.axes.set_ylabel("Výška [m]")

        self.axes.grid(
            True,
            linestyle="--",
            linewidth=0.5,
            alpha=0.6
        )

        self.axes.margins(x=0.01)

        self.axes.legend(loc="upper right")

    def _find_point(self, km):

        return find_nearest_point(
            self.workout,
            km
        )

    def _point_value(self, point):

        return point.altitude

    def _format_info(self, point):

        return (
            f"Km:       {point.distance / 1000:.2f}\n"
            f"Výška:    {point.altitude:.0f} m"
        )