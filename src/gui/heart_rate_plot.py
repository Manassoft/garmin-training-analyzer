from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class HeartRatePlot:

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

    def draw(self, workout):

        self.axes.clear()

        x = [
            p.distance / 1000
            for p in workout.points
        ]

        y = [
            p.heart_rate
            for p in workout.points
            if p.heart_rate is not None
        ]

        if y:
            ymin = max(0, min(y) - 5)
            ymax = max(y) + 5
            self.axes.set_ylim(ymin, ymax)        

        x = [
            p.distance / 1000
            for p in workout.points
            if p.heart_rate is not None
        ]

        self.axes.plot(
            x,
            y,
            linewidth=1.8,
            label="TF"
        )

        avg_hr = sum(y) / len(y)

        self.axes.axhline(
            avg_hr,
            linestyle="--",
            linewidth=1,
            alpha=0.8,
            label=f"Průměr: {avg_hr:.0f} bpm"
        )

        max_hr = max(y)
        idx = y.index(max_hr)

        self.axes.scatter(
            [x[idx]],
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
            (x[idx], max_hr),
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

        self.figure.tight_layout()

        self.canvas.draw()

        