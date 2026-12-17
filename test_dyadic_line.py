import random
import unittest

from dyadic_line import reachable, shortest_path


def oracle(size, start, steps, mask, max_power):
    jumps = {2 ** i for i in range(max_power + 1)}
    levels = {start: 0}
    for depth in range(1, steps + 1):
        for p in list(levels):
            for q in range(size):
                if (mask >> q) & 1 and abs(p - q) in jumps:
                    levels.setdefault(q, depth)
    return levels


class Checks(unittest.TestCase):
    def test_empty_frontier(self):
        self.assertEqual(reachable(1, 0, 20, allowed=1), 1)
        self.assertEqual(shortest_path(1, 0, 0, 0), (0,))

    def test_intermediate_must_exist(self):
        self.assertIsNone(shortest_path(8, 0, 7, 2))
        self.assertEqual(shortest_path(8, 0, 7, 3), (0, 1, 3, 7))

    def test_holes(self):
        self.assertIsNone(shortest_path(10, 2, 7, 2, allowed=(1 << 2) | (1 << 7)))
        self.assertEqual(shortest_path(10, 2, 7, 2, allowed=(1 << 2) | (1 << 3) | (1 << 7)), (2, 3, 7))

    def test_validation(self):
        for args in ((0, 0, 1), (20, 21, 1), (20, -1, 1), (20, 0, -1), (3, True, 2)):
            with self.assertRaises(ValueError):
                reachable(*args)
        with self.assertRaises(ValueError):
            reachable(3, 0, 1, allowed=9)
        with self.assertRaises(ValueError):
            reachable(3, 0, 1, allowed=6)
        with self.assertRaises(ValueError):
            reachable(3, 0, 1, max_power=-1)

    def test_differential(self):
        rng = random.Random(198811)
        for _ in range(350):
            size = rng.randrange(1, 68)
            start = rng.randrange(size)
            mask = rng.getrandbits(size) | (1 << start)
            hops = rng.randrange(5)
            cap = rng.randrange(8)
            ans = oracle(size, start, hops, mask, cap)
            self.assertEqual(reachable(size, start, hops, allowed=mask, max_power=cap),
                             sum(1 << i for i in ans))
            for goal in range(size):
                path = shortest_path(size, start, goal, hops, allowed=mask, max_power=cap)
                if goal not in ans:
                    self.assertIsNone(path)
                else:
                    self.assertEqual((path[0], path[-1], len(path) - 1), (start, goal, ans[goal]))
                    self.assertTrue(all((mask >> i) & 1 for i in path))
                    for p, q in zip(path, path[1:]):
                        d = abs(p - q)
                        self.assertEqual(d.bit_count(), 1)
                        self.assertLessEqual(d.bit_length() - 1, cap)
