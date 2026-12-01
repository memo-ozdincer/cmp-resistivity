# Recalibration from the actual Nov 27–28 experiment

## Observed voltage changes — raw event account

Chronological list of the selected early steps, all eight previously ranked warming rises, and additional sustained drops of at least 0.030 mV found by a 15-reading median-window scan within each run. Repeated candidates for the same event are represented once; adjacent opposite-direction steps remain separate. Before/after X values are window medians; the four diode voltages and the two provisional temperatures are the **same recorded row at the listed time**, not window medians. Times are Toronto EST. These are observations, not assigned superconducting transition points.

| Date / time (EST) | Observation | X before → after (mV) | ΔX (mV) | Ch1 raw (mV) | Ch2 raw (mV) | Ch3 raw (mV) | Ch4 raw (mV) | Ch1 provisional (K) | Ch2 provisional (K) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nov 27 10:48:52 | Room-temperature drop | 1.4688 → 0.6176 | -0.8512 | 431.555 | 28.209 | — | — | 296.64 | 296.76 |
| Nov 27 10:52:31 | Room-temperature recovery | 0.6088 → 1.4104 | +0.8016 | 431.495 | 28.465 | — | — | 296.67 | 296.60 |
| Nov 27 11:16:24 | Cooling drop | 1.2606 → 0.8246 | -0.4360 | 801.326 | 205.046 | 989.058 | 417.690 | 148.73 | 185.01 |
| Nov 27 11:19:34 | Cooling rebound near overload | 0.8124 → 0.9207 | +0.1083 | 833.721 | 231.526 | 989.274 | 453.072 | 135.77 | 168.28 |
| Nov 27 11:20:48 | Additional voltage drop | 0.8880 → 0.8540 | -0.0340 | 844.689 | 244.850 | 989.307 | 422.742 | 131.39 | 159.86 |
| Nov 28 06:20:10 | Warming step near 98 K | 0.1919 → 0.2111 | +0.0192 | 929.410 | 315.102 | 929.516 | 336.195 | 97.52 | 115.50 |
| Nov 28 06:55:36 | Warming rise | 0.1942 → 0.2106 | +0.0164 | 907.214 | 263.155 | 907.457 | 283.425 | 106.39 | 148.30 |
| Nov 28 07:41:42 | Warming rise | 0.1876 → 0.2062 | +0.0186 | 879.842 | 269.376 | 880.206 | 289.224 | 117.33 | 144.38 |
| Nov 28 09:58:20 | Warming reverse step near 147 K | 0.1871 → 0.2059 | +0.0188 | 805.652 | 208.807 | 806.289 | 229.134 | 147.00 | 182.63 |
| Nov 28 14:22:40 | Warming rise | 0.1326 → 0.1724 | +0.0398 | 683.336 | 82.809 | 684.737 | 95.269 | 195.92 | 262.25 |
| Nov 28 19:30:09 | Warming rise | 0.1326 → 0.1728 | +0.0402 | 580.411 | 47.827 | 582.752 | 53.671 | 237.09 | 284.36 |
| Nov 28 19:56:07 | Warming rise | 0.1568 → 0.1806 | +0.0238 | 573.424 | 48.262 | 575.818 | 53.684 | 239.88 | 284.08 |
| Nov 28 21:53:31 | Warming rise | 0.1260 → 0.1546 | +0.0286 | 544.985 | 38.564 | 547.650 | 42.751 | 251.26 | 290.21 |
| Nov 28 21:55:37 | Additional voltage drop | 0.1566 → 0.1248 | -0.0318 | 544.519 | 39.371 | 547.203 | 43.747 | 251.45 | 289.70 |

Ch1 is the reported base plate, ch2 the reported sample; ch3/4 identities are unverified. — means not logged. The complete CSV includes exact X and Y at the event, UTC-offset timestamp, run ID, row index, and window method. The six overload-flagged rows are separately listed; transient saturation is not a physical voltage-step measurement. The intermediate 10:52:08 room-temperature rebound had instantaneous X=2.2036 mV, Y=0.5422 mV and settled near 0.88 mV before the later recovery. Ch4 spiked to 629.906 mV at 11:18:12 (X=0.8256 mV, Y=0.0580 mV). User recalls unplug/replug actions; exact times are unknown.

