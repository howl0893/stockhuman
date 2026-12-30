# Reproduce the static M1 investigation

Use this workflow to reproduce the earlier static comparisons before changing winding geometry. M1 can identify force deficits and clearance conflicts. The [M2 experiments](motion.md) evaluate motion.

Complete the [Python setup](../README.md) first. Run these commands from the project root. They replace the corresponding tables and traces in results.

```sh
python -m simulation.pairs
python -m simulation.screen
python -m simulation.summary
python -m simulation.contact
python -m simulation.geometry
python -m simulation.shortlist
python -m simulation.refinement
python -m simulation.stability
python -m simulation.mass
python -m simulation.launch
python -m simulation.keepouts
python -m simulation.connections
python -m simulation.handoff
python -m simulation.handoff_checks
python -m simulation.reserve
python -m simulation.audit
```

Read the [opening screen](screening.md), [geometry comparison](geometry.md), [piece profiles](pieces.md) and [handoff study](handoff.md) in order. Their assumptions differ.
