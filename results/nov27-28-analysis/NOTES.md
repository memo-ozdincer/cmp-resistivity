# Nov 27–28 BSCCO experiment — current analysis

## Formal report and new observation (December 2)

- [Formal 17-page analysis and complete embedded dataset](formal-analysis/bscco_formal_analysis.pdf)
- [Notebook analysis figure print pack](formal-analysis/analysis_print_pack.pdf) · [Setup/photo print pack](formal-analysis/lab_setup_print_pack.pdf)
- [Reproducible formal analysis and uncertainty tables](formal-analysis/README.md)

The operator recalls introducing nitrogen gas into the tank around 11:16 EST on Nov 27. This could affect thermal coupling or coincide with an electrical disturbance, so the large cooling drop at 11:16:24 is not taken to be Tc. The optional marker file was absent from all 425 historical real snapshot blobs (see [event marker audit](formal-analysis/event_marker_audit.json)); timing is unverified. The original raw measurements and calibration are unchanged. Strict 30 s window analysis gives −430.1 µV for the cooling drop, +19.2 µV at the principal warming candidate, and +8.1 µV near 113 K. See the report for local block-bootstrap intervals, instrument bounds, calibration sensitivity, conditional resistance, and limitations.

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

[Warming-first analysis](recalibrated/warming-primary/NOTES.md) is the preferred interpretation for the lab report.
The base plate crosses 100–115 K approximately 7.6 times more slowly on warming.
The strongest near-transition warming step is +19.2 µV at provisional 115.5 K;
a secondary +8.4 µV event occurs near 113 K. The 115.5 K step is robust against
window choice but the local sample-temperature estimate falls during it; the
113 K event has a locally rising sample trend across surrounding windows.
These are candidate features with unresolved absolute calibration and electrical
systematics, not confirmed Tc measurements.


[Full raw event CSV](recalibrated/raw_event_account.csv) · [Overload rows](recalibrated/overload_events.csv)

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

## Further calibration and sensor exploration

[Read the exploratory fits and all-four-channel investigation](recalibrated/exploration/NOTES.md).
The current measured-anchor calibration is retained; alternative c3 and channel
fits are explicit sensitivity scenarios.


## December 3 — manufacturer nominal specimen geometry recovered

The [TeachSpin CMP Superconductivity manual](https://drive.google.com/file/d/1uA_uXytEExMdC5Lh8UktwG7mPQeB1Zmk/view), rev. 0.9, printed page 2-3 (PDF page 15), specifies 2.0 mm thickness, 3.0 mm width, 20 mm overall length and 9.4 mm inner voltage-contact spacing. Use A = 6.0e-6 m² and L = 9.4e-3 m. This supersedes earlier statements that nominal dimensions were unavailable, but is not a measurement of our specific specimen. With assumed 79.8 mA RMS and phase alignment, the 06:20 step corresponds to a conditional resistivity increase of 1.536e-7 Ω m (0.1440–0.1568 µΩ m voltage-only local interval). The actual resistivity remains conditional on current, geometry and phase. The apparent sampled temperature bracket is 115.50–116.01 K (midpoint 115.76 K, width 0.51 K), not a resolved intrinsic slope width. Updated formal report and print pack include the resistivity plot and table.