### How the provisional temperatures were calculated

| Sensor | Warm mean at 296.65 K (23.5 °C) | Cold mean assigned 77 K | c1 (mV) | c2 (mV/K) | fixed c3 (mV) |
|---|---:|---:|---:|---:|---:|
| Ch1 base plate | 431.539426 mV | 980.758784 mV | 1174.859613 | 2.497942705 | 0.405 |
| Ch2 sample | 28.382385 mV | 376.130986 mV | 499.604690 | 1.580707301 | 0.405 |

Handout equation: V(T) = c1 − c2 T − c3 ln(T/1 K). Fit c1 and c2 to each pair of reference means, holding c3=0.405 mV from the supplied original code (two known temperatures cannot fit three independent coefficients). Numerically invert for positive T. Warm references: 338 valid pre-LN₂ readings before 10:54:29 EST Nov 27. Cold references: 1,800 valid readings from hours 4–5 of the long run (15:03:56–16:03:54 EST). Cold reference equilibrium is assumed for both sensors; ch2 varies by 9.03 mV SD in that window. This is why temperatures are provisional. Ch3 and ch4 lack recorded room-temperature anchors and are not calibrated. Extrapolated temperatures are retained and flagged.

The major cooling drop and matching warming increase occur at raw ch2 voltages 205.046 and 208.807 mV, respectively; these are observations independent of temperature calibration. The separate first warming rise has ch2=315.102 mV and provisional T≈115.5 K. No step has been forced to match the expected Tc.

## Primary result: slow warming analysis

[Warming-first analysis](warming-primary/NOTES.md) is the preferred interpretation for the lab report.
The base plate crosses 100–115 K approximately 7.6 times more slowly on warming.
The strongest near-transition warming step is +19.2 µV at provisional 115.5 K;
a secondary +8.4 µV event occurs near 113 K. The 115.5 K step is robust against
window choice but the local sample-temperature estimate falls during it; the
113 K event has a locally rising sample trend across surrounding windows.
These are candidate features with unresolved absolute calibration and electrical
systematics, not confirmed Tc measurements.


[Full raw event CSV](raw_event_account.csv) · [Overload rows](overload_events.csv)

This supersedes the original provisional temperature axis **for this analysis**.
All 63,671 uploaded real readings remain in the merged recalibrated data,
with the old temperature columns retained for comparison. Voltage measurements
are unchanged. The new profile is selectable in the logger; the earlier
default profile is retained for reproducibility of historical work.

## Reference selection and model

The user confirmed that the early hold before liquid nitrogen was added was
room temperature, approximately 23.5 °C (296.65 K). Select valid measurements
before 10:54:29 EST (15:54:29 UTC), spanning the first three saved runs.
This excludes the later onset of cooling. For the cold reference, select
long-run hours 4–5 (15:03:56–16:03:54 EST), when the base plate was near its
maximum diode voltage and changing very slowly. Assign both identified
sensors nominal 77 K for the requested two-reference calculation, conditional
on equilibrium. The sample channel has appreciable variability during this
interval, so its 77 K assignment is much weaker than the base plate assignment.

| Sensor | Warm n | Warm mean (mV) | Warm SD (mV) | Cold n | Cold mean (mV) | Cold SD (mV) |
|---|---:|---:|---:|---:|---:|---:|
| Ch1 base plate | 338 | 431.539426 | 0.014596 | 1800 | 980.758784 | 0.009306 |
| Ch2 reported sample | 338 | 28.382385 | 0.635436 | 1800 | 376.130986 | 9.034599 |

Reference mean, median, extrema, timestamps and SD are in
[reference_statistics.csv](reference_statistics.csv). Electrical quality flags
are excluded in reference selection for consistency; no overload is interpreted
as a temperature reference. Warm interval contains explicit acquisition gaps.

The [course handout](../../../docs/handouts/cmp-lab-handout.pdf), section 4.1,
gives a three-coefficient model:

V(T) = c1 − c2 T − c3 ln(T / 1 K).

Two known temperatures cannot determine three independent coefficients.
The [supplied original calibration code](../../../backups/original/temp_calibration.py)
uses a fixed c3=0.405 mV. Adopt that value, fit c1/c2 simultaneously for
each sensor, and invert the monotonic equation numerically. This implements
the handout model with an explicit additional assumption. It is not a
three-independent-temperature calibration.

