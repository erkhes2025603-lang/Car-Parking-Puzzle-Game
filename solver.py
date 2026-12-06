"""Breadth-first search for Rush Hour.

Idea: every board layout (a 36-character string) is a node. neighbors(state)
from board.py gives every board you can reach by sliding one vehicle one cell.
BFS explores boards in order of "number of moves so far", so the first time it
reaches a solved board, that is the fewest-move solution.

How bfs(start) works:
  1. validate_board(start) checks the board is legal.
  2. table = HashTable() maps each seen state -> (parent state, move that got here).
  3. If the start is already solved, return a path of just [(start, None)].
  4. queue = CircularQueue() holds the boards waiting to be checked.
  5. While the queue is not empty: dequeue a board, try every move from it,
     store each new board with its parent, return the path if it is solved,
     otherwise enqueue it.
  6. If the queue runs out, the puzzle is unsolvable: return Result(None, ...).

Building the path (_reconstruct): start at the goal state, follow each parent
back until the parent is None, then reverse the list. Each entry is
(state, move); the first entry has move None.

Complexity: O(N + E), where N = reachable boards and E = moves between them.
Each car can move at most 2 ways, so E grows like N, which makes it basically O(N).

Run the tests with:  python -m unittest test_rushhour.TestSolver
"""

import time

from board import neighbors, is_solved, validate_board
from hash_table import HashTable
from circular_queue import CircularQueue


class Result:
    """What a search returns. (Given to you, no need to change.)

    path       list of (state, move) from start to goal, or None if unsolvable
    expanded   boards taken off the queue
    discovered distinct boards seen (len of the visited table)
    seconds    time taken
    """

    def __init__(self, path, expanded, discovered, seconds, method="BFS"):
        self.path = path
        self.expanded = expanded
        self.discovered = discovered
        self.seconds = seconds
        self.method = method

    @property
    def solved(self):
        return self.path is not None

    @property
    def moves(self):
        return None if self.path is None else len(self.path) - 1


def _reconstruct(table, goal):
    path = []
    state = goal
    while state is not None:
        parent, move = table.get(state)
        path.append((state, move))
        state = parent
    path.reverse()
    return path


def bfs(start):
    t0 = time.perf_counter()
    validate_board(start)

    table = HashTable()
    table.put(start, (None, None))

    if is_solved(start):
        return Result([(start, None)], 0, 1, time.perf_counter() - t0)

    queue = CircularQueue()
    queue.enqueue(start)
    expanded = 0
    discovered = 1

    while not queue.is_empty():
        current = queue.dequeue()
        expanded += 1

        for next_state, move in neighbors(current):
            # Every stored value is a (parent, move) tuple, so None indicates
            # that this state has not yet been discovered.
            if table.get(next_state) is None:
                table.put(next_state, (current, move))
                discovered += 1

                if is_solved(next_state):
                    return Result(
                        _reconstruct(table, next_state),
                        expanded,
                        discovered,
                        time.perf_counter() - t0,
                    )

                queue.enqueue(next_state)

    return Result(None, expanded, discovered, time.perf_counter() - t0)


def solve(start, method="bfs"):
    """Entry point used by the UI."""
    return bfs(start)
