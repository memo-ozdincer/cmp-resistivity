# Nov 27–28 BSCCO experiment — current analysis

**Use [the measured-anchor recalibrated analysis](recalibrated/NOTES.md) for temperature-based results.** It uses the actual pre-LN₂ room-temperature hold and a later cold-hold interval with the handout's fixed-log model. The previous 619 mV sample reference and linear calibration have been superseded for this experiment.

## Current results

- [Detailed calibration, sensor identification and event analysis](recalibrated/NOTES.md)
- [Current graph gallery](recalibrated/report.html)
- [All 63,671 recalibrated readings (CSV gzip)](recalibrated/combined_recalibrated.csv.gz)
- [Reference statistics](recalibrated/reference_statistics.csv)
- [Temperature coefficients](recalibrated/coefficients.csv)
- [Recalibrated event locations](recalibrated/event_temperatures.csv)
- [Cold-reference sensitivity](recalibrated/cold_window_sensitivity.csv)
- [Selectable acquisition calibration profile](../../calibrations/nov27-measured-anchors.json)

The major cooling drop and corresponding later warming step have nearly matching raw sample-diode voltages (205.046 and 208.807 mV); recalibration does not change this evidence. They map to about 185 K and 183 K on the revised sample axis. A separate small warming increase at a raw sample voltage of 315.102 mV maps to 115.5 K. Channel 3 is a strong LN₂ reservoir candidate; channel 4 remains unidentified. Both sample and base plate cold anchors assume nominal 77 K. No confirmed transition temperature follows from that assumption alone. Use the detailed current notes for uncertainty and the possible connection disturbances recalled by the user.

## Original evidence

- [Raw GitHub snapshots and source inventory](raw/)
- [Original equipment photographs and previews](photos/)
- [Photo captions](photos/README.md)
- [History completeness audit](legacy/data/github_history_audit.json) — all 425 real historic snapshots covered by the five run files.
- [Electrical event statistics](legacy/data/drop_event_statistics.csv) — voltage, timing and local spread remain useful. **Temperature columns here use the superseded calibration.** For current event temperatures use the revised CSV above.
- [Recorded initial settings](legacy/data/initial_settings_comparison.csv) — identical lock-in startup settings across all runs.

## Archived analysis

[legacy/](legacy/) contains the previous notes, graphs, datasets and scripts. They retain the original provisional calibration and are preserved for provenance only. Do not use their temperature axes to report the final results. The current recalibration script reads the archived combined dataset for raw voltages and comparison columns; it independently fits the new references.

Reproduce the current analysis:

```sh
uv run --no-project --with pandas --with numpy --with matplotlib python results/nov27-28-analysis/recalibrate_from_run.py
```
