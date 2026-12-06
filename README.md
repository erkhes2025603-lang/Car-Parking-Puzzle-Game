# Rush Hour Solver

Algorithms and Lab, Term Project (Free Topic)

A Rush Hour (parking lot escape) puzzle solver. Given a 6x6 board of cars and trucks, it finds the fewest-move way to get the red car out of the exit, and shows the solution step by step in a Tkinter window. The search is breadth-first search (BFS), built on a hash table and a circular queue that we wrote from scratch.

## Team

| Member | Contribution |
| --- | --- |
| Batkhuyag Erkhes [25013382] | `HashTable`, `CircularQueue` |
| Boldbaatar Munkhjin [25013454] | `bfs()`, `_reconstruct()`

## How to run

Requires Python 3.8 or newer. Tkinter ships with the standard Python installers (on some Linux systems install the `python3-tk` package). No third-party libraries are used.

```
python3 ui.py                    # open the solver window
python3 -m unittest -v           # run all unit tests
```

In the window:

- Pick a puzzle from the drop-down, then press **Solve (BFS)**, then **Step** or **Play** to watch the solution.
- **Hint** shows the best next move from the current board.
- Play by hand: click a vehicle, then slide it with the arrow keys. When you solve it, the program tells you how your move count compares with the best possible.
- **Run all puzzles** prints a results table for every puzzle.
- The stats panel shows boards discovered, boards expanded, time, and the hash table size, capacity, load factor and peak queue length.

## How it works

A board is a 36-character string, read row by row. `.` is an empty cell, `A` is the red car (always horizontal, exits on the right edge) and every other letter is one vehicle (cars are 2 cells long, trucks 3).

We treat the puzzle as a graph. Each board layout is a node, and sliding one vehicle one cell is an edge. Solving the puzzle means finding the shortest path from the starting board to any board where the red car touches the right edge.

BFS explores all boards 1 move away, then 2 moves away, and so on, so the first solved board it reaches uses the fewest possible moves. It uses:

- a **hash table** (`hash_table.py`) as the visited set and parent map, `board -> (parent board, move)`, so no board is explored twice and the solution can be rebuilt at the end;
- a **circular queue** (`circular_queue.py`) as the BFS frontier (first in, first out);
- `_reconstruct()` in `solver.py`, which follows parent links from the solved board back to the start and reverses them.

If the queue empties without reaching a solved board, the puzzle has no solution.

## Files

| File | What it does |
| --- | --- |
| `board.py` | Board parsing and validation, move generation (`neighbors`), solved check |
| `puzzles.py`, `puzzles.txt` | Loads the puzzles from a plain text file (add more by typing a 6x6 grid) |
| `hash_table.py` | Hash table written from scratch (no `dict` or `set`) |
| `circular_queue.py` | Circular queue written from scratch |
| `solver.py` | BFS and path reconstruction |
| `ui.py` | Tkinter window: solve, step, play, hint, play by hand, stats, run-all table |
| `test_rushhour.py` | 17 unit tests |

## Complexity

N is the number of reachable boards and E is the number of moves between them.

| Operation | Time |
| --- | --- |
| Hash table `put` / `get` / `contains` | O(1) average, O(n) worst case (all keys in one chain) |
| Hash table resize | O(n), but rare, so inserts stay O(1) amortized |
| Circular queue `enqueue` / `dequeue` | O(1) (a grow is O(n) but rare) |
| Generate moves from one board | O(1) for a fixed 6x6 board (at most 2 moves per vehicle) |
| BFS | O(N + E), and since each board has a small constant number of moves, E <= c * N, so about O(N) |
| Path reconstruction | O(length of the solution) |
| Memory | O(N) for the visited table and, in the worst case, the queue |

## Results (empirical check)

Measured on our machine with **Run all puzzles**. Times vary from run to run.

| Puzzle | Fewest moves | Boards expanded | Boards discovered | Time |
| --- | --- | --- | --- | --- |
| Easy | 6 | 10 | 11 | 0.2 ms |
| Medium | 16 | 3341 | 3568 | 179.4 ms |
| Already solved | 0 | 0 | 1 | 0 ms |
| Unsolvable | no solution | 2 | 2 | 0 ms |

Moves went up about 2.7 times from Easy to Medium, but the number of boards BFS had to discover went up about 324 times. Each extra move multiplies the number of boards to search. Here a "move" is one vehicle sliding one cell.

## Testing and edge cases

`python3 -m unittest -v` runs 17 tests covering:

- **Board:** vehicles cannot leave the board or pass through other vehicles; solved check; invalid boards are rejected.
- **Hash table:** put/get/contains, overwriting a key, collisions (everything forced into one bucket), and resizing with 2000 keys.
- **Circular queue:** first-in first-out order, wrap-around, capacity n holds at most n-1 items, overflow, underflow, and growing while keeping order.
- **Solver:** known answers (Easy = 6 moves, Medium = 16 moves), every step of a solution is a legal move, and the edge cases below.

Edge cases shown in the demo:

- **Already solved:** returns 0 moves.
- **Unsolvable:** BFS runs out of reachable boards and reports that there is no solution.

## Limitations

- Only the standard 6x6 board with a horizontal red car exiting on the right.

