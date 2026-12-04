"""Board representation and move generation for Rush Hour (6x6).

A board is a 36-character string, read row by row. '.' is an empty cell,
'A' is the red car (always horizontal, exits on the right edge), and every
other letter is one vehicle (length 2 = car, length 3 = truck).
"""

SIZE = 6
EMPTY = '.'
RED = 'A'
EXIT_COL = SIZE - 1


def parse_board(text):
    """Turn 6 lines of 6 characters into a 36-character state string."""
    rows = [line.strip() for line in text.strip().splitlines() if line.strip()]
    if len(rows) != SIZE or any(len(r) != SIZE for r in rows):
        raise ValueError("board must be 6 rows of 6 characters")
    state = ''.join(rows)
    validate_board(state)
    return state


def format_board(state):
    return '\n'.join(state[r * SIZE:(r + 1) * SIZE] for r in range(SIZE))


def find_vehicles(state):
    """List every vehicle as (letter, horizontal, row, col, length).

    (row, col) is the top-left cell of the vehicle. Uses plain lists
    indexed by letter instead of a dict.
    """
    first = [-1] * 26
    count = [0] * 26
    for i in range(len(state)):
        ch = state[i]
        if ch != EMPTY:
            k = ord(ch) - 65
            if first[k] == -1:
                first[k] = i
            count[k] += 1
    vehicles = []
    for k in range(26):
        if count[k] > 0:
            i = first[k]
            r, c = i // SIZE, i % SIZE
            horizontal = c + 1 < SIZE and state[i + 1] == chr(65 + k)
            vehicles.append((chr(65 + k), horizontal, r, c, count[k]))
    return vehicles


def validate_board(state):
    """Raise ValueError unless the board is a legal Rush Hour layout."""
    if len(state) != SIZE * SIZE:
        raise ValueError("state must have 36 characters")
    if RED not in state:
        raise ValueError("board has no red car 'A'")
    for letter, horizontal, r, c, length in find_vehicles(state):
        if length < 2 or length > 3:
            raise ValueError("vehicle %s has length %d (must be 2 or 3)" % (letter, length))
        for i in range(length):
            rr = r + (0 if horizontal else i)
            cc = c + (i if horizontal else 0)
            if rr >= SIZE or cc >= SIZE or state[rr * SIZE + cc] != letter:
                raise ValueError("vehicle %s is not a straight line" % letter)
        if letter == RED and not horizontal:
            raise ValueError("red car must be horizontal")


def _slide(state, r, c, length, horizontal, step):
    """Return the state after moving one vehicle one cell (step = -1 or +1)."""
    cells = list(state)
    letter = state[r * SIZE + c]
    dr, dc = (0, 1) if horizontal else (1, 0)
    for i in range(length):
        cells[(r + dr * i) * SIZE + (c + dc * i)] = EMPTY
    mr, mc = (0, step) if horizontal else (step, 0)
    for i in range(length):
        cells[(r + dr * i + mr) * SIZE + (c + dc * i + mc)] = letter
    return ''.join(cells)


def neighbors(state):
    """All legal one-cell moves from this state: list of (new_state, (letter, dir)).

    dir is one of 'L', 'R', 'U', 'D'. Each move slides one vehicle one cell.
    """
    result = []
    for letter, horizontal, r, c, length in find_vehicles(state):
        if horizontal:
            if c > 0 and state[r * SIZE + c - 1] == EMPTY:
                result.append((_slide(state, r, c, length, True, -1), (letter, 'L')))
            if c + length < SIZE and state[r * SIZE + c + length] == EMPTY:
                result.append((_slide(state, r, c, length, True, 1), (letter, 'R')))
        else:
            if r > 0 and state[(r - 1) * SIZE + c] == EMPTY:
                result.append((_slide(state, r, c, length, False, -1), (letter, 'U')))
            if r + length < SIZE and state[(r + length) * SIZE + c] == EMPTY:
                result.append((_slide(state, r, c, length, False, 1), (letter, 'D')))
    return result


def is_solved(state):
    """The puzzle is solved when the red car touches the right edge."""
    return state.rfind(RED) % SIZE == EXIT_COL


def heuristic(state):
    """Lower bound on moves left: red's distance to the exit plus one move
    for each distinct vehicle sitting in red's way (admissible for A*)."""
    last = state.rfind(RED)
    row, col = last // SIZE, last % SIZE
    blockers = 0
    seen = []
    for cc in range(col + 1, SIZE):
        ch = state[row * SIZE + cc]
        if ch != EMPTY and ch not in seen:
            seen.append(ch)
            blockers += 1
    return (EXIT_COL - col) + blockers
