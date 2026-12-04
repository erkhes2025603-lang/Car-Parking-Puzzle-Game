"""Tkinter UI for the Rush Hour solver. Run:  python3 ui.py

  Play by hand : click a vehicle, then slide it with the arrow keys.
  Hint         : runs BFS from the current board and shows the best next move.
  Solve (BFS)  : solves the current board; use Step / Play to watch it.
  Run all      : solves every puzzle and prints a comparison table.
  Stats panel  : boards discovered / expanded, time, and (when the solver
                 provides them) hash table size, capacity, load factor and the
                 largest the BFS queue got.
"""

import tkinter as tk

from board import SIZE, find_vehicles, is_solved, neighbors
from puzzles import load_puzzles
from solver import solve

CELL = 80
PALETTE = ["#4f8ef7", "#f7b84f", "#5cc48a", "#b07ce8", "#f27ca1", "#4fc3d9",
           "#c9a66b", "#8d99ae", "#e08a4f", "#7fbf4f", "#d96a6a", "#6a8fd9"]
ARROW_KEYS = {"Left": "L", "Right": "R", "Up": "U", "Down": "D"}
WORDS = {"L": "left", "R": "right", "U": "up", "D": "down"}
GLYPHS = {"L": "◀", "R": "▶", "U": "▲", "D": "▼"}


def color_for(letter):
    if letter == 'A':
        return "#e63946"
    return PALETTE[(ord(letter) - ord('B')) % len(PALETTE)]


def shade(hex_color, factor):
    """Make a color lighter (factor > 1) or darker (factor < 1)."""
    rgb = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(min(255, max(0, int(v * factor))) for v in rgb)


def draw_vehicle(c, letter, horizontal, row, col, length, label, highlight=None):
    """Draw one vehicle as a top-down car (length 2) or truck (length 3).

    Everything is drawn in "local" coordinates as if the vehicle faced right
    (x runs along the vehicle, y across it); pt() maps that onto the canvas,
    swapping x and y for vertical vehicles so they face down.
    """
    L = length * CELL - 10          # vehicle length in pixels
    W = CELL - 10                   # vehicle width in pixels
    x0, y0 = col * CELL + 5, row * CELL + 5
    base = color_for(letter)
    dark, light = shade(base, 0.6), shade(base, 1.2)
    glass, dark_glass = "#cfeaf7", "#7aa6bd"

    def pt(x, y):
        return (x0 + x, y0 + y) if horizontal else (x0 + y, y0 + x)

    def box(x1, y1, x2, y2):
        ax, ay = pt(x1, y1)
        bx, by = pt(x2, y2)
        return min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)

    def rrect(x1, y1, x2, y2, rad, **kw):
        a, b, p, q = box(x1, y1, x2, y2)      # rounded rectangle via a smoothed polygon
        pts = [a + rad, b, p - rad, b, p, b, p, b + rad, p, q - rad, p, q,
               p - rad, q, a + rad, q, a, q, a, q - rad, a, b + rad, a, b]
        c.create_polygon(pts, smooth=True, **kw)

    def oval(x1, y1, x2, y2, **kw):
        c.create_oval(*box(x1, y1, x2, y2), **kw)

    # wheels first, so the body covers the inner half of each wheel
    if length == 2:
        axles = [0.17 * L, 0.72 * L]
    else:
        axles = [0.10 * L, 0.27 * L, 0.80 * L]
    for ax in axles:
        rrect(ax - 11, 0, ax + 11, 12, 3, fill="#262626", outline="")
        rrect(ax - 11, W - 12, ax + 11, W, 3, fill="#262626", outline="")

    # body
    rrect(0, 5, L, W - 5, 14, fill=base, outline=dark, width=2)

    if length == 2:    # car: rear window, roof, windshield
        rrect(0.24 * L, 15, 0.33 * L, W - 15, 4, fill=dark_glass, outline="")
        rrect(0.33 * L, 13, 0.61 * L, W - 13, 7, fill=light, outline=dark, width=1)
        rrect(0.61 * L, 15, 0.75 * L, W - 15, 4, fill=glass, outline=dark_glass)
        label_x = 0.47 * L
    else:              # truck: cargo box in the back, cab at the front
        rrect(0.04 * L, 11, 0.66 * L, W - 11, 6, fill=shade(base, 0.85),
              outline=dark, width=2)
        rrect(0.69 * L, 12, 0.79 * L, W - 12, 5, fill=light, outline=dark, width=1)
        rrect(0.79 * L, 14, 0.91 * L, W - 14, 4, fill=glass, outline=dark_glass)
        label_x = 0.35 * L

    # headlights at the front, taillights at the back
    for y in (10, W - 20):
        oval(L - 15, y, L - 5, y + 10, fill="#fff3b0", outline="#a68a00")
        rrect(3, y, 9, y + 10, 2, fill="#c1121f", outline="")

    # selection / hint highlight ring
    if highlight is not None:
        rrect(-2, 3, L + 2, W - 3, 16, fill="", outline=highlight, width=4)

    tx, ty = pt(label_x, W / 2)
    c.create_text(tx, ty, text=label, fill=shade(base, 0.3), font=("Helvetica", 13, "bold"))


