# LEGACY — Nov 27–28 analysis using superseded temperatures

**New calibration:** see [measured-anchor log-model analysis](../recalibrated/NOTES.md) and [revised graphs](../recalibrated/report.html). The older temperatures below are retained as historical comparisons; use the new data for the updated temperature estimates.

Prepared 30 November 2026. All five real Windows run snapshots are frozen in
[raw/](../raw/), with source commit, paths and SHA-256 verification. Synthetic
test uploads are excluded. The longest run is the primary cooling/hold/warming
analysis; earlier restarts are included separately so no missing interval is
silently reconstructed.

## Full GitHub history audit and morning restarts

The user clarified that the full experiment includes all morning restart
segments, beginning with the first real GitHub upload. We audited every
distinct historical snapshot on main, not just the latest file listing.
432 unique snapshots: 425 real, seven synthetic. Every historic real CSV
is a byte-for-byte prefix of one of the five frozen final CSVs. No additional
real run filenames or missing uploaded records were found. This verifies
uploaded data completeness, not readings that never reached GitHub.

| Run | Start EST Nov 27 | End EST | Rows |
|---|---|---|---:|
| 1 | 10:45:49 | 10:45:49 | 1 |
| 2 | 10:47:53 | 10:50:09 | 137 |
| 3 | 10:50:18 | 10:53:43 | 206 |
| 4 | 10:54:29 | 11:03:47 | 558 |
| 5 | 11:03:56 | Nov 28 21:56:15 | 62,769 |

Exact restart gaps: 123.346, 9.088, 45.903 and 9.201 seconds.
Combined session starts with the initial warm reading and spans ~35.17 h.
All 63,671 rows are sorted by UTC timestamp; no duplicates. Original sample
indices and run-relative times retained; new session_elapsed_s measures
time from the first uploaded reading, preserving gaps.

The morning zoom resolves an important detail: the 10:48:52 room-temperature
voltage drop persists into run 3, then the voltage rises again and reaches
~1.38 mV before substantial cooling begins. The 11:16:24 cooling step is
distinct. Consequently the first drop is not evidence of a low-temperature
transition based on the recorded temperatures. The matched later cooling and
warming events still merit discussion, with calibration/current limitations.

- [Combined session CSV (gzip)](data/combined_session.csv.gz)
- [Full history audit](data/github_history_audit.json)
- [425 real and 7 simulated snapshot audit rows](data/github_snapshot_history.csv)
- [Restart gap table](data/restart_gaps.csv)
- [Entire session plot](figures/17_combined_session.png)
- [Morning restart zoom](figures/18_morning_restarts_zoom.png)
- [All-run voltage-temperature plot](figures/19_combined_voltage_temperature.png)

Reproduce: audit_history.py audits the origin/main history;
combined_session.py reads the already merged dataset and produces the three
plots and combined CSV. Both scripts are independent of Windows acquisition.

## Early sharp voltage steps — additional review

The user recalled seeing a sharp fall at the very beginning. A full-resolution
search across **all five** real snapshots identified two clear steps, which
were not adequately represented in the original overview/100–115 K zoom.

| Event (Toronto EST, Nov 27) | X before | X shortly afterward | Indicated base plate T | Indicated sample T |
|---|---:|---:|---:|---:|
| 10:48:52, early run 154752 | 1.4682 mV | 0.6468 mV one second later | 297.30 K | 296.60 K |
| 11:16:24, long run 160355 | 1.2600 mV | 0.8740 mV two seconds later | 149.09 K | 230.87 K |

The first step is approximately 56% within two one-second samples, with
almost no simultaneous indicated temperature change. The second step is
approximately 31% in four seconds; within another ~20 seconds it settles
near 0.83 mV (34% below the preceding value). Both steps are sustained in
the following rows and marked OK. Y remains near its earlier baseline
after brief transients. The second event occurs ~12.5 minutes after the
long-run start, before the separately recorded overload at 11:19:36.
Neither indicated sensor temperature is near 100–115 K at these steps;
Ch3 is ~989.1 mV at the second event but its identity is unknown.

