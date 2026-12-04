"""Tkinter UI for the Rush Hour solver. Run:  python3 ui.py

Pick a puzzle, press Solve, then Step through the solution or press Play.
It works as soon as solver.bfs() is finished. Needs no extra libraries.
"""

import tkinter as tk

from board import SIZE, find_vehicles, is_solved
from puzzles import load_puzzles
from solver import solve

CELL = 80
PALETTE = ["#4f8ef7", "#f7b84f", "#5cc48a", "#b07ce8", "#f27ca1", "#4fc3d9",
           "#c9a66b", "#8d99ae", "#e08a4f", "#7fbf4f", "#d96a6a", "#6a8fd9"]


def color_for(letter):
    if letter == 'A':
        return "#e63946"
    return PALETTE[(ord(letter) - ord('B')) % len(PALETTE)]


class App:
    def __init__(self, root):
        self.root = root
        root.title("Rush Hour Solver")
        self.puzzles = load_puzzles()
        self.start = self.puzzles[0][1]
        self.state = self.start
        self.solution = None      # list of states from the BFS result
        self.index = 0
        self.playing = False

        top = tk.Frame(root)
        top.pack(padx=8, pady=8)
        self.choice = tk.StringVar(value=self.puzzles[0][0])
        names = [n for n, _ in self.puzzles]
        tk.OptionMenu(top, self.choice, *names, command=self.on_pick).pack(side="left")
        tk.Button(top, text="Solve (BFS)", command=self.on_solve).pack(side="left", padx=4)
        tk.Button(top, text="Step", command=self.on_step).pack(side="left")
        self.play_btn = tk.Button(top, text="Play", command=self.on_play)
        self.play_btn.pack(side="left", padx=4)
        tk.Button(top, text="Reset", command=self.on_reset).pack(side="left")

        self.canvas = tk.Canvas(root, width=SIZE * CELL, height=SIZE * CELL,
                                bg="#f1f1f1", highlightthickness=0)
        self.canvas.pack(padx=8)
        self.status = tk.Label(root, text="Pick a puzzle and press Solve.",
                               justify="left", anchor="w")
        self.status.pack(fill="x", padx=8, pady=8)
        self.draw()

    # ---- drawing -------------------------------------------------------
    def draw(self):
        c = self.canvas
        c.delete("all")
        for i in range(SIZE + 1):
            c.create_line(i * CELL, 0, i * CELL, SIZE * CELL, fill="#d0d0d0")
            c.create_line(0, i * CELL, SIZE * CELL, i * CELL, fill="#d0d0d0")
        for letter, horizontal, r, col, length in find_vehicles(self.state):
            w = length if horizontal else 1
            h = 1 if horizontal else length
            c.create_rectangle(col * CELL + 5, r * CELL + 5,
                               (col + w) * CELL - 5, (r + h) * CELL - 5,
                               fill=color_for(letter), outline="#333333", width=2)
            c.create_text((col + w / 2) * CELL, (r + h / 2) * CELL,
                          text=letter, fill="white", font=("Helvetica", 18, "bold"))
        # exit marker on the right edge of the red car's row
        red_row = self.state.rfind('A') // SIZE
        c.create_text(SIZE * CELL - 10, red_row * CELL + CELL / 2, text="EXIT ▶",
                      anchor="e", fill="#e63946", font=("Helvetica", 9, "bold"))

    # ---- button handlers ----------------------------------------------
    def on_pick(self, name):
        for n, state in self.puzzles:
            if n == name:
                self.start = state
        self.on_reset()

    def on_reset(self):
        self.playing = False
        self.play_btn.config(text="Play")
        self.state = self.start
        self.solution = None
        self.index = 0
        self.status.config(text="Pick a puzzle and press Solve.")
        self.draw()

    def on_solve(self):
        self.playing = False
        self.play_btn.config(text="Play")
        self.state = self.start
        result = solve(self.start, "bfs")
        if not result.solved:
            self.solution = None
            self.status.config(text="No solution. Explored %d boards in %.1f ms."
                               % (result.discovered, result.seconds * 1000))
        else:
            self.solution = [s for s, _ in result.path]
            self.index = 0
            self.status.config(
                text="Solved in %d moves.\nBoards discovered: %d   Boards expanded: %d   Time: %.1f ms"
                % (result.moves, result.discovered, result.expanded, result.seconds * 1000))
        self.draw()

    def on_step(self):
        if self.solution is None:
            self.status.config(text="Press Solve first.")
            return
        if self.index < len(self.solution) - 1:
            self.index += 1
            self.state = self.solution[self.index]
            self.draw()
        self.status.config(text="Move %d of %d" % (self.index, len(self.solution) - 1))

    def on_play(self):
        if self.solution is None:
            self.status.config(text="Press Solve first.")
            return
        self.playing = not self.playing
        self.play_btn.config(text="Pause" if self.playing else "Play")
        if self.playing:
            self.tick()

    def tick(self):
        if not self.playing:
            return
        if self.index < len(self.solution) - 1:
            self.on_step()
            self.root.after(400, self.tick)
        else:
            self.playing = False
            self.play_btn.config(text="Play")


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
