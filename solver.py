"""YOUR PART: breadth-first search for Rush Hour.

Idea: every board layout (a 36-character string) is a node. neighbors(state)
from board.py gives every board you can reach by sliding one vehicle one cell.
BFS explores boards in order of "number of moves so far", so the first time it
reaches a solved board, that is the fewest-move solution.

Steps for bfs(start):
  1. validate_board(start)  (already imported, raises ValueError on bad boards)
  2. table = HashTable();  table.put(start, (None, None))
        table maps each seen state -> (parent state, move that got here)
  3. if the start is already solved, return a Result with path [(start, None)]
  4. queue = CircularQueue();  queue.enqueue(start)
  5. loop while the queue is not empty:
        current = queue.dequeue()
        for next_state, move in neighbors(current):
            if the table does not contain next_state:
                table.put(next_state, (current, move))
                if is_solved(next_state): build the path and return it
                queue.enqueue(next_state)
  6. queue ran out without finding a solution -> unsolvable:
        return Result(None, ...)

Building the path (_reconstruct): start at the goal state, look up its
parent in the table, repeat until the parent is None, then reverse the list.
Each entry is (state, move); the first entry has move None.

Big-O for the slides: O(N + E) where N = reachable boards and E = moves
between them (each board has at most ~12 moves, so basically O(N)).

Run the tests with:  python3 -m unittest test_rushhour.TestSolver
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
    # TODO: walk parents from goal back to the start, return the path list
    raise NotImplementedError


def bfs(start):
    # TODO: see the steps in the docstring at the top of this file
    raise NotImplementedError


def solve(start, method="bfs"):
    """Entry point used by the UI."""
    return bfs(start)