These are genuine abrupt electrical observations, not just smooth
cooldown drift. No event markers or continuous measured current are
available to establish cause. A setting/current/contact change or a
misidentified/lagging thermometer is possible. Ask whether current,
phase, wiring or cooling operations changed at those exact times.
Do not label either event Tc solely from the sharpness of the voltage step.

[Full-resolution comparison](figures/14_early_abrupt_drops.png) and
[event rows](data/early_event_rows.csv) preserve the points. Reproduce using
python results/nov27-28-analysis/legacy/early_events.py after analyze.py.

## Full-resolution warming step search

Following the early-drop review, a systematic search compared the median of
15 valid consecutive readings before and after each candidate boundary
(about 30 seconds per window), retaining the eight largest rises separated
by at least 0.12 h. The [candidate CSV](data/warming_step_candidates.csv)
contains all eight, with times, temperatures, before/after medians and
relative change. The candidate boundary is a window statistic rather than
the exact single-sample change time.

Especially interesting: at 06:20:10 EST Nov 28, base plate 97.75 K,
sample 189.96 K, X rises 0.1920 to 0.2112 mV (+19.2 µV, 10%).
At 06:55:36 EST, base plate 106.64 K, sample 209.27 K, a smaller
+16.4 µV rise occurs. The biggest warming rise is +40.2 µV at
237.64 K base plate, far above the expected transition.

**A reverse-direction step near the earlier cooling event temperatures also
exists:** at 09:58:12 EST (candidate boundary), base plate 147.32 K and
sample 230.73 K, median X rises 0.1850 to 0.2048 mV (+19.8 µV).
The visible step occurs ~09:58:20. The early cooling event had base plate
149.09 K and sample 230.87 K. This is an intriguing correspondence in
both indicated temperatures, but the warming rise is only about 5% of the
roughly 386 µV initial cooling drop. Ch3 voltages differ substantially
(about 806 mV warming versus 989 mV cooling). The same electrical state
is not recovered, and no independently established sample Tc or current
is available. The two events are candidates for further interpretation,
not a confirmed reversible superconducting transition.

[Warming step search](figures/15_warming_step_search.png) and
[matched-temperature event comparison](figures/16_matched_temperature_steps.png).
Both use unsmoothed voltage data; dashed lines on Figure 15 represent window
medians. Reproduce using warming_events.py after analyze.py.

## Quantitative analysis of all early drops and recoveries

A further analysis of the combined session uses explicit short pre/post
windows (see [event statistics](data/drop_event_statistics.csv)).
These medians characterize settled readings around each abrupt change,
rather than relying on a single sample. The selected windows are recorded
in the CSV, together with sample counts, X/Y, magnitude, phase, both
temperature estimates, extra raw diode voltages and within-window SDs.

| Event | Local time | Median X before → after (mV) | Change |
|---|---|---:|---:|
| Room-temperature drop | Nov 27 10:48:52 | 1.4688 → 0.6176 | −58.0% |
| Room-temperature recovery | Nov 27 10:52:31 | 0.6088 → 1.4104 | +131.7% |
| Cooling drop | Nov 27 11:16:24 | 1.2606 → 0.8246 | −34.6% |
| Warming step near 98 K | Nov 28 06:20:10 | 0.1919 → 0.2111 | +10.0% |
| Warming reverse step near 147 K | Nov 28 09:58:20 | 0.1871 → 0.2059 | +10.0% |

### Room-temperature control observation

The first large drop occurs near 297.30 K base plate and 296.59 K sample.
The low voltage persists through the restart into the next run, then
recovers in two stages around 10:52:08 and 10:52:31. Five overload-flagged
rows occur during this recovery at 10:52:20 and 10:52:27–30, including
readings reaching ±6 mV. The subsequent X is near 1.41 mV while both
temperature estimates remain near room temperature. This establishes that
large abrupt electrical changes were possible without substantial indicated
temperature change. It is an empirical counterexample to interpreting every
sharp voltage step as a superconducting transition. No contemporaneous
event note identifies the cause. The restarts themselves do not explain
the initial drop, which occurred within a continuous segment.

