# Formal transport analysis — November 27–28, 2026

Use the [formal analysis PDF](bscco_formal_analysis.pdf) for the current interpretation and the paired [analysis print pack](analysis_print_pack.pdf) and [setup print pack](lab_setup_print_pack.pdf) for the 190 × 247 mm notebook. The PDF embeds the complete evidence ZIP; the original five acquisition archives remain in ../raw. All 63,671 recorded rows are in ../recalibrated/combined_recalibrated.csv.gz.

## Key findings
- 63,664 quality-valid electrical readings, six overloads, one interrupted row.
- Nov 27 11:16:24 EST large cooling drop: −430.1 µV with strict ±30 s windows (−436 µV with 15-reading windows). At the selected row Ch2=205.046 mV, provisional sample 185.01 K, base 148.73 K. Operator recalls admitting nitrogen gas to the tank around 11:16. This is not time-confirmed; all 425 historic real backup blobs were checked, no events.jsonl files were present. A pressure/thermal-coupling intervention is a plausible confounder. Do not call the large drop a confirmed superconducting transition.
- Nov 28 06:20:10 EST strongest near-transition electrical rise +19.2 µV with conditional local 4-row block-bootstrap interval 18.0–19.6 µV. Ch2=315.102 mV, provisional 115.50 K; cold-anchor scenarios 111.02–125.31 K, not confidence limits. Local sample indicated T falls.
- Secondary 06:08 selected row: +8.1 µV in strict 30 s windows; 112.99 K provisional. First adjacent rise at 06:07:56 (113.70 K indicated); window choice and noise affect magnitude. No independent Tc or width established.
- Ch2 thermometry remains weakly anchored. No current or geometry logged at acquisition. TeachSpin CMP-SC manual rev. 0.9 p. 2-3 gives nominal dimensions 2.0 mm × 3.0 mm and 9.4 mm inner-contact separation. Using these and the earlier 79.8 mA RMS check, conditional resistivity changes by +1.536e-7 Ω m from 1.535e-6 to 1.689e-6 Ω m. Current, phase and geometry tolerances are not independently verified. [Manufacturer manual](https://drive.google.com/file/d/1uA_uXytEExMdC5Lh8UktwG7mPQeB1Zmk/view).

## Reproducibility
From repository root, run analyze.py, audit_markers.py and build_report.py in this folder using python3. Required packages: numpy, pandas, scipy, matplotlib, reportlab, pypdf. Report generated in output/pdf (local ignored directory); committed report/print copies are here. Bootstrap seed is fixed. Source data not edited. The report uses nominal published electronics accuracy only as a conditional systematic bound, not an instrument calibration certificate.
