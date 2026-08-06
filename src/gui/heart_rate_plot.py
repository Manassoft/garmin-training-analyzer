from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from analysis.nearest_point import find_nearest_point


class HeartRatePlot:

    def __init__(self, parent, on_point_changed=None):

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

        self.canvas.mpl_connect(
            "motion_notify_event",
            self.on_mouse_move
        )

        self.workout = None
        self.x = []
        self.y = []

        self.on_point_changed = on_point_changed

        self.selected_km = None



    def draw(self, workout):

        self.workout = workout

        self.axes.clear()

        self.x = [
            p.distance / 1000
            for p in workout.points
            if p.heart_rate is not None
        ]       

        self.y = [
            p.heart_rate
            for p in workout.points
            if p.heart_rate is not None
        ]

        if self.y:
            ymin = max(0, min(self.y) - 5)
            ymax = max(self.y) + 5
            self.axes.set_ylim(ymin, ymax)        

        self.x = [
            p.distance / 1000
            for p in workout.points
            if p.heart_rate is not None
        ]

        self._draw_curve()

        self._draw_average()

        self._draw_maximum()

        self.current_point, = self.axes.plot(
            [],
            [],
            marker="o",
            markersize=8,
            color="orange",
            markeredgecolor="black",
            linestyle=""
        )

        self._configure_axes()

        self.figure.tight_layout()

        self._create_overlay()

        self.cursor_line = self.axes.axvline(
            x=0,
            linewidth=1,
            linestyle="--",
            alpha=0.6
        )

        self.canvas.draw()





    def _draw_curve(self):

        self.axes.plot(
            self.x,
            self.y,
            linewidth=1.8,
            label="TF"
        )

    def _draw_average(self):

        avg_hr = sum(self.y) / len(self.y)

        self.axes.axhline(
            avg_hr,
            linestyle="--",
            linewidth=1,
            alpha=0.8,
            label=f"Průměr: {avg_hr:.0f} bpm"
        )


    def _draw_maximum(self):

        max_hr = max(self.y)
        idx = self.y.index(max_hr)

        self.axes.scatter(
            [self.x[idx]],
            [max_hr],
            color="red",
            s=60,
            edgecolors="black",
            linewidths=0.8,
            zorder=10,
            label="Maximum"
        )

        self.axes.annotate(
            f"{max_hr} bpm",
            (self.x[idx], max_hr),
            xytext=(10, 10),
            textcoords="offset points",
            fontsize=9,
            bbox=dict(
                boxstyle="round,pad=0.3",
                fc="white",
                ec="gray",
                alpha=0.9
            ),
            arrowprops=dict(
                arrowstyle="->",
                lw=0.8
            )
        )

    def _configure_axes(self):

        self.axes.set_title(
            "Tepová frekvence",
            fontsize=12,
            fontweight="bold"
        )

        self.axes.set_xlabel("Vzdálenost [km]")
        self.axes.set_ylabel("TF [bpm]")

        self.axes.grid(
            True,
            linestyle="--",
            linewidth=0.5,
            alpha=0.6
        )

        self.axes.margins(x=0.01)

        self.axes.legend(loc="upper right")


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

        point = find_nearest_point(
            self.workout,
            km
        )

        self._set_current_point(point)


    

    


    def _set_current_point(self, point):

        # svislá čára
        self.cursor_line.set_xdata(
            [point.distance / 1000]
        )

        # oranžový bod
        self.current_point.set_data(
            [point.distance / 1000],
            [point.heart_rate]
        )

        # informační panel
        text = (
            f"Km:       {point.distance/1000:.2f}\n"
            f"TF:       {point.heart_rate} bpm\n"
            f"Výška:    {point.altitude:.0f} m\n"
            f"Kadence:  {point.cadence} rpm\n"
            f"Čas:      {point.time.strftime('%H:%M:%S')}"
        )

        self.info.set_text(text)

        self.canvas.draw_idle()
    


    def on_mouse_move(self, event):

        if event.inaxes != self.axes:
            return

        if event.xdata is None:
            return

        point = find_nearest_point(
            self.workout,
            event.xdata
        )

        self._set_current_point(point)
        
        if self.on_point_changed is not None:
            self.on_point_changed(point)
        