[Figure 20](figures/20_room_temperature_drop_recovery.png) shows both the
normal-signal scale and a separate panel retaining overloads at full scale.
The entire combined dataset has six overload-flagged rows (five in run 3,
one in run 5) and one interrupted row; no such row is removed from raw data.

### Cooling event, reverse event and phase

The cooling step's settled magnitude hypot(X,Y) falls from 1.2618 to
0.8267 mV, almost the same fractional reduction as X. Y medians change only
0.0544→0.0582 mV, and computed phase changes 2.47→4.04 degrees. The
room-temperature step also changes magnitude 1.4698→0.6205 mV. Thus a pure
reference-axis rotation of a fixed-amplitude signal cannot account for the
changes. This does not identify their physical cause: actual current,
contact configuration, instrument gain, and sample impedance remain possible
contributors. The cooling step is much larger than the corresponding warming
rise near the same indicated temperatures (−436 µV versus +18.8 µV in these
settled windows, ~4.3% recovery). The exact near-step temperatures were
reported in Figure 16; window-median temperatures naturally differ because
the apparatus is changing temperature across the windows. The matching
indicated temperatures are interesting, but not a calibrated Tc.

### Instrument settings and repeatability

All five run metadata records give identical initial lock-in settings:
37 Hz, 0.800004 V oscillator amplitude, 2 mV sensitivity, 0.2 s time
constant, 0° reference phase, A-only input. The last run adds diode
channels 3 and 4; earlier runs log ch1/2 only. See
[settings comparison](data/initial_settings_comparison.csv). This rules
out a difference in the *recorded initial* lock-in configuration as an
explanation between runs, but settings were not continuously recorded;
current monitor was not logged, so a load/current change is not excluded.

Pre/post X standard deviations are descriptive spread, not confidence
bounds. Around the long-run cooling event they are 0.614 and 1.562 µV,
respectively, much smaller than the 436 µV step. Around the 147 K
warming event they are 1.689 and 0.980 µV, also smaller than the 18.8 µV
increase. These events therefore stand out above local variability.
A statistical test against random noise is not sufficient to establish
a superconducting interpretation in the presence of systematic changes.
The next investigation should compare the raw diode voltages and current
monitor, any apparatus actions around 10:48, 10:52 and 11:16, and the
physical sensor map. The observed drops/recoveries should be reported,
with the candidate thermal transition separated from unverified causation.

Reproduce this analysis using drop_analysis.py after combined_session.py.

## Findings for the lab report

**The electrical signal decreases substantially during cooling and the cold hold,
but fails to return to its initial value during warming. A small warming feature
near 95–110 K on the base plate axis is visible; it is not a demonstrated
superconducting transition.** The sample diode's *current provisional* calibration
places its coldest reading at 153.04 K, far above the nominal Bi-2223 transition
region. Current was not independently logged, and the physical sensor mapping
and calibration must be checked. This does not prove the sample never actually
became superconducting; it means these records cannot establish that it did.