| Sensor | c1 (mV) | c2 (mV/K) | fixed c3 (mV) |
|---|---:|---:|---:|
| Base plate | 1174.859613 | 2.497942705 | 0.405 |
| Sample | 499.604690 | 1.580707301 | 0.405 |

Reference endpoints checked to <1e-8 K in software. The log term makes a
small difference compared with the linear fit using the same references.
The important change is the new sample cold voltage: **376.13 mV**, not the
historical approximate 619 mV. Neither anchor is forced to make any voltage
step coincide with the expected superconducting temperature.

Temperature data outside the anchors are extrapolated rather than blanked.
The base plate minimum is approximately 76.995 K; sample estimates extend
to 52.87 K. The latter does not show real cooling below LN2: it reveals
that the sample voltage sometimes exceeds its assigned cold-reference
mean and that a quiet common 77 K state for ch2 is not established.

## Are ch1 and ch2 correctly identified? What are ch3 and ch4?

The handout specifies three thermodiodes: one close to LN2, one on the
copper base plate and one on the copper plate attached to the sample.
Four SIM922 readings are present in the long run. No physical trace of
the four channels was supplied. The observed order and shapes support
the following hypotheses, not definite relabelling:

| Channel | Evidence | Most plausible interpretation |
|---|---|---|
| 1 | ~431.54 mV at room temperature, gradual cooling, stable ~980.76 mV cold plateau; follows ch3 later | Base plate plausible, in agreement with user identification |
| 2 | ~28.38 mV warm, cools later than ch1; variable ~376 mV during late cold hold | Sample location plausible from lag; absolute voltage unusually low for the handout's expected 77 K diode voltage ~990 mV. Sensor/readout or wiring requires checking. |
| 3 | Already 988.128 mV at long-run start while ch1=572.482 mV and ch2=49.265 mV; stable near 990.6 mV cold; tracks ch1 warming closely | Strong candidate for LN2 reservoir diode, due to fastest apparent cooling and ~990 mV plateau |
| 4 | Starts at 388.798 mV, cold hold mean 406.18 mV, last 10 min median 46.30 mV; strongly correlated with ch2 (r≈0.984 over run) but initially very different | Unidentified; could be a separate sample-associated or alternate measurement path, not established from correlation |

Ch3 and ch4 were first logged at 11:03:56 EST, after cooling had already
begun. No measured 23.5 °C warm anchor exists for them. Late warm-up does
not return the base plate to room temperature. It would be circular to
assign both channels the ch1/ch2 curves simply because some traces resemble
each other. Therefore they remain raw voltages and nominal instrument
readings, and the graphs explicitly label them unidentified. The most
useful verification is to trace the actual thermodiode connections with
the TA and obtain independent room/cold references for each.

A connection disturbance is plausible: the user recalls unplugging and
replugging during the session. The earliest room-temperature drop and
recovery, including overloads, were at practically unchanged measured
temperature. Ch4 has a short spike to 629.906 mV at 11:18:12 EST
(nearly two minutes after the early cooling drop), while ch2 was 222.04 mV,
ch3 989.3 mV and X 0.8256 mV. This is not a stable cold reference.
The long-run overload at 11:19:36 EST is another separate event.
See Figure 09. These may be connection disturbances, but times of actual
unplug/replug actions were not recorded, so no causal label or automatic
data deletion is justified. Use the marked raw and valid electrical rows
for comparison. The original 619 mV historical observation came from a
different run and should not override the consistent reference here.

## What happens to the abrupt voltage features?

Same physical rows as the prior analysis, now recalculated using measured
anchors. Times below are the selected candidate event times, not the mean
temperature over a pre/post window.

| Event | Base plate K (new) | Sample K (old) | Sample K (new) |
|---|---:|---:|---:|
| Nov 27 10:48:52 room-temperature drop | 296.64 | 296.60 | 296.76 |
| Nov 27 10:52:31 room-temperature recovery | 296.67 | 296.51 | 296.60 |
| Nov 27 11:16:24 major cooling drop | 148.73 | 230.87 | 185.01 |
| Nov 28 06:20:10 warming step (+19.2 µV) | 97.52 | 189.96 | **115.50** |
| Nov 28 06:55:36 warming step (+16.4 µV) | 106.39 | 209.27 | 148.30 |
| Nov 28 09:58:20 matching warming step | 147.00 | 229.47 | 182.63 |

