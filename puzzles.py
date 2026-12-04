"""Load puzzles from puzzles.txt.

File format: a line "name: <title>" followed by 6 rows of 6 characters.
Lines starting with # and blank lines are ignored.
"""

import os

from board import parse_board

PUZZLE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "puzzles.txt")


def load_puzzles(path=PUZZLE_FILE):
    """Return a list of (name, state) pairs."""
    puzzles = []
    name = None
    rows = []

    def finish():
        if name is not None:
            puzzles.append((name, parse_board('\n'.join(rows))))

    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            if line.lower().startswith("name:"):
                finish()
                name = line[5:].strip()
                rows = []
            else:
                rows.append(line)
    finish()
    return puzzles
