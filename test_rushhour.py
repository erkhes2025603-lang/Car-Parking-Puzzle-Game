"""Unit tests. Run all:  python3 -m unittest -v
Board and puzzle tests pass from the start; the rest pass as you finish
hash_table.py, circular_queue.py and solver.py."""

import unittest

from board import (parse_board, neighbors, is_solved, validate_board,
                   find_vehicles)
from puzzles import load_puzzles
from hash_table import HashTable
from circular_queue import CircularQueue
from solver import bfs


def puzzle(name):
    for n, state in load_puzzles():
        if n == name:
            return state
    raise KeyError(name)


class TestBoard(unittest.TestCase):
    def test_puzzles_load_and_are_valid(self):
        names = [n for n, _ in load_puzzles()]
        self.assertEqual(names, ["Easy", "Medium", "Already solved", "Unsolvable"])

    def test_vehicle_cannot_leave_board_or_pass_through_others(self):
        # Red car in the corner can only go right; truck B above/below is boxed in.
        state = parse_board("""
            ......
            ......
            AABBB.
            ......
            ......
            ......
        """)
        moves = [mv for _, mv in neighbors(state)]
        self.assertNotIn(('A', 'L'), moves)       # wall on the left
        self.assertNotIn(('A', 'R'), moves)       # blocked by B
        self.assertIn(('B', 'R'), moves)          # B can slide into the free cell

    def test_is_solved(self):
        self.assertTrue(is_solved(puzzle("Already solved")))
        self.assertFalse(is_solved(puzzle("Easy")))

    def test_invalid_board_rejected(self):
        with self.assertRaises(ValueError):
            validate_board("." * 36)              # no red car


class TestHashTable(unittest.TestCase):
    def test_put_get_contains(self):
        t = HashTable()
        t.put("abc", 1)
        self.assertTrue(t.contains("abc"))
        self.assertEqual(t.get("abc"), 1)
        self.assertFalse(t.contains("xyz"))
        self.assertIsNone(t.get("xyz"))
        self.assertEqual(t.get("xyz", 99), 99)
        self.assertEqual(len(t), 1)

    def test_overwrite_does_not_grow(self):
        t = HashTable()
        t.put("k", 1)
        t.put("k", 2)
        self.assertEqual(t.get("k"), 2)
        self.assertEqual(len(t), 1)

    def test_collisions(self):
        t = HashTable(capacity=1, max_load=1000)   # everything lands in one bucket
        for i in range(20):
            t.put("key%d" % i, i)
        for i in range(20):
            self.assertEqual(t.get("key%d" % i), i)

    def test_resize_keeps_everything(self):
        t = HashTable(capacity=4)
        for i in range(2000):
            t.put("state%d" % i, i)
        self.assertEqual(len(t), 2000)
        self.assertGreater(t.capacity, 4)
        self.assertLessEqual(t.load_factor(), t.max_load)
        for i in range(2000):
            self.assertEqual(t.get("state%d" % i), i)


class TestCircularQueue(unittest.TestCase):
    def test_fifo_order(self):
        q = CircularQueue(8)
        for i in range(5):
            q.enqueue(i)
        self.assertEqual([q.dequeue() for _ in range(5)], [0, 1, 2, 3, 4])
        self.assertTrue(q.is_empty())

    def test_wrap_around(self):
        q = CircularQueue(4)                      # holds at most 3
        q.enqueue(1); q.enqueue(2); q.enqueue(3)
        self.assertEqual(q.dequeue(), 1)
        q.enqueue(4)                              # tail wraps to index 0
        self.assertEqual([q.dequeue() for _ in range(3)], [2, 3, 4])

    def test_capacity_n_holds_n_minus_1(self):
        q = CircularQueue(4, auto_grow=False)
        q.enqueue(1); q.enqueue(2); q.enqueue(3)
        self.assertTrue(q.is_full())
        with self.assertRaises(OverflowError):
            q.enqueue(4)

    def test_underflow(self):
        q = CircularQueue(4)
        with self.assertRaises(IndexError):
            q.dequeue()

    def test_auto_grow_keeps_order(self):
        q = CircularQueue(4)
        for i in range(50):
            q.enqueue(i)
        self.assertEqual(len(q), 50)
        self.assertEqual([q.dequeue() for _ in range(50)], list(range(50)))


class TestSolver(unittest.TestCase):
    def check_path(self, result):
        """Every step must be a legal move, ending on a solved board."""
        states = [s for s, _ in result.path]
        for a, b in zip(states, states[1:]):
            self.assertIn(b, [n for n, _ in neighbors(a)])
        self.assertTrue(is_solved(states[-1]))

    def test_easy_known_answer(self):
        r = bfs(puzzle("Easy"))
        self.assertTrue(r.solved)
        self.assertEqual(r.moves, 6)
        self.check_path(r)

    def test_medium_known_answer(self):
        r = bfs(puzzle("Medium"))
        self.assertEqual(r.moves, 16)
        self.check_path(r)

    def test_already_solved_is_zero_moves(self):
        r = bfs(puzzle("Already solved"))
        self.assertTrue(r.solved)
        self.assertEqual(r.moves, 0)

    def test_unsolvable_is_detected(self):
        r = bfs(puzzle("Unsolvable"))
        self.assertFalse(r.solved)
        self.assertIsNone(r.path)



if __name__ == "__main__":
    unittest.main()