The recalibrated sample now crosses the literature transition search band
(100–115 K) during cooling and warming, unlike the earlier 619 mV profile.
The 06:20 warming step moves to approximately 115.5 K, close to the expected
Bi-2223 scale (~110 K, see parent analysis literature references).
This is a reasonable candidate to highlight in the report. Figure 07
expands the warming trace on both revised temperature axes.

The main large cooling drop remains ~185 K on the new sample axis.
The matching reverse step remains ~183 K. Their absolute temperatures
are substantially above the literature region. Their similar raw sample
diode voltages (205.046/208.807 mV) retain meaningful correspondence
independently of the particular monotonic calibration. However, the
room-temperature control observation proves that sharp electrical changes
can occur without cooling; the larger cooling drop and smaller warming
rise cannot be claimed as confirmed superconductivity. The small warming
feature near 115.5 K may be a different event from the matching ~183 K
step. Neither reaches or restores a measured zero-resistance transition.

## Calibration uncertainty and sensitivity

The base plate voltage repeatability is excellent, whereas the sample
voltage varies by ~9 mV SD even in the chosen cold window. Local voltage
sensitivity from the handout model is:

dT/dV = −1/(c2 + c3/T).

Near 77 K this gives about −0.399 K/mV (base plate) and −0.630 K/mV (sample).
The cold sample spread of 9.03 mV corresponds to about 5.7 K of local
model-temperature spread, not absolute temperature uncertainty. It includes
drift and possible connection effects. Dividing SD by sqrt(n) would not
produce a justified total uncertainty because serial correlation and
systematic anchor errors dominate.

To assess window choice, refit using each nonoverlapping 10-minute cold
interval from 1.5 to 5 h, keeping warm anchor and c3 fixed.
These are sensitivity scenarios, not confidence intervals:

| Event | Base plate K range | Sample K range |
|---|---:|---:|
| Major cooling drop | 148.32–148.73 | 182.24–191.06 |
| Warming feature near expected region | 96.97–97.52 | 111.02–125.31 |
| Matching later warming step | 146.58–147.00 | 179.81–188.81 |

Even with alternative observed cold windows, the major cooling step does
not move into the expected Bi-2223 temperature band. The small 06:20
warming step remains compatible with the upper end of that band under some
choices. This is more promising than the previous calibration but not an
independent measurement of Tc. For an absolute uncertainty, independently
verify thermometer temperature, diode locations and coefficient c3/model
accuracy; use covariance-aware propagation of the shared calibration
coefficients, and account for thermal lag and possible connection changes.
An unlogged sample current still prevents a validated resistance or
resistivity figure. See the earlier complete uncertainty treatment in
[legacy uncertainty notes](../legacy/NOTES.md).

## Reproduction

- Profile: [nov27-measured-anchors.json](../../../calibrations/nov27-measured-anchors.json).
- [Combined recalibrated CSV](combined_recalibrated.csv.gz) preserves raw
  voltages, old temperatures, and adds base_plate_new_K/sample_new_K.
- [Coefficients](coefficients.csv), [reference statistics](reference_statistics.csv),
  [event locations](event_temperatures.csv), [cold-window sensitivity](cold_window_sensitivity.csv).
- [Graph gallery](report.html) contains nine figures (PNG/PDF/SVG).
- Recreate from repository root:
  `uv run --no-project --with pandas --with numpy --with matplotlib python results/nov27-28-analysis/recalibrate_from_run.py`.
- Future logger use (after updating and confirming applicability):
  add `--calibration-file calibrations/nov27-measured-anchors.json` to the normal
  collection command. The profile supports the handout log model with
  extrapolation. No old raw files or hardware settings have changed;
  the legacy default remains available unmodified.

## Further calibration and sensor exploration

[Read the exploratory fits and all-four-channel investigation](exploration/NOTES.md).
The current measured-anchor calibration is retained; alternative c3 and channel
fits are explicit sensitivity scenarios.
