# Exploring a consistent physical interpretation

**Working conclusion:** ch1/base plate and ch3/reservoir are very plausible;
the two low-voltage channels require identification and better independent
calibration. A small warming increase is compatible with the nominal Bi-2223
transition scale if the assumed ch2 cold equilibrium is valid. The large
early drop and smaller reverse-direction step occur near matching raw ch1/ch2
voltages, but changing c3 alone cannot make them a 110–115 K sample event
while retaining the measured ch2 anchors and a monotonic handout curve.
Several abrupt events are known to occur at practically constant temperature,
including the room-temperature control disturbance. Do not count every
electrical step as a superconducting transition.

This is an exploratory analysis, not a replacement for the measured-anchor
profile. The raw event account at the top of the [current analysis](../NOTES.md)
remains authoritative. No voltages, recorded times, or archived raw measurements
have been changed.

## 1. What does the 990 mV reference tell us?

Section 4.1.1 of the [course handout](../../../../docs/handouts/cmp-lab-handout.pdf)
states that transdiodes at approximately 77 K should give around 990 mV.
The handout requires the voltage to settle when further LN2 is added for the
calibration reference. It also explicitly describes three physical thermodiodes
(reservoir, base plate, sample), while we recorded four outputs.

| Channel | Warm baseline or first available mV | Cold hold mean mV (hours 4–5) | Interpretation |
|---|---:|---:|---|
| 1 | 431.539 (measured warm) | 980.759 | Close to expected 990 mV; reasonable 77 K proxy |
| 2 | 28.382 (measured warm) | 376.131 | Very unlike the expected absolute diode voltage |
| 3 | 988.128 (already cooling at first observation) | 990.635 | Strong evidence for near-LN2 reservoir response |
| 4 | 388.798 (already cooling at first observation) | 406.183 | Unidentified low-voltage path; not a verified 77 K reference |

If we substitute 990 mV for 77 K on ch1, its large cooling step maps
to 151.17 K rather than 148.73 K and the matching warming step to 149.47 K
rather than 147.00 K. This small shift does not bring them to 110 K.
If we apply 990 mV directly to the **raw** ch2 scale, the same events
become 256.29 K and 255.43 K. So treating all raw channels as ordinary
990 mV diodes does not solve the discrepancy. Ch2's measured maximum is
414.433 mV; ch4's isolated 629.906 mV excursion is not an equilibrium
reference. A bad physical channel mapping, wiring/readout offset, or
incomplete sample thermal equilibration could explain the low values.
The acquisition software's channel-specific VOLT? queries and volts-to-mV
conversion are consistent; the early physical front-panel photograph also
shows a low ch2 voltage, so it is not merely an analysis unit bug.

## 2. Can we fit a different c3 to make the drop occur at Tc?

Use the actual warm and assumed cold reference means, with
Tw=296.65 K, Tc=77 K, Vw and Vc. For an arbitrary c3 the other coefficients
are fixed by the endpoints:

c2 = [Vc−Vw−c3 ln(Tw/Tc)]/(Tw−Tc),
c1 = Vw+c2 Tw+c3 ln(Tw/1 K).

A valid temperature calibration must be one-to-one over the reference
interval. For a diode whose voltage falls as temperature rises,
dV/dT = −c2−c3/T must be negative throughout 77–296.65 K. Because this
derivative is monotonic in T for fixed c3, testing both endpoints
gives the allowable interval. For ch2 the full monotonic range of c3
is approximately −231.24 to +571.66 mV; if both c2 and c3 are required
nonnegative (as in the original supplied model), it shrinks to 0–257.83 mV.
For ch1 the corresponding intervals are −365.21 to +902.86 mV, or 0–407.21 mV.

[Figure 01](01_c3_sweep.png) sweeps over all these possibilities rather
than selecting a value to match theory. Results with the measured anchors:

| Event | Ch1 original c3=.405 | Ch1 full monotonic range | Ch2 original c3=.405 | Ch2 full monotonic range |
|---|---:|---:|---:|---:|
| Major cooling drop | 148.73 K | 102.29–180.38 K | 185.01 K | 120.11–211.93 K |
| First warming rise | 97.52 K | 83.24–125.35 K | 115.50 K | 89.30–147.24 K |
| Matched later warming rise | 147.00 K | 101.54–178.78 K | 182.63 K | 118.79–209.95 K |

These broad ranges reflect the mathematical underdetermination of two
anchors, not a realistic probability distribution. The extreme fits can
have nearly zero derivative at an endpoint. For nonnegative c2/c3, the
minimum attainable major cooling event temperatures are about 119.64 K
(ch1) and 149.51 K (ch2). Thus arbitrary curvature, even far greater
than the supplied c3, cannot place the major step at 110–115 K on a
monotonic ch2 calibration with these two anchors.

