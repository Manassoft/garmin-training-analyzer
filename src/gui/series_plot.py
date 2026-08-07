from gui.base_plot import BasePlot


class SeriesPlot(BasePlot):

    def __init__(self, parent, title="", ylabel="", on_point_changed=None):

        super().__init__(parent)

        self.title = title
        self.ylabel = ylabel
        self.on_point_changed = on_point_changed

    def draw(self, series):

        self.series = series

        super().draw(series)



    def _draw_curve(self):

        print(len(self.series))

        x = [
            p.distance / 1000
            for p in self.data
            if p.value is not None
        ]

        y = [
            p.value
            for p in self.data
            if p.value is not None
        ]


        self.axes.plot(
            x,
            y,
            linewidth=1.8
        )


    def _configure_axes(self):


        self.axes.set_title(self.title)

        self.axes.set_ylabel(self.ylabel)

        self.axes.grid(
            True,
            linestyle="--",
            linewidth=0.5,
            alpha=0.6
        )

        self.axes.set_xlabel("Kilometry")

        self.axes.legend(
            loc="upper right"
)

    def _draw_average(self):

        print("_draw_average()")

        values = [
            p.value
            for p in self.data
            if p.value is not None
        ]

        if not values:
            return

        average = sum(values) / len(values)

        print("Průměr:", average)

        self.axes.axhline(
            average,
            color="red",
            linestyle="--",
            linewidth=1,
            label=f"Průměr {average:.0f}"
        )


    def _draw(self):

        self._draw_curve()

        self._draw_average()


    def _find_point(self, km):

        target = km * 1000

        return min(
            self.data,
            key=lambda p: abs(p.distance - target)
        )
    
    def _point_value(self, point):

        return point.value
    
    def _format_info(self, point):

        if point.value is None:
            pace = "-"
        else:
            minutes = int(point.value // 60)
            seconds = int(point.value % 60)
            pace = f"{minutes}:{seconds:02d} /km"

        return (
            f"Km:      {point.distance/1000:.2f}\n"
            f"Tempo:   {pace}"
        dr)