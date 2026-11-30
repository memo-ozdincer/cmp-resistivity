"""Summarize observed voltage events with raw diode values and current provisional temperatures."""
from pathlib import Path
import pandas as pd
import numpy as np
P=Path(__file__).resolve().parent
d=pd.read_csv(P/'combined_recalibrated.csv.gz',low_memory=False)
d['time']=pd.to_datetime(d.timestamp_utc,utc=True,format='mixed')
legacy=P.parent/'legacy/data'
stats=pd.read_csv(legacy/'drop_event_statistics.csv')
candidates=pd.read_csv(legacy/'warming_step_candidates.csv')
events=[]
for _,r in stats.iterrows():
 events.append((r.event,pd.Timestamp(r.utc),r.X_mV_before,r.X_mV_after,'selected settled windows'))
# Add all ranked warming rises, avoiding duplicate events already in the main list.
for _,r in candidates.iterrows():
 t=pd.Timestamp(r.time_utc)
 if any(abs((t-e[1]).total_seconds())<120 for e in events):continue
 events.append(('Warming rise',t,r.before_mV,r.after_mV,'15-reading median windows'))
# Check drops across all segments and retain any additional sustained >=30 uV change.
for _,g in d.groupby('run'):
 x=g.X_mV.where(g.valid)
 before=x.rolling(15,min_periods=12).median().shift(1)
 after=x.iloc[::-1].rolling(15,min_periods=12).median().iloc[::-1]
 score=before-after
 while score.max()>=.03:
  idx=score.idxmax();r=g.loc[idx];t=r.time
  if not any(abs((t-e[1]).total_seconds())<120 for e in events):
   events.append(('Additional voltage drop',t,before.loc[idx],after.loc[idx],'15-reading median windows'))
  score[(g.time-t).abs().dt.total_seconds()<120]=np.nan
# Additional large upward transient during cooling (near overload) is retained explicitly.
g=d[d.run.str.contains('160355')];x=g.X_mV.where(g.valid)
before=x.rolling(15,min_periods=12).median().shift(1)
after=x.iloc[::-1].rolling(15,min_periods=12).median().iloc[::-1]
t=pd.Timestamp('2026-11-27T16:19:34.241718Z');i=(g.time-t).abs().idxmin()
events.append(('Cooling rebound near overload',g.loc[i,'time'],before.loc[i],after.loc[i],'15-reading median windows'))
rows=[]
for label,t,pre,post,method in sorted(events,key=lambda e:e[1]):
 r=d.loc[(d.time-t).abs().idxmin()]
 rows.append({'event':label,'event_EST':r.time.tz_convert('America/Toronto').isoformat(),
 'run':r.run,'sample_index':int(r.sample_index),'X_before_mV':pre,'X_after_mV':post,'delta_X_mV':post-pre,
 'X_at_event_mV':r.X_mV,'Y_at_event_mV':r.Y_mV,'ch1_mV':r.diode_voltage_mv,'ch2_mV':r.diode_ch2_voltage_mv,
 'ch3_mV':r.diode_ch3_voltage_mv,'ch4_mV':r.diode_ch4_voltage_mv,'base_plate_K':r.base_plate_new_K,'sample_K':r.sample_new_K,
 'quality':r.quality,'window_method':method})
out=pd.DataFrame(rows)
out.to_csv(P/'raw_event_account.csv',index=False)
d[d.quality.eq('lockin_overload')][['run','sample_index','timestamp_utc','quality','X_mV','Y_mV','diode_voltage_mv','diode_ch2_voltage_mv','diode_ch3_voltage_mv','diode_ch4_voltage_mv','base_plate_new_K','sample_new_K']].to_csv(P/'overload_events.csv',index=False)
def fmt(x,n=3):return '—' if pd.isna(x) else f'{x:.{n}f}'
lines=['## Observed voltage changes — raw event account','',
 'Chronological list of the selected early steps, all eight previously ranked warming rises, and additional sustained drops of at least 0.030 mV found by a 15-reading median-window scan within each run. Repeated candidates for the same event are represented once; adjacent opposite-direction steps remain separate. Before/after X values are window medians; the four diode voltages and the two provisional temperatures are the **same recorded row at the listed time**, not window medians. Times are Toronto EST. These are observations, not assigned superconducting transition points.','',
 '| Date / time (EST) | Observation | X before → after (mV) | ΔX (mV) | Ch1 raw (mV) | Ch2 raw (mV) | Ch3 raw (mV) | Ch4 raw (mV) | Ch1 provisional (K) | Ch2 provisional (K) |',
 '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for r in rows:
 stamp=pd.Timestamp(r['event_EST']).strftime('%b %d %H:%M:%S')
 lines.append(f"| {stamp} | {r['event']} | {fmt(r['X_before_mV'],4)} → {fmt(r['X_after_mV'],4)} | {r['delta_X_mV']:+.4f} | {fmt(r['ch1_mV'])} | {fmt(r['ch2_mV'])} | {fmt(r['ch3_mV'])} | {fmt(r['ch4_mV'])} | {fmt(r['base_plate_K'],2)} | {fmt(r['sample_K'],2)} |")
lines+=['','Ch1 is the reported base plate, ch2 the reported sample; ch3/4 identities are unverified. — means not logged. The complete CSV includes exact X and Y at the event, UTC-offset timestamp, run ID, row index, and window method. The six overload-flagged rows are separately listed; transient saturation is not a physical voltage-step measurement. The intermediate 10:52:08 room-temperature rebound had instantaneous X=2.2036 mV, Y=0.5422 mV and settled near 0.88 mV before the later recovery. Ch4 spiked to 629.906 mV at 11:18:12 (X=0.8256 mV, Y=0.0580 mV). User recalls unplug/replug actions; exact times are unknown.','',
'### How the provisional temperatures were calculated','',
'| Sensor | Warm mean at 296.65 K (23.5 °C) | Cold mean assigned 77 K | c1 (mV) | c2 (mV/K) | fixed c3 (mV) |','|---|---:|---:|---:|---:|---:|',
'| Ch1 base plate | 431.539426 mV | 980.758784 mV | 1174.859613 | 2.497942705 | 0.405 |',
'| Ch2 sample | 28.382385 mV | 376.130986 mV | 499.604690 | 1.580707301 | 0.405 |','',
'Handout equation: V(T) = c1 − c2 T − c3 ln(T/1 K). Fit c1 and c2 to each pair of reference means, holding c3=0.405 mV from the supplied original code (two known temperatures cannot fit three independent coefficients). Numerically invert for positive T. Warm references: 338 valid pre-LN₂ readings before 10:54:29 EST Nov 27. Cold references: 1,800 valid readings from hours 4–5 of the long run (15:03:56–16:03:54 EST). Cold reference equilibrium is assumed for both sensors; ch2 varies by 9.03 mV SD in that window. This is why temperatures are provisional. Ch3 and ch4 lack recorded room-temperature anchors and are not calibrated. Extrapolated temperatures are retained and flagged.','',
'The major cooling drop and matching warming increase occur at raw ch2 voltages 205.046 and 208.807 mV, respectively; these are observations independent of temperature calibration. The separate first warming rise has ch2=315.102 mV and provisional T≈115.5 K. No step has been forced to match the expected Tc.','']
(P/'EVENTS.md').write_text('\n'.join(lines))
print(out[['event','event_EST','delta_X_mV','ch1_mV','ch2_mV','sample_K']].to_string(index=False))
