"""Planar time-domain integrator. Mechanical units mm, g, s, mN. Electrical SI."""

from dataclasses import dataclass, asdict
import numpy as np
from simulation.pieces import pieces
from simulation.handoff import fixture
from simulation.connections import design
from .adaptive import Approach
from .fields import Fields, permanent, reduced_inset
from .control import Sensor, reference, command


@dataclass(frozen=True)
class Config:
    name: str = "Glide"
    scenario: str = "single"
    strategy: str = "track"
    feedback: str = "sampled"
    duration: float = 0.8
    dt: float = 0.001
    control: float = 0.004
    sample: float = 0.008
    latency: float = 0.008
    noise: float = 0.08
    seed: int = 42
    div: int = 3
    mass: float = 18
    profile: str = "light"
    height: float = 0
    base: float = 0
    com: float = 0.33
    gap: float = 2.7
    spacing: float = 0.5
    static: float = 0.12
    kinetic: float = 0.08
    park: float = 0.08
    limit: float = 1.5
    channels: int = 9
    supply: float = 10.5
    inductance: float = 0.00015
    slew: float = 350
    ideal_drive: bool = False
    strict: bool = False
    offset: float = 0
    reverse: bool = False
    dropout: float = 0
    compact_winding: bool = False
    coast_factor: float = 1.0
    watchdog: bool = False
    halo: bool = False
    jitter: float = 0.0
    miss: float = 0.0
    field_scale: float = 1.0
    turn_pitch: float = 0.475
    launch: bool = False
    banks: bool = False


def setup(c, site_shift=0.0):
    name = c.scenario
    diagonal = name in ("diagonal", "narrow", "gate", "corner")
    start = np.array([200.0, 50.0 if name in ("opening", "file", "double") else 150.0])
    if name == "corner":
        start[:] = 0
    if name == "edge":
        start[0] = 0
    goal = start + [50 * diagonal, 100 if name == "double" else 50]
    if name in ("opening", "file", "double", "narrow", "gate", "flank"):
        parked, kinds = fixture("opening" if name == "double" else name)
        parked = parked + start
    else:
        parked, kinds = np.empty((0, 2)), ("Q" if diagonal else "P")
    if c.reverse:
        start, goal = goal, start
    props = pieces(kinds, c.profile, c.com)
    props[0, 2] = c.mass
    if c.height:
        props[0, 0] = c.height
        props[0, 3] = c.height * c.com
    if c.base:
        props[0, 1] = c.base
    extra = c.div if c.halo else 0
    grid = np.arange(-extra, 7 * c.div + 1 + extra) * 50 / c.div
    sites = np.array([(i, j) for i in grid for j in grid])
    d = goal - start
    sites += site_shift
    along = np.clip((sites - start) @ d / (d @ d), 0, 1)
    sites = sites[
        np.linalg.norm(sites - start - along[:, None] * d, axis=1) <= 2.25 * 50 / c.div
    ]
    return start, goal, parked, kinds, props, sites


def slide(v, F, N, mass, us, uk, dt):
    # Implicit Coulomb impulse. Static friction cancels the complete force at rest.
    speed = np.linalg.norm(v, axis=1)
    stuck = (speed < 1e-9) & (np.linalg.norm(F, axis=1) <= us * N)
    free = v + F * (1000 * dt / mass[:, None])
    factor = np.maximum(
        0,
        1 - uk * N * 1000 * dt / mass / np.maximum(1e-15, np.linalg.norm(free, axis=1)),
    )
    new = free * factor[:, None]
    new[stuck] = 0
    a = (new - v) / dt
    return new, a, a * mass[:, None] / 1000 - F, stuck


def drive(c, actual, request, R, emf, rail=None):
    if rail is None:
        rail = c.supply
    if c.ideal_drive:
        return request.copy()
    # Exact RL envelope for constant voltage over the integration interval.
    gain = -np.expm1(-R * c.dt / c.inductance) / R
    lo = (-rail - emf - R * actual) * gain
    hi = (rail - emf - R * actual) * gain
    step = np.clip(request - actual, -c.slew * c.dt, c.slew * c.dt)
    return actual + np.clip(step, lo, hi)


