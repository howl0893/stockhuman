import unittest
import numpy as np
import magpylib as mag
from scipy.constants import mu_0

from simulation.pairs import BR, dipole, interactions, pair
from simulation.geometry import evaluate, layout, stack


class PairModel(unittest.TestCase):
    def test_surface_current_crosscheck(self):
        # Independent representation: integrate M e_phi x B over the rim.
        r, h = 0.006, 0.003
        disc = mag.magnet.Cylinder(polarization=(0, 0, BR), dimension=(2 * r, h))
        a = np.arange(64) * 2 * np.pi / 64
        z, w = np.polynomial.legendre.leggauss(8)
        xyz = np.zeros((8, 64, 3))
        xyz[:, :, 0] = 0.03 + r * np.cos(a)
        xyz[:, :, 1] = r * np.sin(a)
        xyz[:, :, 2] = 0.0005 + z[:, None] * h / 2
        tangent = np.column_stack((-np.sin(a), np.cos(a), 0 * a))
        field = disc.getB(xyz.reshape(-1, 3)).reshape(xyz.shape)
        f = (
            1000
            * BR
            / mu_0
            * np.pi
            * r
            * h
            * (w @ np.cross(tangent, field).mean(axis=1))
        )
        np.testing.assert_allclose(f[[0, 2]], pair(30, 12, 3, 0.5), atol=1e-7)

    def test_pair_limits(self):
        self.assertAlmostEqual(pair(500, 12, 3)[0] / dipole(500, 12, 3), 1, delta=0.001)
        self.assertRaises(ValueError, pair, 10, 12, 3)
        self.assertGreater(pair(30, 12, 3)[0], dipole(30, 12, 3))
        np.testing.assert_allclose(
            pair(30, 12, 3, 0.5), pair(30, 12, 3, 0.5, 10), atol=1e-7
        )

    def test_vector_sum(self):
        pos = np.array([[0, 0, 0], [20, 25, 0.5], [60, 20, -0.5]])
        f = interactions(pos, 10, 2)
        np.testing.assert_allclose(f.sum(axis=0), 0, atol=1e-10)
        np.testing.assert_allclose(interactions(pos[::-1], 10, 2)[::-1], f, atol=1e-9)
        np.testing.assert_allclose(interactions(pos, 10, 2, BR / 2), f / 4)


class Geometry(unittest.TestCase):
    def test_projection(self):
        for div in (2, 3):
            coils, end, rot = layout(div, True, True)
            self.assertEqual(len(set(coils)), div + 7)
            np.testing.assert_allclose(
                rot @ np.r_[end, 0], [0, np.linalg.norm(end), 0], atol=1e-10
            )
            np.testing.assert_allclose(rot @ rot.T, np.eye(3), atol=1e-10)

    def test_stack(self):
        self.assertRaises(ValueError, stack, 25, 25, 0.4, 0.2)
        self.assertEqual(stack(25, 17, 0.4, 0.2)[0], 2)
        self.assertEqual(stack(50 / 3, 16, 0.3, 0.2, (1, 1))[1](0, 0, 16), 1.35)

    def test_assisted_diagonal(self):
        row = next(
            evaluate((3, 16, 0.3, 69.6, 4, 0.2), 10, 2, 2.7, "assist", [(18, 1.48)])
        )
        self.assertTrue(row["positive"])
        self.assertLessEqual(row["peak_W"], 20.000001)
        self.assertGreaterEqual(row["park_reserve_mN"], -1e-6)
