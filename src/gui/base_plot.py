from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class BasePlot:

    def __init__(self, parent):

        self.figure = Figure(figsize=(6, 4), dpi=100)

        self.axes = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(
            self.figure,
            master=parent
        )

        self.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        self._create_overlay()

    
    def _create_overlay(self):

        self.info = self.axes.text(
            0.02,
            0.98,
            "",
            transform=self.axes.transAxes,
            ha="left",
            va="top",
            fontsize=9,
            bbox=dict(
                facecolor="white",
                edgecolor="gray",
                alpha=0.75
            )
        )


    def select_kilometer(self, km):

        self.selected_km = km

        point = self._find_point(km)

        self._set_current_point(point)


    def _find_point(self, km):
        raise NotImplementedError
    
    def _point_value(self, point):
        raise NotImplementedError
    
    def _set_current_point(self, point):

        self.cursor_line.set_xdata(
            [point.distance / 1000]
        )

        self.current_point.set_data(
            [point.distance / 1000],
            [self._point_value(point)]
        )

        self.info.set_text(
            self._format_info(point)
        )

        self.canvas.draw_idle()
