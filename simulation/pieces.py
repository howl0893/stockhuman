"""Reference dimensions in mm, assembled masses in g. Sources in docs/pieces.md."""

import numpy as np

# Height, base diameter, white mass, black mass, compact height and base.
DATA = {
    "K": (95, 39, 54, 54, 78, 31),
    "Q": (84, 37, 53, 52, 65, 30),
    "B": (77, 34, 37, 40, 52, 28),
    "N": (74, 33, 44, 46, 52, 28),
    "R": (61, 36, 43, 41, 41, 28),
    "P": (56, 30, 24, 23, 37, 24),
}
BACK = "RNBQKBNR"
SET = BACK + "P" * 8 + "Q"
SCALE = 666 / sum(sum(DATA[k][2:4]) for k in SET)
PROFILES = ("world", "compact", "ballast", "light")


def pieces(kinds, profile, ratio=0.33):
    """Columns height, base diameter, mass, estimated center of mass above table."""
    rows = []
    for code in kinds:
        height, base, w, b, ch, cb = DATA[code.upper()]
        mass = w if code.isupper() else b
        if profile != "world":
            height, base = ch, cb
            mass *= SCALE
        if profile == "light":
            mass = 18.0
        elif profile not in PROFILES:
            raise ValueError(profile)
        added = max(0, 18 - mass) if profile == "ballast" else 0
        com = (mass * ratio * height + added * 3) / (mass + added)
        rows.append([height, base, mass + added, com])
    return np.array(rows)


def opening(parked):
    return "P" + "".join(
        (
            BACK
            if y == -50
            else BACK.lower() if y == 300 else "P" * 8 if y == 0 else "p" * 8
        )[int(x / 50) + 4]
        for x, y in parked
    )


def clearance(start, end, parked, bases):
    """Minimum swept circular base gap along the full straight segment."""
    direction = end - start
    f = np.clip((parked - start) @ direction / (direction @ direction), 0, 1)
    return min(
        np.linalg.norm(parked - start - f[:, None] * direction, axis=1)
        - (bases[0] + bases[1:]) / 2
    )
