from analysis.nearest_point import find_nearest_point
from gui.base_plot import BasePlot
from analysis.altitude import ALTITUDE_THRESHOLD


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

        if len(self.x) < 2:
            return

        threshold = ALTITUDE_THRESHOLD

        current_color = None
        current_x = []
        current_y = []

        pending = 0.0

        for i in range(1, len(self.x)):

            x1 = self.x[i - 1]
            x2 = self.x[i]

            y1 = self.y[i - 1]
            y2 = self.y[i]

            diff = y2 - y1

            pending += diff

            if pending >= threshold:
                color = "red"
                pending = 0.0

            elif pending <= -threshold:
                color = "green"
                pending = 0.0

            else:
                color = "gray"

            if color != current_color:

                if current_color is not None:
                    self.axes.plot(
                        current_x,
                        current_y,
                        color=current_color,
                        linewidth=1.8
                    )

                current_color = color
                current_x = [x1]
                current_y = [y1]

            current_x.append(x2)
            current_y.append(y2)

        if current_color is not None:
            self.axes.plot(
                current_x,
                current_y,
                color=current_color,
                linewidth=1.8
            )

        self.axes.plot(
            [],
            [],
            color="red",
            linewidth=1.8,
            label="Stoupání"
        )

        self.axes.plot(
            [],
            [],
            color="green",
            linewidth=1.8,
            label="Klesání"
        )

        self.axes.plot(
            [],
            [],
            color="gray",
            linewidth=1.8,
            label="Rovinka"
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