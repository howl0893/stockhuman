"""Opening launch with one path channel reassigned behind the mover."""

from itertools import product
import numpy as np
from simulation import screen as s
from simulation.geometry import stack, write
from simulation.pieces import opening, pieces
from simulation.stability import score, ROT


def sweep():
    parked = np.array(s.PARKED)
    for div in (2, 3):
        pitch = 50 / div
        for phase in product(range(2 if div == 3 else 1), repeat=2):
            _, depth = stack(pitch, 48 / div, 0.3, 0.2, phase)
            for reverse in (False, True):
                sense = -1 if reverse else 1
                y0 = 50 if reverse else 0
                frame = ROT if reverse else np.eye(3)
                coils = [(0, y0 + sense * j * pitch) for j in (-1, 0, 1, 2)] + [
                    (-50, 0),
                    (50, 0),
                ]
                matrix, R = s.influence(
                    48 / div,
                    10,
                    2,
                    2.7,
                    coils=coils,
                    layer_depth=depth,
                    width=0.3,
                    torque=True,
                )
                for x, y in [(0, -2), (0, -1), (0, 0), (0, 1), (0, 2), (-2, 0), (2, 0)]:
                    pos = np.vstack([[sense * x, y0 + sense * y], parked])
                    field = matrix(pos)
                    p = s.interactions(pos, 10, 2) @ frame.T
                    for omit in (0, 3):
                        a = np.delete(field, omit, axis=2)
                        data = [
                            (frame @ a[:, :3], frame @ a[:, 3:], p),
                            (None, None, p),
                        ]
                        for profile in ("light", "compact", "world"):
                            props = pieces(opening(parked), profile)
                            yield dict(
                                div=div,
                                origin_x=phase[0],
                                origin_y=phase[1],
                                reverse=reverse,
                                lateral_mm=x,
                                forward_mm=y,
                                behind=omit == 3,
                                profile=profile,
                                **score(data, R, props)
                            )


if __name__ == "__main__":
    write(sweep(), "launch.csv")
