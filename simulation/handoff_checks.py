"""Focused controls for sampling, return path, layer assignment and handoff."""

from simulation.handoff import run, save


def study():
    for name in ("file", "narrow"):
        diag = name == "narrow"
        args = 3, name, False, 18
        yield run(*args, midcheck=False, bridge=diag)
        yield run(*args, steps=48, sub=4, resolution=144, bridge=diag)
        for depth in (0.4, 3.6):
            yield run(*args, depth_return=depth, bridge=diag)
        for phase in ((0, 1), (1, 0), (1, 1)):
            yield run(*args, phase=phase, bridge=diag)
    for name in ("gate", "narrow"):
        for reverse in (False, True):
            yield run(3, name, reverse, 20, bridge=True)
            yield run(3, name, reverse, 22, bridge=True, steps=48)


if __name__ == "__main__":
    save(study(), "handoff_checks")