# ---- small helpers (no Tk needed, easy to test) -------------------------
def vehicle_at(state, row, col):
    """Letter of the vehicle covering this cell, or None."""
    for letter, horizontal, r, c, length in find_vehicles(state):
        r_end = r + (0 if horizontal else length - 1)
        c_end = c + (length - 1 if horizontal else 0)
        if r <= row <= r_end and c <= col <= c_end:
            return letter
    return None


def try_move(state, letter, direction):
    """New board after sliding `letter` one cell in `direction`, or None if illegal."""
    for nxt, (mover, d) in neighbors(state):
        if mover == letter and d == direction:
            return nxt
    return None


def describe(move):
    return "%s %s" % (move[0], WORDS[move[1]])


def format_stats(result):
    if result.solved:
        lines = ["Solution length:   %d moves" % result.moves]
    else:
        lines = ["Solution length:   none (unsolvable)"]
    lines.append("Boards discovered: %d" % result.discovered)
    lines.append("Boards expanded:   %d" % result.expanded)
    lines.append("Time:              %.1f ms" % (result.seconds * 1000))
    table = getattr(result, "table", None)
    if table is not None:
        lines.append("Hash table size:   %d" % len(table))
        lines.append("Hash capacity:     %d" % table.capacity)
        lines.append("Load factor:       %.2f" % table.load_factor())
    peak = getattr(result, "peak_frontier", None)
    if peak is not None:
        lines.append("Peak queue length: %d" % peak)
    return "\n".join(lines)


def run_all(puzzles):
    """Solve every puzzle; returns rows of (name, moves, discovered, ms)."""
    rows = []
    for name, state in puzzles:
        r = solve(state, "bfs")
        rows.append((name, r.moves, r.discovered, r.seconds * 1000))
    return rows


def format_table(rows):
    lines = ["%-15s %5s %11s %8s" % ("Puzzle", "Moves", "Discovered", "ms")]
    for name, moves, discovered, ms in rows:
        lines.append("%-15s %5s %11d %8.1f"
                     % (name[:15], "none" if moves is None else moves, discovered, ms))
    return "\n".join(lines)


