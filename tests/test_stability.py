import unittest
from collections import Counter
import numpy as np
from scipy.constants import mu_0
from simulation import screen as s
from simulation.pieces import pieces, opening, clearance, SET
from simulation.support import demand, support
from simulation.stability import fixture, snapshots, score
from simulation.keepouts import sweep


class PieceChecks(unittest.TestCase):
    def test_references(self):
        self.assertEqual(
            Counter(opening(s.PARKED)), Counter((SET[:-1] + SET[:-1].lower()))
        )
        self.assertAlmostEqual(pieces(SET + SET.lower(), "compact")[:, 2].sum(), 666)
        np.testing.assert_equal(pieces("Qp", "world")[:, 2], [53, 23])
        self.assertLess(pieces("P", "ballast")[0, 3], pieces("P", "compact")[0, 3])

    def test_contact(self):
        f = np.array([[[10.0], [0.0], [0.0]]])
        m, n = demand(f, np.zeros_like(f), np.array([[100.0]]), 20.0)
        np.testing.assert_allclose(m[:, :, 0], [[15, 0], [-185, 160]])
        np.testing.assert_allclose(n[:, 0], [100, 100])
        a = np.zeros((1, 3, 1))
        t = a.copy()
        t[0, 1, 0] = 10000
        rows, check = support(a, t, np.zeros((1, 3)), pieces("Q", "light"))
        self.assertGreater(max(check([1.0])), 1)
        self.assertTrue(any(rows[0] @ [1.0] > rows[1]))

    def test_clearance(self):
        def gap(kinds):
            return clearance(
                np.zeros(2),
                np.array([50, 50]),
                np.array([[50, 0], [0, 50]]),
                pieces(kinds, "world")[:, 1],
            )

        self.assertLess(gap("QKK"), 0)
        self.assertGreater(gap("QPP"), 0)

    def test_torque(self):
        # Independent pole forces from the wire's Biot-Savart field on each face.
        mid, dl, _ = s.winding(16, width=0.3)
        center = np.array([0.011, 0.003, 0.0037])
        a = np.arange(32) * np.pi / 16
        nodes, w = np.polynomial.legendre.leggauss(6)
        torque = np.zeros(3)
        for node, weight in zip(nodes, w):
            radius = 0.005 * np.sqrt((1 + node) / 2)
            for sign in (1, -1):
                points = np.column_stack(
                    [radius * np.cos(a), radius * np.sin(a), a * 0 + sign * 0.001]
                )
                arm = center + points[:, None, :] - mid
                field = (
                    mu_0
                    / (4 * np.pi)
                    * (
                        np.cross(dl, arm) / np.linalg.norm(arm, axis=2)[:, :, None] ** 3
                    ).sum(axis=1)
                )
                torque += (
                    sign
                    * s.BR
                    / mu_0
                    * np.pi
                    * 0.005**2
                    * weight
                    / 2
                    * np.cross(points, field).mean(axis=0)
                )
        mat, _ = s.influence(16, 10, 2, 2.7, width=0.3, torque=True, coils=[(0, 0)])
        np.testing.assert_allclose(
            mat([(11, 3)])[0, 3:, 0], torque * 1e6, atol=0.1, rtol=0.002
        )

    def test_equal_channels(self):
        for div in (2, 3):
            end, rot, parked, matrix, r = fixture(div, "assisted", (0, 0))
            _, _, data = snapshots(div, end, rot, parked, matrix, False, (0, 0), 4)
            self.assertEqual(data[0][0].shape, (3, 3, 9))
            result = score(data, r, pieces("QPP", "light"))
            self.assertLessEqual(result["peak_W"], 20.00001)
            self.assertGreater(result["raw_peak_support"], 1)

    def test_through_pad(self):
        for div in (2, 3):
            rows = [r for r in sweep() if r["div"] == div]
            self.assertLess(
                min(r["margin_mm"] for r in rows if r["site"] == "inner"), 0
            )