def run(
    c,
    record=True,
    segment=None,
    diagnostics=False,
    link=None,
    probe=None,
    instrument=None,
    *,
    field_factory=Fields,
    site_shift=0.0,
):
    if (field_factory is not Fields or site_shift) and (
        record or probe is not None or segment is not None
    ):
        raise ValueError("Custom windings support metrics only")
    if instrument is not None and probe is None:
        raise ValueError("Missing sensor settings")
    if not (
        0 < c.kinetic <= c.static
        and 0 <= c.miss < 1
        and c.jitter >= 0
        and c.field_scale > 0
        and 0.45 <= c.turn_pitch <= 1
        and not (link and c.ideal_drive)
        and 0 < c.dt <= c.control
        and c.duration > 0
        and c.mass > 0
        and c.div in (2, 3)
        and c.spacing > 0
        and c.park > 0
        and c.sample >= c.dt
        and c.latency >= 0
        and 0 < c.com < 1
        and c.height >= 0
        and c.base >= 0
        and c.slew > 0
        and c.supply > 0
        and 0 < c.coast_factor <= 1
        and c.limit > 0
        and c.channels > 0
        and (not c.watchdog or c.strategy == "adaptive")
        and (c.strategy != "adaptive" or c.feedback in ("sampled", "ideal"))
        and (not c.banks or (c.strict and c.channels == 9 and c.strategy == "adaptive"))
        and c.gap > 0
        and c.inductance > 0
    ):
        raise ValueError("Invalid friction, geometry, current or timing")
    start, goal, parked, kinds, props, sites = (
        setup(c, site_shift) if segment is None else segment.setup()
    )
    adaptive = Approach(start, goal, 0.08 if segment is None else segment.mu)
    forward = (goal - start) / np.linalg.norm(goal - start)
    side = np.array([forward[1], -forward[0]])
    pos = np.vstack([start + c.offset * side, parked])
    initial = pos.copy()
    v = pos * 0
    field = field_factory(
        c.div, sites, c.gap, c.spacing, c.compact_winding, c.turn_pitch
    )
    n = len(pos)
    idx = np.triu_indices(n, 1)
    mass = props[:, 2]
    weight = mass * 9.81
    us = np.full(n, c.park, dtype=float)
    us[0] = c.static
    uk = np.minimum(us * 0.95, c.kinetic)
    if probe is not None:
        from .magnetic import Tracker

        if (
            segment is not None
            or c.feedback != "sampled"
            or c.strategy != "adaptive"
            or c.div != 3
            or c.compact_winding
        ):
            raise ValueError(
                "Magnetic feedback requires an isolated dense adaptive trial"
            )
        state = (
            Tracker(c, probe, field, start, goal, parked)
            if instrument is None
            else instrument(c, probe, field, start, goal, parked)
        )
    else:
        state = Sensor(c)
    next_control = 0
    I = np.zeros(len(sites))
    request = I.copy()
    temp = I + 20
    if segment is not None:
        temp = segment.temperatures()
        state.rng = segment.rng
    rest_start = None
    overshoot = backtrack = 0.0
    breaks = 0
    moving = False
    max_active = 0
    # Copper volume from 20 C resistance and conductor cross-section.
    heatcap = (
        field.R * getattr(field, "area", 0.0003 * 69.6e-6) ** 2 / 1.68e-8 * 8920 * 385
    )
    frames = []
    events = {}
    energy = work = negative = distance = 0.0
    peak = drift = peak_speed = max_cross = max_support = 0.0
    min_gap = 1e6
    min_reserve = np.inf
    t_off = None
    dt = c.dt
    interval = (
        1
        if link and link.buffer
        else max(1, round((0.004 if segment is None else 0.016) / dt))
    )
    off_start = None
    final_time = c.duration + 0.5
    for k in range(int(round(final_time / dt)) + 1):
        t = k * dt
        ref = reference(t, c.duration, start, goal, c.strategy)
        pair, dist = permanent(pos, idx)
        if instrument is not None:
            plan_x, plan_v = state.read(t, pos, I, v)
        elif probe is not None:
            plan_x, plan_v = state.read(t, pos, I)
        else:
            plan_x, plan_v = state.read(t, pos[0], v[0])
        if t >= next_control - 1e-9:
            next_control += c.control
            est = ref[0] if c.feedback == "open" else plan_x
            p_est = permanent(np.vstack([est, parked]), idx)[0]
            if probe is not None and not state.ready:
                request[:] = 0
            elif c.strategy == "adaptive":
                request = adaptive.update(
                    t, c, field, props, ref, (plan_x, plan_v), parked, p_est
                )
            else:
                request = command(
                    t, c, field, props, ref, (plan_x, plan_v), parked, p_est
                )
            if abs(t - 0.5 * c.duration) < 0.5 * c.dropout:
                request[:] = 0
        if probe is not None and not state.ready:
            request[:] = 0
        B = field.coils(pos)
        if c.field_scale != 1:
            B *= c.field_scale
        R = field.R * (1 + 0.00393 * (temp - 20))
        emf = np.einsum("ijk,ij->k", B[:, :2], v) * 1e-6
        applied = request
        if c.strict:
            applied = request.copy()
            occupied = np.abs(I) > 1e-8
            slots = c.channels - int(occupied.sum())
            incoming = np.flatnonzero(~occupied & (np.abs(request) > 1e-8))
            order = incoming[np.argsort(-abs(request[incoming]), kind="stable")]
            applied[order[slots:]] = 0
            if c.banks:
                applied[
                    incoming[np.isin(field.bank[incoming], field.bank[occupied])]
                ] = 0
        newI = (
            drive(c, I, applied, R, emf)
            if link is None
            else link.step(
                c, I, applied, R, emf, drive, 0 if k == round(final_time / dt) else dt
            )
        )
        avg = 0.5 * (I + newI) if not c.ideal_drive else newI
        f = B @ avg
        f[:, :2] += pair
        normal = weight - f[:, 2]
        vn, a, friction, stick = slide(
            v, f[:, :2], np.maximum(normal, 0), mass, us, uk, dt
        )
        support = (
            1.5 * f[:, :2]
            + np.column_stack([f[:, 4], -f[:, 3]])
            - props[:, 3, None] * mass[:, None] * a / 1000
        )
        util = np.linalg.norm(support, axis=1) / np.maximum(
            0.4 * props[:, 1] * normal, 1e-9
        )
        speed = np.linalg.norm(v, axis=1)
        power = (
            R * (I**2 + I * newI + newI**2) / 3 if not c.ideal_drive else R * newI**2
        )
        clearance = dist - (props[idx[0], 1] + props[idx[1], 1]) / 2
        gap = min(clearance, default=1e6)
        disp = np.linalg.norm(pos - initial, axis=1)
        neighbor = max(disp[1:], default=0.0)
        if segment is not None:
            segment.observe(pos)
        cross = abs((pos[0] - start) @ side)
        error = np.linalg.norm(pos[0] - goal)
        reserve = us * normal - 1.5 * np.linalg.norm(f[:, :2], axis=1)
        peak = max(peak, power.sum())
        peak_speed = max(peak_speed, speed[0])
        max_cross = max(max_cross, cross)
        max_support = max(max_support, max(util))
        drift = max(drift, neighbor)
        min_gap = min(min_gap, gap)
        if n > 1 and reserve[1:].min() < min_reserve:
            critical = int(np.argmin(reserve[1:])) + 1
            min_reserve = reserve[critical]
            reserve_time = t
        if t > c.duration and np.max(abs(newI)) < 1e-6:
            if off_start is None:
                off_start = pos.copy()
                t_off = t
        else:
            off_start = None
            t_off = None
        if t_off is not None and max(speed) <= 0.1:
            if rest_start is None:
                rest_start = t
        else:
            rest_start = None
        max_active = max(max_active, np.count_nonzero(abs(avg) > 1e-4))
        overshoot = max(overshoot, (pos[0] - goal) @ forward)
        if not moving and speed[0] > 3:
            breaks += 1
            moving = True
        if speed[0] < 0.1:
            moving = False
        before = len(events)
        fatal = None
        for key, condition in [
            ("CTL-1 stalled", adaptive.tripped),
            ("SEL-1 drift", neighbor > 0.5),
            ("SEL-2 reserve", min(reserve[1:], default=1) < -1e-6),
            ("MOV-1 lateral", cross > 2.00001),
            ("ELE-1 copper", power.sum() > 20.0001),
            ("STB-1 contact", min(normal) <= 0),
            ("STB-1 support", max(util) > 1),
            ("STB-1 collision", gap <= 0),
        ]:
            if condition:
                events.setdefault(key, t)
                if key.startswith("STB"):
                    fatal = key
        if probe is not None and state.fault:
            events.setdefault("CTL-1 lost tracking", t)
        if link and link.pack.fault:
            fatal = "PWR-1 " + link.pack.fault
            events.setdefault(fatal, t)
        last = k == int(round(final_time / dt)) or bool(fatal)
        if last and not fatal:
            if (diagnostics or c.strategy == "adaptive" or segment is not None) and (
                rest_start is None or t - rest_start < 0.25 - 1e-9
            ):
                events["MOV-1 rest window"] = t
            if error > 2:
                events["MOV-1 endpoint"] = t
            if max(speed) > 0.1 or t_off is None or t - t_off < 0.25:
                events["MOV-1 unsettled"] = t
        if record and (k % interval == 0 or last or before != len(events)):

            def arr(x):
                return np.round(x, 5).tolist()

            frames.append(
                dict(
                    t=round(t, 7),
                    x=arr(pos),
                    v=arr(v),
                    a=arr(a),
                    f=arr(f),
                    fr=arr(friction),
                    stuck=stick.astype(int).tolist(),
                    load=arr(normal),
                    util=arr(util),
                    amps=arr(avg),
                    temp=arr(temp),
                    target=arr(ref[0]),
                    power=float(power.sum()),
                    energy=energy,
                    clear=float(gap) if n > 1 else None,
                    error=error,
                    drift=neighbor,
                    **({"battery": link.last} if link else {}),
                    **({"observation": state.snapshot(t)} if probe is not None else {}),
                )
            )
        if last:
            break
        dx = 0.5 * (vn + v) * dt
        work += np.sum((f[:, :2] + friction) * dx) * 1e-6
        if f[0, :2] @ forward < us[0] * normal[0] and v[0] @ forward > 1:
            distance += max(0, dx[0] @ forward)
        negative += min(0, f[0, :2] @ dx[0]) * 1e-6
        backtrack += max(0, -dx[0] @ forward)
        pos += dx
        v = vn
        I = newI
        temp += power * dt / heatcap
        energy += power.sum() * dt
    metrics = dict(
        status="invalid" if fatal else "fail" if events else "pass",
        error=error,
        peakSpeed=peak_speed,
        peakPower=peak,
        energy=energy,
        maxTemp=max(temp),
        support=max_support,
        peakDrift=drift,
        finalDrift=max(disp[1:], default=0.0),
        lateral=max_cross,
        parkedReserve=min_reserve if n > 1 else None,
        clearance=min_gap if n > 1 else None,
        offDrift=(
            np.linalg.norm(pos[0] - off_start[0]) if off_start is not None else None
        ),
        restTime=t - t_off if t_off is not None else 0,
        finalSpeed=speed[0],
        inertiaMM=distance,
        brakingJ=-negative,
        workResidualJ=abs(work - 0.5 * np.sum(mass * speed**2) * 1e-9),
    )
    if diagnostics or c.strategy == "adaptive" or segment is not None:
        metrics.update(
            mu=float(adaptive.mu),
            overshoot=overshoot,
            backtrack=backtrack,
            breakaways=breaks,
            continuousRest=0 if rest_start is None else t - rest_start,
            peakChannels=int(max_active),
        )
    if segment is not None:
        if n > 1:
            metrics.update(criticalId=segment.ids[critical], reserveTime=reserve_time)
        metrics["elapsed"] = t
        segment.finish(pos, v, I, temp, adaptive.mu)
    if link:
        metrics.update(
            packWh=link.pack.used,
            peakBattery=link.pack.peak,
            peakRequested=link.peak_request,
            returnedJ=link.returned,
        )
    return dict(
        **({"supplyModel": asdict(link.pack.spec)} if link else {}),
        **(
            {"probe": asdict(probe), "tracking": state.summary()}
            if probe is not None
            else {}
        ),
        schema="stockhuman/1",
        config=asdict(c) | ({"ring": True} if c.halo else {}),
        pieces=kinds,
        props=props.tolist(),
        start=start.tolist(),
        goal=goal.tolist(),
        sites=field.sites.tolist(),
        layers=field.layers.tolist(),
        resistance=field.R,
        windings=(
            []
            if field_factory is not Fields
            else [
                xy.tolist()
                for xy in design(
                    c.div,
                    inset=reduced_inset(c.div) if c.compact_winding else 1.2,
                    resolution=32,
                    turn_pitch=c.turn_pitch,
                )
            ]
        ),
        events={label: round(at, 7) for label, at in events.items()},
        metrics=metrics,
        frames=frames,
    )
