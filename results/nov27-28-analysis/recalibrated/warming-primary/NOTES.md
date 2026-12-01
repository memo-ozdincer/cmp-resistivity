# Warming-first analysis of the candidate superconducting transition

**Primary result:** during the overall warm-up on Nov 28 at 06:20:10 EST,
the lock-in in-phase voltage increases sharply by approximately **19.2 µV
(10%)** at a reported sample diode voltage of **315.102 mV**. With the
measured-anchor handout calibration this corresponds to **115.5 K** on
the provisional sample axis. Refitting with other measured cold-hold
windows gives 111.0–125.3 K. This is a candidate transition temperature,
not a validated Tc or a confidence interval.

The user emphasized that warming should be prioritized because cooling was
rapid. Measured temperature trends support that decision. A separate
candidate near 113 K shows a smaller upward voltage step in a locally
increasing sample-temperature interval. Both are documented below.
The main early cooling drop and its much smaller reverse step remain
distinct observations at other diode voltages; they are not merged into
the chosen warming event.

## 1. Why use warming as the main curve?

The current provisional temperature profile uses the handout equation
V = c1 − c2 T − c3 ln(T/1 K), fixing c3=0.405 mV from the supplied
original code. Warm reference means: 431.539426 mV (ch1) and 28.382385 mV
(ch2), at 296.65 K. Cold means: 980.758784 and 376.130986 mV,
assigned nominal 77 K over long-run hours 4–5. The sample cold anchor
is a weaker assumption than the base plate anchor. See the
[parent calibration notes](../NOTES.md) for coefficients and provenance.

A simple least-squares trend of indicated temperature against elapsed
time for valid rows inside 100–115 K provides an empirical rate comparison:

| Sensor | Cooling trend (K/h) | Warming trend (K/h) | Cooling/warming speed ratio | First-to-last in-band duration (cool / warm) |
|---|---:|---:|---:|---:|
| Base plate | −111.01 | +14.57 | 7.62 | 8.03 / 61.77 min |
| Sample | −109.98 | +8.75 | 12.57 | 9.17 / 89.74 min |

These are descriptive trend rates in the **indicated** temperature band,
not independent thermometer calibration. The sample readings are
nonmonotonic and revisit the band, so its duration is the time span from
the first to last selected row, not uninterrupted residence time.
The slower base plate warm-up supports improved opportunity for
thermal equilibration compared with the cooling stage. It does not
establish instantaneous equality of sample and base plate temperature.

The cold hold has a strong time-dependent signal drift. Around the
expected 100–115 K region, the cooling curve is smooth (median X≈0.729
mV on ch2 axis), whereas the warming curve contains smaller steps at
a much lower baseline (~0.195 mV median). This is why we prioritize
a local event on warming rather than use the major cooling drop to
force the absolute temperature calibration.

[Comparison and zoom](01_warming_primary_comparison.png) ·
[Rates and counts](transition_band_rates.csv)

## 2. Primary warming event, native resolution

Time: Nov 28, 06:20:10.207357 EST (11:20:10.207357 UTC).
Raw diode row:

| Ch1 | Ch2 | Ch3 | Ch4 |
|---:|---:|---:|---:|
| 929.410 mV | 315.102 mV | 929.516 mV | 336.195 mV |

The previous valid sample has X=0.1930 mV; the selected event row is
0.2130 mV ~2.000 s later; the next is 0.2116 mV. X remains near
0.211 mV for the next minute. The abrupt rise is resolved within one
nominal sample interval (two seconds), not a measurement of the
intrinsic transition duration. Temperature and lock-in queries are
sequential within a row rather than exactly simultaneous.

Using 30-second windows on either side, excluding the event row:

| Quantity | Before | After | Change |
|---|---:|---:|---:|
| Median X | 0.1919 mV | 0.2111 mV | +19.2 µV (+10.0%) |
| X individual-reading SD | 0.668 µV | 0.600 µV | descriptive spread |
| Median Y | 0.0600 mV | 0.0600 mV | 0 µV |
| Magnitude hypot(X,Y) | see CSV | see CSV | +18.37 µV |
| Provisional sample median T | 116.95 K | 113.63 K | −3.32 K |
| Provisional base plate median T | 97.453 K | 97.582 K | +0.130 K |

The step is far larger than nearby short-term voltage variability and
is also present in magnitude. Pure phase rotation of a fixed-amplitude
signal cannot explain it. A linear trend and discontinuity fitted to
the 30-second-per-side interval gives an X step of 18.66 µV and residual
SD 0.658 µV. There is no independent statistical claim of a transition:
we selected the event after inspecting the data and cannot exclude
systematic changes.

### Important distinction: warming run versus local sample reading

Although the apparatus is in its overall warm-up, the ch2 voltage is
increasing locally at this exact event, so the *provisional sample
temperature estimate decreases*. It changes from 116.01 K in the row
before the step to 115.50 K at the step, then 114.86 K one row later.
Within ±30 seconds around it, the estimated sample temperature spans
112.41–117.57 K, while the base plate rises smoothly through 97.52 K.
The ch2/ch4 pair moves together. The local ch2 behavior could reflect
a real thermal excursion or an electrical/thermometry disturbance.
It is therefore not an unambiguous observed crossing on an increasing
sample-temperature axis. This distinction is important when interpreting
the direction of the voltage change.

The event is still the strongest sustained positive-voltage step near
the expected range on the warming branch. It is useful evidence and
worth featuring, without assuming it definitively identifies Tc.

