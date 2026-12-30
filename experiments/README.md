# Bench verification plan

Simulations cannot establish surface friction, real drift or acceptable sound. This plan is for M4 onward after the numerical review. No measurements have been recorded.

## M4 material tests

1. Assign specimen IDs. Record measured dimensions, mass including magnet, polarity, balance, finish, cure time, humidity and temperature. Map top-copper-to-face gap including adhesive and glide pads.
   Record each type and color separately. Include magnet and pads in assembled mass. Measure the axial balance point with a padded cradle, record support radius from a contact print and repeat after low ballast. Compare with the [simulation profiles](../docs/pieces.md).
2. Measure breakaway angle both along and across grain, in both directions, with at least ten repeats per combination. Estimate static friction from tan(angle). Estimate kinetic friction from video acceleration on a known incline using (g sin θ − a)/(g cos θ). Keep magnets away from nearby steel during baseline trials.
3. Measure lateral pair force versus separation with restrained samples and a calibrated force gauge. Include 50 mm and the closest collision-free approach. Compare with predicted force and record uncertainty.
4. Fit on one set of samples and check the model on different specimens. Revisit M3 if measured variation exceeds assumptions.

## M5 actuator tests

Require reviewed current limits, independent cutoff, documented temperature limits, secured magnets, current-limited supply, accessible disconnect and calibrated instruments before energizing. Stop on unexpected heat, current, loss of tracking, lifting, tipping or collision. Isolate power before inspection.

- Measure cold resistance and current response first. Check polarity, force against displacement, and each layer depth separately. Verify shutdown on lost commands before repeated operation.
- Track bases from above with fixed fiducials, a calibrated scale and timestamps synchronized to measured currents. Demonstrate tracking uncertainty below 0.1 mm for the 0.5 mm drift target. Use side video for lift and tilt.
- Progress from one piece to two flanking neighbors to adverse asymmetric arrangements. Compare identical paths with and without holding. Test both directions and gap shims. Measure endpoint after a defined rest interval and include drift after switch-off.
- Log temperature at windings, drivers and playing surface through repeated moves, resets and cooldown. Compare backing installed and removed. Record sound at a fixed distance with matched background and manual slides.
- Preserve failures. Evaluate [verification IDs](../specifications.md) per condition. Report maximum displacement, distributions, trial counts and model residuals before release.

Create a directory per run with a copy of [the run sheet](run-template.md), raw traces, calibration evidence and a separate analysis. Preserve original samples.
