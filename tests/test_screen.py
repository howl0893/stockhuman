import unittest
import numpy as np
from simulation import screen as s


class Physics(unittest.TestCase):
    def test_opening(self):
        self.assertEqual(len(set(s.PARKED)), 31)
        self.assertNotIn((0, 0), s.PARKED)
        self.assertEqual(s.depth(25, 25, 17), 0)
        self.assertNotEqual(s.depth(25, 25, 24), 0)

    def test_repulsion(self):
        f = s.interactions(np.array([[0, 0], [50, 0]]), 12, 3)
        np.testing.assert_allclose(f.sum(axis=0), 0, atol=1e-10)
        self.assertAlmostEqual(f[1, 0], 8.06238, places=2)

    def test_winding(self):
        _, dl, r = s.winding(36)
        np.testing.assert_allclose(dl.sum(axis=0), 0, atol=1e-12)
        self.assertAlmostEqual(r, 8.79, places=2)

    def test_convergence(self):
        pos = [(0, 0), (0, 12)]
        coarse = s.influence(24, 10, 2, 2.2)[0](pos)
        fine = s.influence(24, 10, 2, 2.2, 144)[0](pos)
        self.assertLess(fine[0, 2, 0], 0)
        np.testing.assert_allclose(coarse, fine, atol=0.4, rtol=0.01)

    def test_constraints(self):
        pos = np.array([(0, 0), *s.PARKED])
        A = s.influence(24, 10, 2, 2.2)[0](pos)
        p = s.interactions(pos, 10, 2)
        weight = 18 * 9.81
        for n in (5, 7):
            i = s.optimize(A, p, weight, 1.5, n)
            self.assertIsNotNone(i)
            self.assertTrue(np.all(i[n:] == 0))
            f = A @ i + p
            normal = weight - f[:, 2]
            self.assertGreaterEqual(min(normal), 0.25 * weight - 1e-6)
            self.assertLessEqual(abs(f[0, 0]), 5.00001)
            self.assertTrue(
                np.all(
                    np.linalg.norm(f[1:, :2], axis=1) * 1.5 <= 0.08 * normal[1:] + 1e-6
                )
            )

    def test_infeasible(self):
        self.assertIsNone(
            s.optimize(
                np.zeros((2, 3, 7)), np.array([[0, 0, 0], [100, 0, 0]]), 100, 1, 7
            )
        )

    def test_budget(self):
        pos = np.array([(0, 0), *s.PARKED])
        matrix, r = s.influence(24, 10, 2, 2.2)
        p = s.interactions(pos, 10, 2)
        for n in (5, 7):
            i = s.optimize(matrix(pos), p, 18 * 9.81, 1.5, n, r)
            self.assertLessEqual(r * (i @ i), 20.00001)
            self.assertTrue(np.all(i[5:] >= 0))
            self.assertTrue(np.all(i[n:] == 0))
