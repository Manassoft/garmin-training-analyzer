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

        delta = self._altitude_delta_per_km(point)
        slope = self._slope_per_km(point)

        if delta is None:
            delta_text = "-"
            slope_text = "-"
        else:
            delta_text = f"{delta:+.0f} m"
            slope_text = f"{slope:+.1f} %"

        return (
            f"Km:       {point.distance / 1000:.2f}\n"
            f"Výška:    {point.altitude:.0f} m\n"
            f"Δ výška:  {delta_text}\n"
            f"Sklon:    {slope_text}\n"
            f"Čas:      {point.time.strftime('%H:%M:%S')}"
        )


    def _altitude_delta_per_km(self, point):

        current_km = point.distance / 1000

        if current_km < 1:
            return None

        previous_km = current_km - 1

        previous_point = find_nearest_point(
            self.workout,
            previous_km
        )

        if (
            previous_point.altitude is None
            or point.altitude is None
        ):
            return None

        return point.altitude - previous_point.altitude


    def _slope_per_km(self, point):

        delta = self._altitude_delta_per_km(point)

        if delta is None:
            return None

        return delta / 10