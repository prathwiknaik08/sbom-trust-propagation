"""Run python3 -m unittest -v test_invariant. No third-party requirements."""
import unittest
from study import alternative, graph


class AllTen(unittest.TestCase):
    def check_graph(self, direct, children, deltas):
        for delta in deltas:
            with self.subTest(n=len(direct), delta=delta):
                actual = alternative(direct, children, delta, alpha=0.4)
                self.assertEqual(actual.keys(), direct.keys())
                for v in direct:
                    if actual[v] != 10.0:
                        self.fail(f"node {v} at delta={delta} has score {actual[v]}")

    def test_dense_grid(self):
        # Multiple roots, shared descendants, uneven depths and an isolated node.
        self.check_graph(dict.fromkeys(range(8), 10.0),
                         {2:[0], 3:[0,1], 4:[2,3], 5:[3,4,0], 6:[5]},
                         (i/1000 for i in range(1001)))

    def test_original_graphs(self):
        for n in (1000, 10000, 100000):
            for seed in (42,123,456,789,2026):
                with self.subTest(size=n, seed=seed):
                    d, g = graph(n, seed)
                    self.check_graph(dict.fromkeys(d, 10.0), g, [0,.2,.5,.8,1])


if __name__ == "__main__":
    unittest.main()
