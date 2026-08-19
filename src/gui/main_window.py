import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox

from parser.tcx_parser import TcxParser
from analysis.workout_summary import create_summary
from analysis.splits import calculate_splits
from analysis.aerobic_drift import calculate_aerobic_drift
from pathlib import Path
from utils.formatters import (
    format_duration,
    format_pace,
    format_speed,
    format_hr,
    format_float,
)
from gui.heart_rate_plot import HeartRatePlot
from analysis.pace import calculate_pace
from analysis.smoothing import moving_average
from gui.series_plot import SeriesPlot
from gui.altitude_plot import AltitudePlot
from analysis.thresholds import create_thresholds
from analysis.heart_rate_zones import calculate_heart_rate_zones
from analysis.training_phases import (
    detect_training_phases,
    print_phase_diagnostics,
    segment_phase,
)


class MainWindow:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("Garmin Training Analyzer")
        self.root.geometry("1100x700")

        self.workout = None

        self.current_plot = None

        self.selected_km = None

        self._create_widgets()

        self.last_selected_split = None

    # ---------------------------------------------------------

    def _create_widgets(self):

        # ==========================
        # Horní panel
        # ==========================

        top = tk.Frame(self.root)
        top.pack(fill="x", padx=10, pady=10)

        self.open_button = tk.Button(
            top,
            text="Otevřít TCX",
            width=20,
            command=self.open_file
        )

        self.open_button.pack(side="left")

        self.filename_label = tk.Label(
            top,
            text="Žádný soubor"
        )

        self.filename_label.pack(
            side="left",
            padx=15
        )

        # ==========================
        # Hlavní část
        # ==========================

        main = tk.Frame(self.root)
        main.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # -----------------------------------
        # Levý panel
        # -----------------------------------

        self.summary_frame = tk.LabelFrame(
            main,
            text="Souhrn tréninku",
            width=300
        )

        self.summary_frame.pack(
            side="left",
            fill="y",
            padx=(0, 10)
        )

        self.summary_text = tk.Text(
            self.summary_frame,
            width=43,
            height=20,
            font=("Courier New", 10),
            state="disabled"
        )

        self.summary_text.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        # -----------------------------------
        # Tepové zóny
        # -----------------------------------

        self.zones_frame = tk.LabelFrame(
            self.summary_frame,
            text="Tepové zóny"
        )

        self.zones_frame.pack(
            fill="x",
            padx=5,
            pady=(5, 5)
        )

        self.zones_text = tk.Text(
            self.zones_frame,
            width=43,
            height=7,
            font=("Courier New", 9),
            state="disabled"
        )

        self.zones_text.pack(
            fill="x",
            padx=5,
            pady=5
        )

        # -----------------------------------
        # Pravý panel
        # -----------------------------------

        right = tk.Frame(main)

        right.pack(
            side="left",
            fill="both",
            expand=True
        )

        # ------------graf-------------------

        self.graph_frame = tk.LabelFrame(
            right,
            text="Graf"
        )

        self.graph_frame.pack(
            fill="both",
            expand=True,
            pady=(0, 10)
        )

        selector = tk.Frame(self.graph_frame)
        selector.pack(fill="x", padx=5, pady=5)

        tk.Label(
            selector,
            text="Graf:"
        ).pack(side="left")

        self.graph_type = ttk.Combobox(
            selector,
            state="readonly",
            width=22,
            values=[
            "Tepová frekvence",
            "Tempo",
            "Nadmořská výška"
            ]
        )

        self.plot_container = tk.Frame(
            self.graph_frame
        )

        self.plot_container.pack(
            fill="both",
            expand=True
        )

        self.graph_type.current(0)

        self.graph_type.pack(
            side="left",
            padx=5
        )

        self.graph_type.bind(
            "<<ComboboxSelected>>",
            self.on_graph_changed
        )

        self.heart_rate_plot = HeartRatePlot(
            self.plot_container
        )

        self.series_plot = SeriesPlot(
            self.plot_container,
            title="Tempo",
            ylabel="s/km"
        )

        self.altitude_plot = AltitudePlot(
            self.plot_container
        )


        self.series_plot.canvas.get_tk_widget().pack_forget()
        self.altitude_plot.canvas.get_tk_widget().pack_forget()


        # ------------tabulka-----------------

        table_frame = tk.LabelFrame(
            right,
            text="Kilometrové splity"
        )

        table_frame.pack(
            fill="both",
            expand=True
        )

        columns = (
            "km",
            "time",
            "pace",
            "hr",
            "cad",
            "up",
            "down"
        )

        self.split_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        self.split_table.bind(
            "<<TreeviewSelect>>",
            self.on_split_selected
        )


        self.split_table.heading("km", text="km")
        self.split_table.heading("time", text="čas")
        self.split_table.heading("pace", text="Tempo")
        self.split_table.heading("hr", text="TF")
        self.split_table.heading("cad", text="Kad.")
        self.split_table.heading("up", text="↑ m")
        self.split_table.heading("down", text="↓ m")

        self.split_table.column("km", width=55, anchor="center")
        self.split_table.column("time", width=90, anchor="center")
        self.split_table.column("pace", width=80, anchor="center")
        self.split_table.column("hr", width=70, anchor="e")
        self.split_table.column("cad", width=80, anchor="e")
        self.split_table.column("up", width=70, anchor="e")
        self.split_table.column("down", width=70, anchor="e")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.split_table.yview
        )

        self.split_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.split_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.split_table["displaycolumns"] = (
            "km",
            "time",
            "pace",
            "hr",
            "cad",
            "up",
            "down",
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

    # ---------------------------------------------------------

    def open_file(self):

        filename = filedialog.askopenfilename(
            filetypes=[
                ("Garmin TCX", "*.tcx")
            ]
        )

        if not filename:
            return

        try:

            parser = TcxParser()

            self.workout = parser.parse(filename)

            speed_points = [
                p for p in self.workout.points
                if p.speed is not None
                and p.speed > 0
            ]

            print(
                "SPEED POINTS:",
                len(speed_points),
                "/",
                len(self.workout.points)
            )

            if speed_points:
                print(
                    "FIRST SPEED:",
                    speed_points[0].speed,
                    "m/s"
                )

                print(
                    "LAST SPEED:",
                    speed_points[-1].speed,
                    "m/s"
                )

            detect_training_phases(self.workout)

            print_phase_diagnostics(self.workout)

            for phase in self.workout.phases:

                start = self.workout.points[
                    phase.start_index
                ]

                end = self.workout.points[
                    phase.end_index
                ]

                duration = (
                    end.time - start.time
                ).total_seconds()

                print(
                    phase.name,
                    f"{start.time.strftime('%H:%M:%S')}",
                    "→",
                    f"{end.time.strftime('%H:%M:%S')}",
                    f"({duration / 60:.1f} min)"
                )

            create_thresholds(
                self.workout,
                lt1_hr=154,
                lt2_hr=166,
                method="DFA-a1"
            )

            hr_points = [
                p for p in self.workout.points
                if p.heart_rate is not None
            ]


            zones = calculate_heart_rate_zones(self.workout)

            self.workout.heart_rate_zones = zones

            pace = calculate_pace(self.workout)

            smooth = moving_average(pace)

            create_summary(self.workout)

            calculate_splits(self.workout)

            main_phase = next(
                (
                    phase
                    for phase in self.workout.phases
                    if phase.name == "Hlavní část"
                ),
                None
            )

            if main_phase is not None:

                segments = segment_phase(
                    self.workout,
                main_phase
                )

                print()
                print("MAIN PHASE SEGMENTS")
                print(
                    "Time        HR avg   Speed       Pace"
                )

                for segment in segments:

                    pace = (
                        1000 / segment["speed"]
                        if segment["speed"] > 0
                        else 0
                    )

                    print(
                        f"{segment['start'].strftime('%H:%M')}  "
                        f"{segment['hr']:7.1f}  "
                        f"{segment['speed']:6.2f} m/s  "
                        f"{pace:7.1f} s/km"
                    )

            self.workout.drift = calculate_aerobic_drift(
                self.workout,
                main_phase
            )

            print(
                "AEROBIC DRIFT:",
                self.workout.drift
            )

            print(
                "AEROBIC DRIFT TERRAIN CORRECTED:",
                self.workout.drift_terrain_corrected
            )

            print(
                "AEROBIC DRIFT TERRAIN R²:",
                self.workout.drift_terrain_r2
            )


            self.filename_label.config(
                text=Path(filename).name
            )

            self.show_summary()

            self.show_heart_rate_zones()

            self.show_splits()

            self.heart_rate_plot.draw(self.workout)
            self.series_plot.draw(smooth)
            self.altitude_plot.draw(self.workout)

            self.show_heart_rate_plot()

        except Exception as exc:

            messagebox.showerror(
                "Chyba",
                str(exc)
            )
    # ---------------------------------------------------------

    def show_heart_rate_plot(self):

        self.series_plot.canvas.get_tk_widget().pack_forget()
        self.altitude_plot.canvas.get_tk_widget().pack_forget()

        self.heart_rate_plot.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        self.current_plot = self.heart_rate_plot

        if self.selected_km is not None:
            self.current_plot.select_kilometer(
                self.selected_km
            )


    def show_series_plot(self):

        self.heart_rate_plot.canvas.get_tk_widget().pack_forget()
        self.altitude_plot.canvas.get_tk_widget().pack_forget()

        self.series_plot.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        self.current_plot = self.series_plot

        if self.selected_km is not None:
            self.current_plot.select_kilometer(
                self.selected_km
            )


    def show_altitude_plot(self):

        self.heart_rate_plot.canvas.get_tk_widget().pack_forget()
        self.series_plot.canvas.get_tk_widget().pack_forget()

        self.altitude_plot.canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

        self.current_plot = self.altitude_plot

        if self.selected_km is not None:
            self.current_plot.select_kilometer(
                self.selected_km
            )
    

    def show_summary(self):

        summary = self.workout.summary

        self.summary_text.config(state="normal")
        self.summary_text.delete("1.0", tk.END)

        pace = format_pace(summary.average_pace)

        avg_speed = format_speed(summary.average_speed)

        avg_hr = format_hr(summary.average_hr)
        max_hr = format_hr(summary.max_hr)

        avg_cad = format_float(summary.average_cadence)

        min_alt = format_float(summary.min_altitude)
        max_alt = format_float(summary.max_altitude)

        

        text = (
            f"Vzdálenost : {summary.distance_km:.2f} km\n"
            f"Doba       : {format_duration(summary.duration)}\n"
            f"Tempo      : {pace}\n"
            f"Rychlost   : {avg_speed} km/h\n\n"
            f"TF průměr  : {avg_hr}\n"
            f"TF max     : {max_hr}\n\n"
            f"Kadence    : {avg_cad}\n\n"
            f"Aerobní drift : {self.workout.drift:+.2f} %\n"
            f"Drift po korekci terénu : "
            f"{self.workout.drift_terrain_corrected:+.2f} %\n\n"
            f"Stoupání   : {summary.ascent:.0f} m\n"
            f"Min výška  : {min_alt} m\n"
            f"Max výška  : {max_alt} m"
        )

        self.summary_text.insert("1.0", text)
        self.summary_text.config(state="disabled")
    

    # ---------------------------------------------------------

    def show_heart_rate_zones(self):

        self.zones_text.config(state="normal")
        self.zones_text.delete("1.0", tk.END)

        for zone in self.workout.heart_rate_zones:

            duration = format_duration(zone.duration)

            duration_percent = zone.duration_percent(
                self.workout.summary.duration
            )

            distance_km = zone.distance_km

            if zone.number == 5:
                hr_range = f">= {zone.min_hr}"
            else:
                hr_range = f"{zone.min_hr}-{zone.max_hr}"

            text = (
                f"{zone.name}  "
                f"{hr_range:>9}  "
                f"{duration:>8}  "
                f"{duration_percent:>5.1f} %  "
                f"{distance_km:>5.2f} km\n"
            )

            self.zones_text.insert(
                tk.END,
                text
            )

        self.zones_text.config(state="disabled")


    def show_splits(self):

        for row in self.split_table.get_children():
            self.split_table.delete(row)

        for split in self.workout.splits:

            duration = str(split.duration).split(".")[0]

            self.split_table.insert(
                "",
               "end",
              values=(
                  split.number,
                  duration,
                  split.pace_min_per_km,
                  split.avg_hr if split.avg_hr is not None else "",
                  f"{split.avg_cadence:.1f}" if split.avg_cadence is not None else "",
                 round(split.ascent),
                 round(split.descent),
                ),
            )

    # ---------------------------------------------------------

    def on_point_changed(self, point):

        km = int(point.distance / 1000)

        if km == self.last_selected_split:
            return

        self.last_selected_split = km

        items = self.split_table.get_children()

        if km < len(items):

            self.split_table.selection_set(items[km])

            self.split_table.focus(items[km])

            self.split_table.see(items[km])
    
    
    def on_split_selected(self, event):

        selection = self.split_table.selection()

        if not selection:
            return

        item = selection[0]

        values = self.split_table.item(item)["values"]

        km = float(values[0])

        self.selected_km = km

        if self.current_plot is not None:
            self.current_plot.select_kilometer(km)

    
    def run(self):
        self.root.mainloop()


    def on_graph_changed(self, event):

        graph = self.graph_type.get()

        if graph == "Tepová frekvence":
            self.show_heart_rate_plot()

        elif graph == "Tempo":
            self.show_series_plot()

        elif graph == "Nadmořská výška":
            self.show_altitude_plot()