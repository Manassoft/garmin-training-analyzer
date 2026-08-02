import tkinter as tk
from tkinter import filedialog
from parser.tcx_parser import TcxParser


class MainWindow:

    def __init__(self):

        self.root = tk.Tk()

        self.root.title("Garmin Training Analyzer")

        self.root.geometry("900x600")

        self.label = tk.Label(
            self.root,
            text="Vyber TCX nebo FIT soubor",
            font=("Arial", 14)
        )

        self.label.pack(pady=20)

        self.button = tk.Button(
            self.root,
            text="Otevřít trénink",
            command=self.open_file,
            width=25,
            height=2
        )

        self.button.pack()

    def open_file(self):

        filename = filedialog.askopenfilename(
            filetypes=[
                ("Garmin files", "*.tcx *.fit")
            ]
        )

        if not filename:
            return

        parser = TcxParser()

        points = parser.parse(filename)

        self.label.config(
            text=f"Načteno {len(points)} bodů"
        )

    def run(self):
        self.root.mainloop()
