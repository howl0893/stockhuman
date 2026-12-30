import unittest
import numpy as np
from simulation.connections import circuit, design, margins
from simulation.handoff import allowed, run, model, fixture
from simulation.pieces import pieces, clearance


class ConnectionTests(unittest.TestCase):
    def test_connections(self):
        for div in (2, 3):
            top, bottom = design(div)
            np.testing.assert_allclose(top[-1], bottom[0])
            self.assertAlmostEqual(np.linalg.norm(top[0] - bottom[-1]), 0.92)
            m = margins(div, 1.2, 0.45, 0)
            for key in ("pad_mm", "trace_mm", "turn_mm", "same_layer_bound_mm"):
                self.assertGreater(m[key], 0.025)
            self.assertLess(margins(div, 1.2, 4, 0)["trace_mm"], 0)
            mid, dl, r = circuit(div)
            np.testing.assert_allclose(dl.sum(axis=0), 0, atol=1e-12)
            self.assertTrue(2 < r < 6)
            self.assertTrue(np.isfinite(mid).all())

    def test_channel_masks(self):
        for div in (2, 3):
            masks = [allowed(div, t) for t in np.linspace(0, 1, 25)]
            for a, b in zip(masks, masks[1:]):
                self.assertLessEqual(np.sum(a | b), 3)
            for diag in (False, True):
                coils, *_ = model(div, diag, (0, 0), 2, 96, diag and div == 3)
                self.assertEqual(len(np.unique(coils, axis=0)), len(coils))

    def test_narrow_clearance(self):
        parked, kinds = fixture("narrow")
        gap = clearance(
            np.zeros(2), np.full(2, 50), parked, pieces(kinds, "light")[:, 1]
        )
        self.assertGreater(gap, 2)
        self.assertLess(gap, 2.1)

    def test_interpolated_path(self):
        row, path = run(3, "flank", False, 18)
        self.assertEqual(row["status"], "positive")
        self.assertEqual(len(path), 97)
        currents = np.array([np.fromstring(t["currents"], sep=" ") for t in path])
        self.assertLessEqual(abs(currents).max(), 1.500001)
        self.assertLessEqual(abs(np.diff(currents, axis=0)).max(), 0.187501)
        self.assertTrue((currents[:, -2:] >= 0).all())
        np.testing.assert_allclose(currents[-1], 0, atol=1e-7)
        self.assertLessEqual(row["peak_W"], 20.0001)
        self.assertLessEqual(row["active"], 5)
