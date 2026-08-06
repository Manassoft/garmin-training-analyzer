import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox

from parser.tcx_parser import TcxParser
from analysis.workout_summary import create_summary
from analysis.splits import calculate_splits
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



class MainWindow:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("Garmin Training Analyzer")
        self.root.geometry("1100x700")

        self.workout = None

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

        self.heart_rate_plot = HeartRatePlot(
            self.graph_frame,
            on_point_changed=self.on_point_changed
        )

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

            pace = calculate_pace(self.workout)

            smooth = moving_average(pace)
                
            print("Původní:")
            for p in pace[:5]:
                print(p)

            print()

            print("Vyhlazené:")
            for p in smooth[:5]:
                print(p)
            
            

            create_summary(self.workout)

            calculate_splits(self.workout)


            self.filename_label.config(
                text=Path(filename).name
            )

            self.show_summary()

            self.show_splits()

            self.heart_rate_plot.draw(self.workout)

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

        self.heart_rate_plot.select_kilometer(km)

    
    def run(self):
        self.root.mainloop()