### Diagnostic target fits (not adopted)

I also solved for all three coefficients using an event as an artificial
third calibration point at 110 K. This is explicitly a diagnostic and
not an additional measured temperature:

| Event and axis | c3 required (mV) | c2 (mV/K) | Monotonic 77–296.65 K? |
|---|---:|---:|---|
| Major cooling drop, ch1 | 629.18 | −1.363 | Yes, but very large curvature and negative c2 |
| Matching warming step, ch1 | 601.09 | −1.191 | Yes, same issue |
| Major cooling drop, ch2 | 771.48 | −3.154 | **No** |
| Matching warming step, ch2 | 747.07 | −3.004 | **No** |
| First warming rise, ch2 | 57.02 | 1.233 | Yes |

Forcing the major cooling drop to 115 K on ch2 still requires c3≈661.09
mV and a non-monotonic curve. A target fit to 115 K for the first warming
rise requires c3≈5.17 mV, which is mathematically fine but not independently
determined. The original c3=0.405 model already gives 115.5 K for that
step, so there is little reason to choose a new coefficient purely to
make it exactly 115 K. See [Figure 05](05_target_fit_diagnostic.png):
the forced sample cooling fit turns upward near room temperature, which
violates the intended thermometer behavior. The ch1 target fits are
mathematically monotonic over the measured range, but require c3 roughly
1,500 times the supplied constant and negative c2. No independent
measurement supports those coefficients. They also describe the base
plate rather than the sample temperature.

An alternative diagnostic keeps c3=.405 and solves for the cold voltage
that would be required to put a given event at 110 K:

| Event | Required ch1 cold mV | Required ch2 cold mV |
|---|---:|---:|
| Major cooling | 866.78 | 236.35 |
| Matched warming | 871.87 | 240.78 |
| First warming rise | 1017.51 | 365.87 |

The measured long-hold anchors are 980.76 and 376.13 mV. The first warming
rise could be moved to 110 K by a modest ~10 mV change in the ch2 cold
anchor, within the observed cold-window variability. The large early
drop would require discarding approximately 140 mV of the measured cold
reference, which is much harder to justify. The full target tests are
tabulated in [forced_target_diagnostic.csv](forced_target_diagnostic.csv)
and [cold_anchor_requirements.csv](cold_anchor_requirements.csv).

## 3. What can we infer from all four channels?

The strongest new evidence is the per-phase correlation, not the overall
correlation of signals that all change with time.

| Pair | Initial cooling | Cold hold | Warming |
|---|---:|---:|---:|
| Ch1 vs Ch3 Pearson r | .9542 | .8473 | **.99993** |
| Ch2 vs Ch4 Pearson r | **.0135** | **.99774** | **.99955** |

During cooling ch3 barely varies (~988–991 mV) while ch1 rises hundreds of
mV; ch3 likely senses the LN2 reservoir. During warming, ch3 ≈ 0.999126
× ch1 + 2.249 mV; residual SD about 1.56 mV. That is strikingly consistent
with both measuring closely coupled parts of the apparatus once the
cold reservoir and base plate warm together.

Ch4 does not follow ch2 during early cooling: it starts near 389 mV
while ch2 is close to 49 mV. Later, once ch2 catches up, the cold-hold
fit is ch4 ≈ 1.03168 × ch2 + 17.99 mV (residual SD 0.86 mV); during
warming ch4 ≈ 1.05969 × ch2 + 5.646 mV (residual SD 3.28 mV).
The close correspondence suggests coupled sensors or a coupled readout
path; it is not itself evidence that ch4 is physically the sample
sensor. Ch3/ch1 and ch4/ch2 relationships are plotted in Figure 02.

I tried an intentionally hypothetical alternative: infer warm voltages
for ch3 and ch4 by extending those warming regressions to the observed
warm voltage of their partner channel, and assume their 4–5 h cold
means represent nominal 77 K. This gives predicted warm 433.412 mV
(ch3) and 35.722 mV (ch4), neither of which was actually measured at
room temperature. Fixed-log .405 yields:

| Event | Hypothetical ch3 K | Hypothetical ch4 K |
|---|---:|---:|
| Major cooling | 77.62 | 70.19 |
| First warming rise | 101.07 | 118.45 |
| Matched later warming | 149.63 | 181.92 |

