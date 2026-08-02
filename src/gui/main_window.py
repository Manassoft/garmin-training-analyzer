import tkinter as tk
from tkinter import filedialog

from parser.tcx_parser import TcxParser
from analysis.workout_summary import create_summary


class MainWindow:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("Garmin Training Analyzer")
        self.root.geometry("900x600")

        self.label = tk.Label(
            self.root,
            text="Vyber TCX nebo FIT soubor",
            font=("Courier New", 12),
            justify="left",
            anchor="w"
        )

        self.label.pack(padx=20, pady=20, anchor="w")

        self.button = tk.Button(
            self.root,
            text="Otevřít trénink",
            command=self.open_file,
            width=25,
            height=2
        )

        self.button.pack(pady=10)

    def open_file(self):

        filename = filedialog.askopenfilename(
            filetypes=[
                ("Garmin files", "*.tcx *.fit")
            ]
        )

        if not filename:
            return

        parser = TcxParser()
        workout = parser.parse(filename)

        summary = create_summary(workout)

        text = (
            f"Soubor:\n{filename}\n\n"
            f"Začátek: {summary.start_time}\n"
            f"Doba: {summary.duration}\n"
            f"Vzdálenost: {summary.distance_km:.2f} km\n"
            f"Body: {summary.point_count}\n"
            f"Průměrná TF: {summary.avg_hr} bpm\n"
            f"Maximální TF: {summary.max_hr} bpm"
        )

        self.label.config(text=text)

    def run(self):
        self.root.mainloop()