[Native-resolution figure](02_candidate_native_resolution.png) ·
[Raw diode close-up](03_candidate_raw_diodes.png) ·
[Raw event rows](candidate_raw_rows.csv)

## 3. Systematic search of nearby warming steps

To avoid relying on a single visually chosen feature, scan all valid
warming rows whose current estimated sample temperature is 100–125 K.
This wider interval includes the cold-anchor sensitivity margin.
Compare medians of 15 consecutive valid readings immediately before
and after each candidate boundary (roughly 30 s per window), rank
positive changes, and retain six separated by at least two minutes.
Unlike an independent planned detection test, this is exploratory.

| EST Nov 28 | Provisional sample K | Raw ch2 mV | X before → after (mV) | Rise (µV) | Sample median T change across windows |
|---|---:|---:|---:|---:|---:|
| 06:20:10 | 115.50 | 315.102 | .1920 → .2112 | 19.2 | −3.22 K |
| 06:13:30 | 119.15 | 309.333 | .1992 → .2158 | 16.6 | −3.42 K |
| 06:08:00 | 112.99 | 319.083 | .1808 → .1892 | 8.4 | +1.85 K |
| 05:41:00 | 106.33 | 329.642 | .1872 → .1942 | 7.0 | −1.98 K |
| 06:05:28 | 106.91 | 328.712 | .1744 → .1800 | 5.6 | −0.49 K |
| 06:10:40 | 124.56 | 300.754 | .1892 → .1944 | 5.2 | +7.90 K |

The 06:08 event near 113 K is the largest ranked rise with a positive
sample temperature change across its pre/post windows. It has the
expected overall sign (increasing X on warming), but the preceding
voltage interval contains fluctuations/spikes: pre/post X SDs are
6.57 and 1.23 µV, compared with its 8.4 µV step. It is less clean
electrically than the primary 115.5 K step. In this event the indicated
sample temperature is also not strictly monotonic at each row.
The 06:20 event is thus the clearest electrical step; the 06:08 event
is a useful secondary candidate with a more compatible local thermal
trend. Report both as evidence of structure in the expected region,
not separate confirmed phase transitions.

[Compare both events](05_compare_near_transition_events.png) ·
[Ranked candidate table](near_transition_warming_candidates.csv)

## 4. Uncertainty and sensitivity of the warming interpretation

### Voltage step robustness

For equal time windows 10–120 seconds each side, excluding the event row,
median X increase ranges **18.1–19.5 µV**, about 9.4–10.2%.
Local piecewise linear fits (30–120 s each side allowing different
pre/post slopes) give 18.66–20.03 µV. These are analysis-window sensitivity
ranges, not formal standard errors. Y remains within ~0.2 µV in these
median comparisons. The data therefore support a robust ~19 µV upward
electrical step independent of a chosen temperature map.

Sample current is not logged. If the earlier 79.8 mA current check
applied with unity gain and correct reference phase, a 19.2 µV step
would be a resistance change of 0.241 mΩ. This is a conditional
illustration, not a measured resistance change or a verified zero
resistance. No sample dimensions or current uncertainty available.

[Window sensitivity](step_window_sensitivity.csv) ·
[Piecewise fits](local_piecewise_fit.csv) ·
[Sensitivity and trends](04_sensitivity_and_rates.png)

### Temperature reference sensitivity

Refitting the same handout equation using each 10-minute interval from
long-run hours 1.5–5, all assigned nominal 77 K, yields:

| Candidate | Default estimate | Cold-window sensitivity range |
|---|---:|---:|
| 06:20 strongest step | 115.50 K | 111.02–125.31 K |
| 06:08 locally warming candidate | 112.99 K | 108.45–122.93 K |

These ranges overlap the laboratory's expected Bi-2223 scale near 110 K.
They do not represent a measured confidence interval or absolute
temperature error bar. Unknown sample equilibrium, sensor identity,
nonlinear model validity and thermodiode readout errors may produce
additional systematic errors. Current calibration retains fixed
c3=.405 rather than tuning to a literature Tc. Prior exploration
shows that choosing c3 to force the major early drop to 110–115 K
on ch2 would break monotonicity. The current conclusions therefore
do not depend on doing so.

[All candidate cold-window scenarios](candidate_cold_window_sensitivity.csv)

## 5. How I would write the results

"The primary analysis used the warming branch, which traversed the
nominal transition-temperature region much more slowly than the cooling
branch (base plate trend approximately +14.6 versus −111 K/h).
A distinct upward change in the in-phase sample voltage of about
19 µV was observed at a provisional sample temperature of 115.5 K.
A separate smaller positive change was observed at about 113 K.
These observed features are consistent in temperature scale with a
possible Bi-2223 transition during warming. However, the sample
temperature fluctuated locally, the sample's cold calibration assumed
equilibrium with LN2, and the electrical signal did not recover its
original normal-state amplitude. We therefore identify candidate
transition features rather than claim a precisely measured critical
temperature."

Cooling is used as comparison and for understanding thermal lag.
The major early cooling drop is recorded separately; an expected
sharp decrease is not resolved in the 100–115 K cooling band.
A slower warming sequence is a sound choice for the primary analysis,
but it does not eliminate systematic uncertainty or establish that
every voltage increase has superconducting origin.

## Reproduction and files

The full raw readings and fixed-log calibration have not changed.
Five figure sets in PNG, PDF and SVG; six analysis CSVs plus JSON
summary; [gallery](report.html). Reproduce from the repository root:
```sh
uv run --no-project --with pandas --with numpy --with matplotlib python results/nov27-28-analysis/recalibrated/warming-primary/analyze_warming.py
```
