"""Sensitivity model for winding counts, escape congestion and illustrative cost."""

from itertools import product
from math import floor
from simulation.connections import margins
from simulation.motion.fields import reduced_inset
from simulation.geometry import write


def rows(site=0.25, channel=6, area=100):
    for div, compact, ring, drivers in product(
        (2, 3), (False, True), (0, 1), (4, 6, 9)
    ):
        pitch = 50 / div
        layers = 4 if compact else 8
        inset = reduced_inset(div) if compact else 1.2
        gap = margins(div, inset, 0.45, 0, checker=compact)
        n = (7 + 2 * ring) * div + 1
        width = 400 + 100 * ring
        count = n * n
        # Escape bound. All inner pairs leave a central square, one perimeter bank.
        inner = n - 2
        cut = 4 * floor(inner * pitch / 0.45)
        feeds = 2 * inner**2
        yield dict(
            div=div,
            winding_layers=layers,
            drivers=drivers,
            ring=ring,
            width_mm=width,
            sites=count,
            terminals=count * 2,
            through_pads=count * 3,
            inner_feeds=feeds,
            optimistic_cut_capacity_per_layer=cut,
            spare_tracks=cut - feeds,
            turn_margin_mm=gap["turn_mm"],
            pad_trace_margin_mm=gap["trace_mm"],
            intercoil_bound_mm=gap["same_layer_bound_mm"],
            width_growth_20pct_turn_margin_mm=gap["turn_mm"] - 0.06,
            hypothetical_USD=round(
                area * (width / 400) ** 2 * layers / 8
                + site * count
                + channel * drivers,
                2,
            ),
        )


if __name__ == "__main__":
    write(rows(), "architecture.csv")