The course handout identifies the intended sample as Bi2Sr2Ca2Cu3O10+x
(Bi-2223). Literature offers a comparison, not a measured Tc for this sample:
a study reports 102 K for as-grown crystals and 110 K after annealing
([single-crystal growth and characterization, Physica C, 2002](https://www.sciencedirect.com/science/article/pii/S0921453402012716)).
A separate single-crystal study reports Tc near 110 K
([Physical Review B 67, 052202](https://doi.org/10.1103/PhysRevB.67.052202)).
We therefore use 100–115 K as a visual search window, not an uncertainty
interval, exact accepted Tc, or fitted transition width.

## Acquisition inventory and timing

| Segment (start UTC filename) | Rows | Metadata status |
|---|---:|---|
| 154548 | 1 | Running snapshot |
| 154752 | 137 | Interrupted |
| 155017 | 206 | Interrupted |
| 155428 | 558 | Interrupted |
| 160355 | 62,769 | Error |
| Total | 63,671 | Five real snapshots |

Long run: Nov 27 11:03:56 to Nov 28 21:56:15 Toronto time, 34.872 h.
62,768 rows marked OK, one overload. Actual median interval 2.000 s, median
query duration 1.551 s, maximum gap approximately 4 s. Although requested period
was 1 s, sequential reading of four diode channels plus lock-in queries takes
longer; the scheduler skips missed deadlines. Recorded settings (initial only):
37 Hz, oscillator amplitude 0.800004 V, 2 mV sensitivity, 0.2 s time constant,
A-only voltage input, reference phase 0. The 2 mV full scale is dramatically
lower than the previous 500 mV setting. This improves digital readout detail but
does not establish instrument accuracy or proper wiring.

The lone overload was at 11:19:36 EST on Nov 27 (X=6.000 mV, Y=3.841 mV),
excluded from quantitative electrical comparisons. The raw record is retained.
The terminating error was **Windows WinError 5 (Access denied) replacing the
metadata JSON temporary file**, not a lock-in timeout. Last saved measurement
was marked OK. A transient file sharing conflict is plausible; the precise
cause was not established. Future acquisition should address metadata replacement
retry/concurrent reader compatibility before another multi-day run. No Windows
software or hardware was modified during this analysis.

## Thermal phases and possible transition

Use elapsed time within the longest run. Operational phase boundaries:
initial cooling ends at the first base plate temperature ≤78 K (1.463 h);
cold hold ends at its last ≤78 K reading (17.425 h); warming thereafter.
This labels a temperature regime, not independently logged heater or LN2 events.
The cold-hold label can include small fluctuations above the threshold.

| Phase | Valid rows | First 5-minute median X | Last 5-minute median X |
|---|---:|---:|---:|
| Cooling | 2,633 | 1.3142 mV | 0.6364 mV |
| Cold hold | 28,732 | 0.6312 mV | 0.2020 mV |
| Warming | 31,403 | 0.1996 mV | 0.1392 mV |

Overall first-to-last median signal decreases about 89.4%. During ~16 h of
cold hold, the base plate changes little while X decreases about 68%. This
strong time dependence at roughly fixed indicated temperature is important:
a single-valued equilibrium electrical response versus base plate temperature
does not explain the observed trajectory.

### Cooling close-up

[Cooling zoom](figures/04_cooling_zoom.png) and
[comparison](figures/06_hysteresis_and_warming_detail.png) show a gentle decrease
in X through 100–115 K, then a larger decrease as the apparatus approaches
the cold hold. There is no abrupt fall to zero at the literature transition.
For the base plate temperature axis, median X values are:

| Temperature bin (K) | Cooling X (mV) | Warming X (mV) |
|---|---:|---:|
| 77–80 | 0.6429 | 0.2018 |
| 80–90 | 0.6863 | 0.1974 |
| 90–95 | 0.7216 | 0.1850 |
| 95–100 | 0.7279 | 0.2062 |
| 100–105 | 0.7356 | 0.2094 |
| 105–110 | 0.7590 | 0.2066 |
| 110–115 | 0.7706 | 0.1894 |
| 115–120 | 0.7937 | 0.1876 |

Bins contain valid readings from the operational cooling and warming phases
only; cold hold excluded. Within-bin counts and spreads are in the 1 K
bin CSV. The graph is not smoothed. The shape cannot be interpreted as a sharp
resistive transition in a sample whose actual temperature is unknown.

### Warming close-up

The expanded vertical scale reveals a modest rise from median 0.1850 mV at
90–95 K to 0.2094 mV at 100–105 K (about 13.2%); it falls back to 0.1894 mV at
110–115 K. There are other small steps and irregularities. The signal stays
around 0.2 mV, instead of recovering toward the cooling value of ~0.74–0.77 mV
at the same indicated base plate temperatures. This is a local bump, not a
sustained recovery. The difference at 100–105 K is 0.5262 mV, about 71.5%
below the cooling median. The apparent bump's temperature overlaps the
literature window on the **base plate axis only**. No valid Tc, transition
width, or 10–90% transition fit can be reported. Choosing an arbitrary
onset/zero criterion would give a misleading number.

## Sample temperature and all four channels

The live profile uses ordinary two-point interpolation/extrapolation:
T = Tw + (V-Vw)(Tc-Tw)/(Vc-Vw).
Base plate ch1: 433.188154 mV at 296.65 K, 981.166 mV at nominal 77 K.
Sample ch2: 28.08 mV at assumed 296.65 K, approximate 619 mV at nominal 77 K.
This matches the current v2 linear calibration, not the earlier range cutoff.
Reference provenance is described in the main [experiment notes](../../../NOTES.md).

| Channel | Observed range (mV), valid electrical rows | Interpretation |
|---|---|---|
| 1 | 544.379–980.771 | Base plate; estimate minimum 77.158 K |
| 2 | 36.833–414.433 | Reported sample; estimate minimum 153.039 K |
| 3 | 547.024–990.730 | Physical identity unknown; near expected cold plateau voltage |
| 4 | 40.372–629.906 | Physical identity unknown; higher maximum than ch2 |

Final base plate estimate 252.081 K, final sample estimate 292.433 K.
Ch2/ch4 raw voltages correlate strongly (Pearson r=0.984 across valid long
run; both evolve with time, so correlation does not prove sensor identity).
Ch3 follows a different, plateau-like trajectory with ~991 mV maximum.
Ch4 reaches approximately 630 mV, comparable to the earlier reported sample
cold value of 619 mV. This suggests a **specific mapping/calibration question**
worth tracing at the bench; it does not justify relabelling either sensor
or transferring calibration. The handout also expects a cryostat diode
and copper base plate separately, and describes lower sample voltage during
cooling. Determine diode identities from physical wiring and independent
temperature measurements. Compare all four channels in Figures 02 and 13.
The current ch2 estimate never enters 100–115 K on either branch. Thus the
primary temperature for a true sample transition has not been reliably
established. A base plate plot is useful as a proxy, but not sample R(T).

## Uncertainty and error analysis

### Measured repeatability and drift

Voltage variability evaluated in four 10-minute windows. Values below are
standard deviations of individual readings, not instrument absolute accuracy.
The data table includes first-difference SD/sqrt(2) (a short-timescale noise
proxy), SD of one-minute means, and fitted linear drift. The first difference
proxy assumes independent adjacent noise if interpreted as noise; filters and
thermal drift violate that assumption, so it is descriptive only.

| Window | Median X (mV) | SD X (mV) | Adjacent-difference proxy (mV) |
|---|---:|---:|---:|
| First 10 min | 1.2999 | 0.01787 | 0.000341 |
| Early cold (3 h) | 0.5070 | 0.00347 | 0.002176 |
| Late cold (16 h) | 0.2204 | 0.00657 | 0.000987 |
| Last 10 min | 0.1246 | 0.01320 | 0.004288 |

Each window contains 300 readings at roughly 2 s cadence. Variation includes
physical evolution and measurement noise. Do not report SD/sqrt(300) as an
absolute uncertainty: drift and correlation are important. 1 K bin medians
with 16th–84th percentile spread in Figure 10 describe observed variation,
not confidence intervals. The overload and any future flagged rows should
stay in raw records but not be included in low-signal statistics.

### Temperature propagation

For t=(V−Vw)/(Vc−Vw), k=(Tc−Tw)/(Vc−Vw), T=Tw+t(Tc−Tw).
Independent standard-uncertainty propagation, *if* the inputs were known:

u(T)^2 = (k u(V))^2 + [k(1−t)u(Vw)]^2 + [kt u(Vc)]^2
         + [(1−t)u(Tw)]^2 + [t u(Tc)]^2.

The derivatives are signed: dT/dV=k, dT/dVw=−k(1−t),
dT/dVc=−kt, dT/dTw=1−t, dT/dTc=t.
For correlated references add covariance cross terms; calibration coefficients
are shared across rows, not independent noise for each reading.
Base plate |k|=0.40084 K/mV, sample |k|=0.37171 K/mV.
A 1 mV voltage uncertainty alone would correspond to ~0.401 K and ~0.372 K.
Illustrative independent 1 mV standard uncertainty on each voltage and 1 K
on each temperature anchor, tabulated in calibration_sensitivity.csv, is a
sensitivity example, not a measured uncertainty budget. Figure 11 varies
the cold anchor ±10 mV as a separate scenario. Base plate warm marker
SD 0.001994 mV and nearby cold maximum window SD 0.001497 mV from Nov 24
show short-period stability only. They do not quantify thermometer accuracy,
temperature gradients, pressure effects, sensor misidentification, nonlinear
diode response, excitation error, or LN2 equilibrium. Sample reference
temperature and cold voltage are approximate. No defensible total absolute
temperature uncertainty or Tc uncertainty is presently calculable.

### Resistance, phase and systematic effects

R=X/(G I) if the reference is aligned with current. For uncorrelated inputs:
u(R)^2 = [u(X)/(G I)]^2 + [X u(I)/(G I^2)]^2 + [X u(G)/(G^2 I)]^2.
For uniform sample rho=R A/L, additional geometric uncertainty contributes
(R u(A)/L)^2 and (R A u(L)/L²)^2, plus covariance if needed.

Current_rms_a has **zero populated entries** in the long run. No actual
current uncertainty, sample area/contact spacing uncertainty, or external gain
calibration supplied. The conditional 79.8 mA assumption comes from a prior
bench check only (G=1). For example 0.2094 mV would imply 2.624 mΩ;
0.7356 mV would imply 9.218 mΩ. If current were constant and independently
known only to 1%, the current term alone would be 1% of R, and 1 µV voltage
uncertainty would give 0.01253 mΩ at 79.8 mA. Those are examples, not verified
measurement uncertainties. Figure 12 shows this conditional conversion.
No absolute resistivity reported.

Y stays near 0.057–0.061 mV for most of the run, whereas X falls substantially.
Median computed phase atan2(Y,X) grows from ~2.36° in first five minutes
to ~23.42° in last five minutes. It may reflect changed relative quadrature
contribution or reference alignment; this is not proof of reactive sample
physics. Magnitude hypot(X,Y) remains finite; X is never zero (smallest valid
X=0.1098 mV). Check current waveform and phase against actual MON OUT rather
than infer zero resistance from magnitude. As X decreases, Y becomes a
substantial fraction, so magnitude and X diverge. A large difference between
warming and cooling may reflect thermal lag, a changing current, contact or
grounding issues, or another systematic effect. The data do not identify
which mechanism occurred.

## What to report and next experiment

A strong voltage decrease and a cold hold drift were observed. Warming
contains a small feature near expected Bi-2223 temperature on the base plate
axis but does not show the expected recovery of normal-state voltage.
Do not claim a Tc from this dataset. Recheck all diode identities, acquire
stable independent warm/cold reference pairs, validate sample thermal contact,
measure current RMS and phase during the entire run, confirm four-wire floating
load and gain, and repeat a controlled warming/cooling cycle. If valid Tc
becomes measurable, define onset/midpoint/zero criteria in advance, quantify
temperature and voltage uncertainty with independent repeated measurements,
and distinguish thermal lag from intrinsic transition width.

## Files in this folder

- raw/: five original GitHub backup ZIPs, source inventory, hashes verified.
- data/: complete merged and long-run derived compressed CSVs, 1 K statistics,
  calibration sensitivities, repeatability and JSON summary.
- figures/: twenty scientific figures in PNG, PDF and SVG. Axis zooms are
  disclosed; raw points are preserved. Use the full-range plot alongside zooms.
- photos/: original Nov 17–18 setup photos supplied earlier, JPEG previews,
  contact sheet, captions. These document early setup, not final Nov 27 wiring.
- analyze.py: deterministic numerical analysis and plotting from frozen ZIPs.
- report.html: offline browsable gallery.
- Main project NOTES.md contains equipment theory, wiring, original software bugs,
  calibration history and collection instructions.

Reproduce figures and CSVs from this folder using Python with pandas, numpy,
matplotlib. From repository root:
```sh
uv run --no-project --with pandas --with numpy --with matplotlib python results/nov27-28-analysis/legacy/analyze.py
```