Switching to ch3 or ch4 does **not** make the matched large cooling /
small warming pair a reversible transition at one common temperature.
The small first warming rise is the event whose estimates on multiple
plausible axes are closest to the literature scale. Ch3 is near LN2
well before the sample-associated signals catch up; ch4 has no independent
warm anchor and even its hypothetical fit yields <77 K for the major
cooling event. I would retain the reported ch1 and ch2 mapping as the
working labels, identify ch3 as a strong reservoir candidate, and keep
ch4 unidentified rather than arbitrarily relabel it.

The close matching of raw ch1 and ch2 at the major cooling/later warming
events survives any monotonic mapping. However, ch3 and ch4 raw values
differ considerably between those events (989.058 versus 806.289 mV,
417.690 versus 229.134 mV). The apparatus's full thermal/electrical state
was not the same. The close agreement of ch1/ch2 is encouraging but
not proof of a repeated equilibrium transition.

## 4. Which drops should be associated with the experiment?

- At 10:48:52 and 10:52:31, major voltage drop and recovery at almost
  constant room-temperature diode voltages. Five overloads during
  recovery. Given the user's recollection of unplugging/replugging,
  connection or excitation disturbances are a plausible explanation;
  no timed action log identifies the cause. These are a useful
  control observation, not a cryogenic Tc.
- At 11:16:24, large cooling step (settled X 1.2606→0.8246 mV),
  no overload on that row. Later ch4 spike and separate 11:19:36
  lock-in overload/rebound occur within a few minutes. The abrupt
  change of X at 11:16, smooth preceding thermodiode records, and
  constant-Y behavior do not uniquely distinguish a connection
  change from sample response. See Figure 04. Do not delete it;
  mark it as a candidate electrical step with unknown cause.
- At 06:20:10 next morning, X increases ~19.2 µV at ch2=315.102 mV.
  The current calibration gives 115.5 K, very close to the upper
  transition search band. This is the best *temperature-compatible*
  warming candidate. However, the cooling data at the same raw
  sample voltage show no corresponding comparably sharp collapse.
  The ±5 mV raw band contains 66 cooling readings (X median 0.7386
  mV, range .728–.760) and 841 warming readings (median .1996 mV,
  range .1792–.218). Figure 06 shows this calibration-independent
  comparison. Choosing a new c3 would change only the horizontal
  temperature axis, not this voltage disagreement.
- At 09:58:20, smaller reverse-direction step near matching raw
  ch1/ch2 temperatures from the early cooling event. The 18.8 µV
  increase is about 4.3% of the 436 µV settled decrease. Even
  expressed relative to the immediate preceding level, these are
  ~10% and ~35%, respectively. A temperature recalibration cannot
  recover the lost voltage amplitude. Other upward steps of similar
  or larger size occur much later at high indicated temperatures.

The long cold-hold X decrease at near-constant ch1 temperature and
persistent low voltage at the end of warming are central evidence.
The sample current was not logged and the wiring/gain/phase were not
continuously monitored; a step in measured X is not automatically a
step in sample resistance. The observed matching events could have
a reproducible temperature-dependent contribution, or could
reflect connection/measurement behavior. It is reasonable to include
both in a report as candidates, with the distinction explicit. A
model that forces all steps to a single transition would need
unjustified changing backgrounds, unverified values of current,
or unmeasured temperature references. Avoid fitting those hidden
quantities to the desired answer.

## Recommended interpretation for the report

The collection methodology preserved detailed synchronized-by-row raw
readings, restart boundaries and overload flags; the data are useful.
The base plate and reservoir reached voltages consistent with LN2.
Sample-associated channels exhibit much smaller absolute voltages and
different cooling behavior, which raises a calibration/connection
question. The most temperature-compatible feature is the small
warming increase near 115.5 K under the measured-anchor sample
calibration (approximately 111–125 K under alternative cold windows).
The large initial cooling step and matching smaller warming step are
also genuine observations but cannot currently be assigned a common
validated superconducting Tc.

Use the honest measured-anchor profile with fixed original c3 for
reported plots, keep the alternative fits as a sensitivity analysis,
and do not claim the sample's actual 77 K equilibrium without
independent evidence. If additional reference data or the timed
connection actions become available, those can constrain the model
rather than selecting parameters to force a desired event. No
absolute uncertainty or validated Tc can be computed solely from
the two provisional anchors.

## Artifacts

- Six figures in PNG/PDF/SVG; mathematical family and target fits,
  channel pair regressions, sample cooling/warming comparison,
  early anomaly context, and raw counterpart search.
- CSVs with c3 sweep, monotonic ranges, hypothetical target fits,
  required cold anchors, alternative channel scenarios, raw regressions,
  temperature bins and raw event counterpart comparison.
- Reproduce: `uv run --no-project --with pandas --with numpy --with matplotlib --with scipy python results/nov27-28-analysis/recalibrated/exploration/explore.py`
