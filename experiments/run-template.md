# Run ID and date

## Question and predeclared criteria

Requirement IDs, hypothesis, comparison, thresholds, stop conditions and trial count.

## Setup

Operator, revision, specimen IDs, geometry, finish, measured gap, friction, instruments, calibration uncertainty, ambient conditions, current limits and cutoff check.

## Evidence

Raw files, timestamps, units, trial order, model inputs, predicted range, observed range, failures, outliers and uncertainty.

## Force-map supplement

Record model revision, coil ID, turns, conductor dimensions, layer spacing, lead route, magnet ID, nominal and measured gap, polarity and offsets. Identify training and held-out rows before fitting. Include zero reading, uncertainty method and approved electrical stop limits.

```csv
run,specimen,repeat,time_s,gap_mm,x_mm,y_mm,current_A,voltage_V,fx_mN,fy_mN,fz_mN,resistance_ohm,temp_C,force_uncertainty_mN,gap_uncertainty_mm,holdout,stop_reason
```

## Decision

Pass, fail or inconclusive by requirement. Explain discrepancies, affected assumptions and next action.
