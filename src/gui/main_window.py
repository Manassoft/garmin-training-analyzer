import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox

from parser.tcx_parser import TcxParser
from analysis.workout_summary import create_summary
from analysis.splits import calculate_splits


class MainWindow:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("Garmin Training Analyzer")
        self.root.geometry("1100x700")

        self.workout = None

        self._create_widgets()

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
            width=35,
            height=30,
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
        # Pravý panel
        # -----------------------------------

        right = tk.Frame(main)

        right.pack(
            side="left",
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
            right,
            columns=columns,
            show="headings"
        )

        self.split_table.heading("km", text="km")
        self.split_table.heading("time", text="čas")
        self.split_table.heading("pace", text="tempo")
        self.split_table.heading("hr", text="TF")
        self.split_table.heading("cad", text="kadence")
        self.split_table.heading("up", text="↑")
        self.split_table.heading("down", text="↓")

        self.split_table.column("km", width=60, anchor="center")
        self.split_table.column("time", width=100, anchor="center")
        self.split_table.column("pace", width=90, anchor="center")
        self.split_table.column("hr", width=70, anchor="center")
        self.split_table.column("cad", width=80, anchor="center")
        self.split_table.column("up", width=70, anchor="center")
        self.split_table.column("down", width=70, anchor="center")

        scrollbar = ttk.Scrollbar(
            right,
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

            create_summary(self.workout)

            calculate_splits(self.workout)

            self.filename_label.config(
                text=filename
            )

            self.show_summary()

            self.show_splits()

        except Exception as exc:

            messagebox.showerror(
                "Chyba",
                str(exc)
            )

    # ---------------------------------------------------------
    def show_summary(self):

        summary = self.workout.summary

        self.summary_text.config(state="normal")
        self.summary_text.delete("1.0", tk.END)

        pace = "--:--"

        if summary.average_pace is not None:
            total = int(round(summary.average_pace))
            minutes = total // 60
            seconds = total % 60
            pace = f"{minutes}:{seconds:02d} min/km"

            avg_speed = (
                f"{summary.average_speed:.2f}"
                if summary.average_speed is not None
                else "-"
            )

            avg_hr = summary.average_hr if summary.average_hr is not None else "-"
            max_hr = summary.max_hr if summary.max_hr is not None else "-"

            avg_cad = (
                f"{summary.average_cadence:.1f}"
                if summary.average_cadence is not None
                else "-"
            )

            min_alt = (
                f"{summary.min_altitude:.1f}"
                if summary.min_altitude is not None
                else "-"
            )

            max_alt = (
                f"{summary.max_altitude:.1f}"
                if summary.max_altitude is not None
                else "-"
            )

        text = (
            f"Vzdálenost : {summary.distance_km:.2f} km\n"
            f"Doba       : {summary.duration_hours:.2f} h\n"
            f"Tempo      : {pace}\n"
            f"Rychlost   : {avg_speed} km/h\n\n"
            f"TF průměr  : {avg_hr}\n"
            f"TF max     : {max_hr}\n\n"
            f"Kadence    : {avg_cad}\n\n"
            f"Stoupání   : {summary.ascent:.0f} m\n"
            f"Klesání    : {summary.descent:.0f} m\n\n"
            f"Min výška  : {min_alt} m\n"
            f"Max výška  : {max_alt} m"
        )

        self.summary_text.insert("1.0", text)
        self.summary_text.config(state="disabled")
    

    # ---------------------------------------------------------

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
                  split.avg_cadence if split.avg_cadence is not None else "",
                 round(split.ascent),
                 round(split.descent),
                ),
            )

    # ---------------------------------------------------------

    def run(self):
        self.root.mainloop()