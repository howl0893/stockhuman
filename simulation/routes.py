"""Bounded swept-disc planner. Distances in mm. No magnetic feasibility assumed."""

from dataclasses import dataclass
from itertools import product
import chess
import numpy as np
from simulation.pieces import pieces


def center(square):
    return np.array([chess.square_file(square), chess.square_rank(square)]) * 50.0


RING = np.array(
    [
        p
        for p in product(range(-50, 401, 50), repeat=2)
        if any(v in (-50, 400) for v in p)
    ],
    float,
)


@dataclass
class Leg:
    actor: str
    goal: np.ndarray
    task: str


class Blocked(Exception):
    pass


def visible(start, ends, obstacles, radii):
    d = ends - start
    u = np.clip(
        (d @ (obstacles - start).T)
        / np.maximum((d * d).sum(axis=1, keepdims=True), 1e-12),
        0,
        1,
    )
    delta = obstacles - start - u[:, :, None] * d[:, None, :]
    return ((delta**2).sum(axis=2) >= (radii + 2) ** 2).all(axis=1)


def obstacles(xy, r, key):
    others = [k for k in xy if k != key]
    return np.array([xy[k] for k in others]).reshape(-1, 2), np.array(
        [r[k] + r[key] for k in others]
    )


def route(xy, r, key, end, ring):
    start = xy[key]
    obs = obstacles(xy, r, key)

    def clear(p, targets):
        mask = visible(p, targets, *obs)
        if ring == "castle":
            # Allow endpoint scatter around the two outer ranks. Outside
            # this band check both ends of each clipped straight segment.
            for sign, boundary in ((-1, -2), (1, 352)):
                a = sign * (p[1] - boundary)
                b = sign * (targets[:, 1] - boundary)
                if a > 0 and not 225 <= p[0] <= 375:
                    return np.zeros_like(mask)
                mask &= (b <= 0) | ((targets[:, 0] >= 225) & (targets[:, 0] <= 375))
                crosses = (a > 0) != (b > 0)
                x = p[0] + (targets[crosses, 0] - p[0]) * a / (a - b[crosses])
                mask[crosses] &= (x >= 225) & (x <= 375)
        return mask

    if clear(start, end[None])[0]:
        return [end]
    points = np.array(
        list(product(range(-50, 401, 25) if ring else range(0, 351, 25), repeat=2)),
        float,
    )
    if ring == "sides":
        points = points[(points[:, 1] >= 0) & (points[:, 1] <= 350)]
    if ring == "castle":
        # Transit extensions cover only the kingside. Keep storage on side strips.
        points = points[
            ((points[:, 1] >= 0) & (points[:, 1] <= 350))
            | ((points[:, 0] >= 250) & (points[:, 0] <= 350))
        ]
    a = points[clear(start, points)]
    b = points[clear(end, points)]
    common = a[clear(end, a)]
    norm = lambda x: np.linalg.norm(x, axis=-1)
    if len(common):
        return [common[(norm(common - start) + norm(common - end)).argmin()], end]
    if not len(a) or not len(b):
        return None
    best = None
    for p in a:
        q = b[clear(p, b)]
        if len(q):
            costs = norm(p - start) + norm(q - p) + norm(q - end)
            i = costs.argmin()
            if best is None or costs[i] < best[0]:
                best = (costs[i], [p, q[i], end])
    return best[1] if best else None


class Layout:
    def __init__(
        self, board, profile="light", ring=False, small_first=False, recenter=False
    ):
        self.ring = ring
        self.small_first = small_first
        self.recenter = recenter
        self.occupancy = {s: chess.square_name(s) for s in sorted(board.piece_map())}
        self.xy = {key: center(s) for s, key in self.occupancy.items()}
        self.kind = {
            key: board.piece_at(s).symbol() for s, key in self.occupancy.items()
        }
        self.radius = {k: pieces(v, profile)[0, 1] / 2 for k, v in self.kind.items()}
        self.stored = {}

    def plan(self, board, move, direct_storage=False, storage_rank=0):
        if not board.is_valid() or not board.is_legal(move) or board.chess960:
            raise ValueError("Illegal or unsupported move")
        if move.promotion:
            raise Blocked("Promotion needs manual exchange")
        occ = self.occupancy.copy()
        xy = self.xy.copy()
        stored = self.stored.copy()
        legs = []
        src, dst = move.from_square, move.to_square
        mover = occ.pop(src)

        def add(key, path, task):
            for p in path:
                legs.append(Leg(key, p, task))
                xy[key] = p

        def transfer(key, end, task):
            path = route(xy, self.radius, key, end, self.ring)
            if path:
                add(key, path, task)
                return
            # One temporary straight relocation. Both outward and return paths must clear.
            for other in sorted(
                set(occ.values()) - {key},
                key=lambda k: (
                    np.linalg.norm(xy[k] - xy[key]),
                    self.radius[k] if self.small_first else 0,
                    k,
                ),
            ):
                old = xy[other]
                restore = (
                    center(next(s for s, v in occ.items() if v == other))
                    if self.recenter
                    else old
                )
                choices = np.array(
                    [center(s) for s in chess.SQUARES if s not in occ and s != dst]
                )
                for p in sorted(choices, key=lambda p: np.linalg.norm(p - old)):
                    if not visible(old, p[None], *obstacles(xy, self.radius, other))[0]:
                        continue
                    temp = {**xy, other: p}
                    if not visible(
                        p,
                        restore[None],
                        *obstacles({**temp, key: end}, self.radius, other)
                    )[0]:
                        continue
                    path = route(temp, self.radius, key, end, self.ring)
                    if path:
                        add(other, [p], "park")
                        add(key, path, task)
                        add(other, [restore], "restore")
                        return
            raise Blocked("No clear route within search budget")

        if board.is_capture(move):
            if not self.ring:
                raise Blocked("Capture needs storage or manual assistance")
            victim = occ.pop(
                dst
                if not board.is_en_passant(move)
                else dst + (-8 if board.turn else 8)
            )
            slots = sorted(
                (
                    p
                    for p in RING
                    if self.ring not in ("sides", "castle") or 0 <= p[1] <= 350
                ),
                key=lambda p: np.linalg.norm(p - xy[victim]),
            )
            if direct_storage:
                sight = visible(
                    xy[victim], np.array(slots), *obstacles(xy, self.radius, victim)
                )
                slots = [p for p, ok in zip(slots, sight) if ok] or slots
            for p in slots:
                path = route(xy, self.radius, victim, p, self.ring)
                if path and storage_rank:
                    storage_rank -= 1
                    continue
                if path:
                    add(victim, path, "store")
                    stored[victim] = p.tolist()
                    break
            else:
                raise Blocked("No accessible storage")
        transfer(mover, center(dst), "move")
        occ[dst] = mover
        if board.is_castling(move):
            right = dst > src
            rook = occ.pop(src + (3 if right else -4))
            landing = src + (1 if right else -1)
            transfer(rook, center(landing), "castle rook")
            occ[landing] = rook
        return legs, occ, stored