# ---- the window ---------------------------------------------------------
class App:
    def __init__(self, root):
        self.root = root
        root.title("Rush Hour Solver")
        self.puzzles = load_puzzles()
        self.start = self.puzzles[0][1]
        self.state = self.start
        self.solution = None          # boards from the last Solve
        self.solution_moves = None    # the move that led to each board
        self.index = 0
        self.playing = False
        self.selected = None          # vehicle picked for hand play
        self.hint = None              # (letter, direction) shown by Hint
        self.manual_moves = 0

        main = tk.Frame(root)
        main.pack(padx=10, pady=10)
        left = tk.Frame(main)
        left.pack(side="left")
        right = tk.Frame(main)
        right.pack(side="left", padx=14, anchor="n")

        top = tk.Frame(left)
        top.pack(pady=(0, 6))
        self.choice = tk.StringVar(value=self.puzzles[0][0])
        names = [n for n, _ in self.puzzles]
        tk.OptionMenu(top, self.choice, *names, command=self.on_pick).pack(side="left")
        tk.Button(top, text="Solve (BFS)", command=self.on_solve).pack(side="left", padx=3)
        tk.Button(top, text="Hint", command=self.on_hint).pack(side="left")
        tk.Button(top, text="Step", command=self.on_step).pack(side="left", padx=3)
        self.play_btn = tk.Button(top, text="Play", command=self.on_play)
        self.play_btn.pack(side="left")
        tk.Button(top, text="Reset", command=self.reset_board).pack(side="left", padx=3)

        self.canvas = tk.Canvas(left, width=SIZE * CELL, height=SIZE * CELL,
                                bg="#f1f1f1", highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)
        root.bind("<Key>", self.on_key)

        self.status = tk.Label(left, justify="left", anchor="w",
                               wraplength=SIZE * CELL, text="")
        self.status.pack(fill="x", pady=(8, 0))

        mono = ("Courier", 10)
        tk.Label(right, text="Last solve", font=("Helvetica", 11, "bold")).pack(anchor="w")
        self.stats = tk.Label(right, justify="left", anchor="w", font=mono, width=34,
                              text="Press Solve or Hint.")
        self.stats.pack(anchor="w", pady=(2, 14))
        tk.Label(right, text="All puzzles", font=("Helvetica", 11, "bold")).pack(anchor="w")
        tk.Button(right, text="Run all puzzles", command=self.on_run_all).pack(anchor="w", pady=4)
        self.table_label = tk.Label(right, justify="left", anchor="w", font=mono, text="")
        self.table_label.pack(anchor="w")

        self.reset_board()

    # ---- drawing ---------------------------------------------------------
    def draw(self):
        c = self.canvas
        c.delete("all")
        for i in range(SIZE + 1):
            c.create_line(i * CELL, 0, i * CELL, SIZE * CELL, fill="#d0d0d0")
            c.create_line(0, i * CELL, SIZE * CELL, i * CELL, fill="#d0d0d0")
        for letter, horizontal, r, col, length in find_vehicles(self.state):
            label, highlight = letter, None
            if self.hint is not None and self.hint[0] == letter:
                highlight = "#ffb703"
                label = "%s %s" % (letter, GLYPHS[self.hint[1]])
            elif letter == self.selected:
                highlight = "#111111"
            draw_vehicle(c, letter, horizontal, r, col, length, label, highlight)
        red_row = self.state.rfind('A') // SIZE
        c.create_text(SIZE * CELL - 8, red_row * CELL + 12, text="EXIT ▶", anchor="e",
                      fill="#e63946", font=("Helvetica", 9, "bold"))

    # ---- helpers ---------------------------------------------------------
    def stop_play(self):
        self.playing = False
        self.play_btn.config(text="Play")

    def clear_solution(self):
        self.solution = None
        self.solution_moves = None
        self.index = 0

    def set_status(self, text):
        self.status.config(text=text)

    # ---- puzzle choice / reset ---------------------------------------------
    def on_pick(self, name):
        for n, state in self.puzzles:
            if n == name:
                self.start = state
        self.reset_board()

    def reset_board(self):
        self.stop_play()
        self.clear_solution()
        self.state = self.start
        self.selected = None
        self.hint = None
        self.manual_moves = 0
        self.set_status("Click a vehicle and use the arrow keys to play, or press Hint / Solve.")
        self.draw()

    # ---- playing by hand -------------------------------------------------
    def on_click(self, event):
        self.canvas.focus_set()
        self.selected = vehicle_at(self.state, event.y // CELL, event.x // CELL)
        self.draw()

    def on_key(self, event):
        direction = ARROW_KEYS.get(event.keysym)
        if direction is None or self.selected is None:
            return
        nxt = try_move(self.state, self.selected, direction)
        if nxt is None:
            self.set_status("%s can't move %s." % (self.selected, WORDS[direction]))
            return
        self.stop_play()
        self.clear_solution()
        self.hint = None
        self.state = nxt
        self.manual_moves += 1
        self.draw()
        if is_solved(self.state):
            best = solve(self.start, "bfs").moves
            self.set_status("Solved! You used %d moves. The best possible is %d."
                            % (self.manual_moves, best))
        else:
            self.set_status("Your moves: %d" % self.manual_moves)

    # ---- hint ------------------------------------------------------------
    def on_hint(self):
        if is_solved(self.state):
            self.set_status("Already solved!")
            return
        self.stop_play()
        result = solve(self.state, "bfs")
        self.stats.config(text=format_stats(result))
        if not result.solved:
            self.hint = None
            self.set_status("No solution from this board.")
        else:
            self.hint = result.path[1][1]
            self.selected = None
            self.set_status("Hint: move %s (%d moves left in the best solution)."
                            % (describe(self.hint), result.moves))
        self.draw()

    # ---- solve / step / play ---------------------------------------------
    def on_solve(self):
        self.stop_play()
        self.hint = None
        result = solve(self.state, "bfs")
        self.stats.config(text=format_stats(result))
        if not result.solved:
            self.clear_solution()
            self.set_status("No solution. BFS explored all %d reachable boards."
                            % result.discovered)
        elif result.moves == 0:
            self.clear_solution()
            self.set_status("Already solved (0 moves).")
        else:
            self.solution = [s for s, _ in result.path]
            self.solution_moves = [m for _, m in result.path]
            self.index = 0
            self.set_status("Solved in %d moves. Press Step or Play." % result.moves)
        self.draw()

    def on_step(self):
        if self.solution is None:
            self.set_status("Press Solve first.")
            return
        total = len(self.solution) - 1
        if self.index < total:
            self.index += 1
            self.state = self.solution[self.index]
            self.selected = None
            self.hint = None
            text = "Move %d of %d: %s" % (self.index, total, describe(self.solution_moves[self.index]))
            if self.index == total:
                text += "  (solved!)"
            self.set_status(text)
            self.draw()

    def on_play(self):
        if self.solution is None:
            self.set_status("Press Solve first.")
            return
        self.playing = not self.playing
        self.play_btn.config(text="Pause" if self.playing else "Play")
        if self.playing:
            self.tick()

    def tick(self):
        if not self.playing:
            return
        if self.solution is not None and self.index < len(self.solution) - 1:
            self.on_step()
            self.root.after(400, self.tick)
        else:
            self.stop_play()

    # ---- run all puzzles -------------------------------------------------
    def on_run_all(self):
        self.table_label.config(text=format_table(run_all(self.puzzles)))


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
