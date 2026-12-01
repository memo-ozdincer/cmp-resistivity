"""Warming-first candidate analysis, preserving all measurements and previous calibration."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
d=pd.read_csv(P.parent/'combined_recalibrated.csv.gz',low_memory=False)
d['time']=pd.to_datetime(d.timestamp_utc,utc=True,format='mixed')
g=d[d.valid & d.long_run_h.ge(0)].copy()
t=pd.Timestamp('2026-11-28T11:20:10.207357Z')
g['event_s']=(g.time-t).dt.total_seconds()
event=g.loc[(g.time-t).abs().idxmin()]
voltage_cols=['diode_voltage_mv','diode_ch2_voltage_mv','diode_ch3_voltage_mv','diode_ch4_voltage_mv']
Tcols=['base_plate_new_K','sample_new_K']
def save(fig,name):
    for ext in ('png','pdf','svg'):fig.savefig(P/(name+'.'+ext),dpi=180,bbox_inches='tight')
    plt.close(fig)
# Temperature-band durations and linear trend rates, separately by sensor/phase.
rates=[]
for phase in ['Cooling','Warming']:
    f=g[g.phase.eq(phase)]
    for sensor in Tcols:
        h=f[f[sensor].between(100,115)]
        fit=np.polyfit(h.long_run_h,h[sensor],1)
        rates.append(dict(phase=phase,sensor=sensor,n=len(h),first_UTC=h.time.iloc[0].isoformat(),last_UTC=h.time.iloc[-1].isoformat(),span_min=(h.long_run_h.max()-h.long_run_h.min())*60,trend_K_per_h=fit[0],X_median_mV=h.X_mV.median(),X_min_mV=h.X_mV.min(),X_max_mV=h.X_mV.max()))
r=pd.DataFrame(rates);r.to_csv(P/'transition_band_rates.csv',index=False)
# Sensitivity of step size to pre/post window lengths, exclude event row.
windows=[]
for sec in [10,20,30,60,90,120]:
    a=g[g.event_s.between(-sec,-1)];b=g[g.event_s.between(1,sec)]
    meda=a.X_mV.median();medb=b.X_mV.median()
    row=dict(window_s=sec,n_pre=len(a),n_post=len(b),X_pre_mV=meda,X_post_mV=medb,delta_X_uV=(medb-meda)*1000,percent_X=(medb-meda)/meda*100,pre_SD_uV=a.X_mV.std()*1000,post_SD_uV=b.X_mV.std()*1000,delta_Y_uV=(b.Y_mV.median()-a.Y_mV.median())*1000,delta_magnitude_uV=(b.magnitude_from_XY_mV.median()-a.magnitude_from_XY_mV.median())*1000,pre_sample_median_K=a.sample_new_K.median(),post_sample_median_K=b.sample_new_K.median(),pre_base_median_K=a.base_plate_new_K.median(),post_base_median_K=b.base_plate_new_K.median())
    windows.append(row)
w=pd.DataFrame(windows);w.to_csv(P/'step_window_sensitivity.csv',index=False)
# Segmented local regression, time centered on observed sample boundary.
# Independent intercept and slope for each side; descriptive fit, not blind discovery.
fits=[]
for sec in [30,60,90,120]:
    f=g[g.event_s.between(-sec,sec)].copy()
    h=(f.event_s>=0).astype(float)
    x=np.column_stack([np.ones(len(f)),f.event_s,h,f.event_s*h])
    for col in ['X_mV','Y_mV','magnitude_from_XY_mV']:
        y=f[col].values;b=np.linalg.lstsq(x,y,rcond=None)[0];res=y-x@b
        fits.append(dict(window_s=sec,signal=col,n=len(f),step_uV=b[2]*1000,pre_slope_uV_per_s=b[1]*1000,post_slope_uV_per_s=(b[1]+b[3])*1000,residual_SD_uV=np.std(res,ddof=4)*1000))
pd.DataFrame(fits).to_csv(P/'local_piecewise_fit.csv',index=False)
# Quantify temperature fluctuation at the exact event rather than treating the warming axis as monotonic.
before=g[g.event_s.lt(0)].iloc[-1];after=g[g.event_s.gt(0)].iloc[0]
event_rows=g[g.event_s.between(-120,120)].copy()
event_rows[['run','sample_index','timestamp_utc','event_s','quality','X_mV','Y_mV','magnitude_from_XY_mV',*voltage_cols,*Tcols]].to_csv(P/'candidate_raw_rows.csv',index=False)
f=g[g.event_s.between(-30,30)]
slopes={col:float(np.polyfit(f.event_s,f[col],1)[0]*3600) for col in Tcols}
summary=dict(event_time_EST=event.time.tz_convert('America/Toronto').isoformat(),event_sample_K=float(event.sample_new_K),event_base_K=float(event.base_plate_new_K),event_raw_mV={f'ch{i}':float(event[col]) for i,col in enumerate(voltage_cols,1)},previous_sample_K=float(before.sample_new_K),next_sample_K=float(after.sample_new_K),previous_X_mV=float(before.X_mV),event_X_mV=float(event.X_mV),next_X_mV=float(after.X_mV),event_interval_s=float((event.time-before.time).total_seconds()),sample_60s_T_min_K=float(f.sample_new_K.min()),sample_60s_T_max_K=float(f.sample_new_K.max()),local_trend_K_h=slopes,
             delta_X_window_range_uV=[float(w.delta_X_uV.min()),float(w.delta_X_uV.max())])
# Calibration window sensitivity unchanged; derive targeted range from earlier independent anchor selection.
s=pd.read_csv(P.parent/'cold_window_sensitivity.csv')
s=s[s.event.eq('Warming step 1')]
summary['cold_window_event_temperature_ranges_K']={sensor:[float(h.event_K.min()),float(h.event_K.max())] for sensor,h in s.groupby('sensor')}
(P/'summary.json').write_text(json.dumps(summary,indent=2))
# Warming trajectory and zoom (not binned/sorted across transient sensor fluctuations).
fig,axes=plt.subplots(2,2,figsize=(12,7),layout='constrained')
for i,(sensor,label) in enumerate(zip(Tcols,['Base plate','Sample'])):
    for phase,color in [('Cooling','#0072B2'),('Warming','#D55E00')]:
        ff=g[g.phase.eq(phase)]
        axes[i,0].scatter(ff[sensor],ff.X_mV,s=3,alpha=.23,color=color,label=phase,rasterized=True)
    ff=g[g.phase.eq('Warming')]
    axes[i,1].scatter(ff[sensor],ff.X_mV,s=4,alpha=.3,color='#D55E00',rasterized=True,label='Warming')
    for ax in axes[i]:
        ax.axvspan(100,115,color='gray',alpha=.13,label='Nominal search band');ax.axvline(event[sensor],color='black',ls='--',lw=.8);ax.scatter(event[sensor],event.X_mV,color='black',marker='x',s=45)
        ax.set(xlabel=f'{label} provisional T (K)',ylabel='X (mV)');ax.grid(alpha=.2)
    axes[i,0].set(xlim=(85,155),ylim=(0,.95));axes[i,1].set(xlim=(85,155),ylim=(.15,.24))
axes[0,0].legend(fontsize=8);axes[0,1].legend(fontsize=8)
fig.suptitle('Warming-first analysis: candidate step and cooling comparison')
save(fig,'01_warming_primary_comparison')
# Candidate event at native resolution, including Y and raw diode channels.
fig,axes=plt.subplots(3,1,figsize=(11,8),sharex=True,layout='constrained')
f=event_rows
axes[0].plot(f.event_s,f.X_mV,'.-',ms=3,lw=.8,label='X');axes[0].plot(f.event_s,f.magnitude_from_XY_mV,'.-',ms=3,lw=.8,label='Magnitude')
w30=w[w.window_s.eq(30)].iloc[0]
for v in [w30.X_pre_mV,w30.X_post_mV]:axes[0].axhline(v,ls=':',color='#777')
axes[0].set_ylabel('Voltage (mV)');axes[0].legend()
axes[1].plot(f.event_s,f.Y_mV,'.-',ms=3,lw=.8,color='#009E73');axes[1].set_ylabel('Y (mV)')
for col,label in zip(Tcols,['Base plate','Sample']):axes[2].plot(f.event_s,f[col],'.-',ms=3,lw=.8,label=label)
axes[2].set(xlabel='Seconds relative to 06:20:10 EST Nov 28',ylabel='Provisional T (K)');axes[2].legend()
for ax in axes:ax.axvline(0,ls='--',color='gray');ax.grid(alpha=.2)
fig.suptitle('Full-resolution warming candidate: voltage step and thermometer behavior')
save(fig,'02_candidate_native_resolution')
# Show sample temperature jitter during locally increasing base plate temperature.
fig,ax=plt.subplots(2,1,figsize=(10,6),sharex=True,layout='constrained')
f=g[g.event_s.between(-300,300)]
for col,label in zip(voltage_cols,['Ch1','Ch2','Ch3','Ch4']):
 q=ax[0] if col in (voltage_cols[0],voltage_cols[2]) else ax[1]
 q.plot(f.event_s/60,f[col],lw=.8,label=label)
for a in ax:a.axvline(0,ls='--',color='gray');a.legend();a.set_ylabel('Raw diode mV');a.grid(alpha=.2)
ax[-1].set_xlabel('Minutes relative to candidate')
fig.suptitle('Raw thermodiode signals near candidate: paired sensor motion')
save(fig,'03_candidate_raw_diodes')
# Sensitivity and rate comparison, explicit scenarios not uncertainty bars.
fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout='constrained')
axes[0].plot(w.window_s,w.delta_X_uV,'o-',label='Median step')
fitdf=pd.DataFrame(fits);q=fitdf[fitdf.signal.eq('X_mV')]
axes[0].plot(q.window_s,q.step_uV,'s--',label='Local piecewise fit')
axes[0].set(xlabel='Seconds per side of event',ylabel='Estimated X step (µV)');axes[0].legend();axes[0].grid(alpha=.2)
for index,sensor in enumerate(Tcols):
 q=r[r.sensor.eq(sensor)].set_index('phase')
 axes[1].bar(np.array([0,1])+(index-.5)*.32,abs(q.loc[['Cooling','Warming'],'trend_K_per_h']),width=.32,label=sensor.replace('_new_K','').replace('_',' ').title())
axes[1].set_xticks([0,1],['Cooling','Warming']);axes[1].set_ylabel('|Linear trend| across 100–115 K (K/h)');axes[1].legend();axes[1].grid(axis='y',alpha=.2)
fig.suptitle('Step-size robustness and measured cooling/warming rates')
save(fig,'04_sensitivity_and_rates')
print(r.to_string(index=False));print(w.to_string(index=False));print(json.dumps(summary,indent=2))
# Rank positive steps near the literature band, including calibration sensitivity margin.
# This search uses only the existing warming segment and 15 consecutive valid rows per side.
f=g[g.phase.eq('Warming')].copy().reset_index(drop=True)
x=f.X_mV
f['pre']=x.rolling(15,min_periods=15).median().shift(1)
f['post']=x.iloc[::-1].rolling(15,min_periods=15).median().iloc[::-1]
score=(f.post-f.pre).where(f.sample_new_K.between(100,125))
scan=[]
for rank in range(1,7):
    i=score.idxmax();r=f.loc[i];a=f.iloc[i-15:i];b=f.iloc[i:i+15]
    scan.append(dict(rank=rank,event_time_EST=r.time.tz_convert('America/Toronto').isoformat(),event_time_utc=r.time.isoformat(),sample_K=r.sample_new_K,base_plate_K=r.base_plate_new_K,ch2_mV=r.diode_ch2_voltage_mv,X_pre_mV=r.pre,X_post_mV=r.post,step_uV=(r.post-r.pre)*1000,pre_sample_median_K=a.sample_new_K.median(),post_sample_median_K=b.sample_new_K.median(),delta_sample_K=b.sample_new_K.median()-a.sample_new_K.median(),delta_Y_uV=(b.Y_mV.median()-a.Y_mV.median())*1000,pre_X_SD_uV=a.X_mV.std()*1000,post_X_SD_uV=b.X_mV.std()*1000))
    score[(f.time-r.time).abs().dt.total_seconds()<120]=np.nan
scan=pd.DataFrame(scan);scan.to_csv(P/'near_transition_warming_candidates.csv',index=False)
# Strongest candidate and strongest temperature-sign-consistent candidate in the ranked list.
chosen=[scan.iloc[0],scan[scan.delta_sample_K.gt(0)].iloc[0]]
fig,axes=plt.subplots(2,2,figsize=(11,7),sharex='col',layout='constrained')
for i,r in enumerate(chosen):
    t=pd.Timestamp(r.event_time_utc)
    q=f[f.time.between(t-pd.Timedelta(seconds=90),t+pd.Timedelta(seconds=90))]
    u=(q.time-t).dt.total_seconds()
    axes[0,i].plot(u,q.X_mV,'.-',ms=3,lw=.8,color='#D55E00');axes[0,i].set(title=f"{r.sample_K:.2f} K · +{r.step_uV:.1f} µV",ylabel='X (mV)')
    for v in [r.X_pre_mV,r.X_post_mV]:axes[0,i].axhline(v,ls=':',color='gray')
    axes[1,i].plot(u,q.sample_new_K,'.-',ms=3,lw=.8,color='#0072B2',label='Sample');axes[1,i].set(ylabel='Provisional sample T (K)',xlabel='Seconds from candidate')
    for ax in axes[:,i]:ax.axvline(0,ls='--',color='gray');ax.grid(alpha=.2)
fig.suptitle('Warming candidate comparison: strongest step vs locally rising sample temperature')
save(fig,'05_compare_near_transition_events')
print(scan.to_string(index=False))
# Apply the same reference-window sensitivity analysis to the locally rising candidate.
from math import log
TW,TC,C3=296.65,77.,.405
warm=float(pd.read_csv(P.parent/'reference_statistics.csv').query("sensor=='sample' and interval=='warm'").mean_mV.iloc[0])
rows=[]
for h in np.arange(1.5,5,1/6):
    c=g[g.long_run_h.between(h,h+1/6,inclusive='left')].diode_ch2_voltage_mv.mean()
    b=(c-warm-C3*log(TW/TC))/(TW-TC);a=warm+b*TW+C3*log(TW)
    for _,r in scan.iterrows():
        lo,hi=1.,400.
        for _ in range(55):
            mid=(lo+hi)/2
            if a-b*mid-C3*log(mid)>r.ch2_mV:lo=mid
            else:hi=mid
        rows.append(dict(rank=int(r['rank']),cold_start_h=h,cold_mean_mV=c,T_K=(lo+hi)/2))
pd.DataFrame(rows).to_csv(P/'candidate_cold_window_sensitivity.csv',index=False)
print(pd.DataFrame(rows).groupby('rank').T_K.agg(['min','max']).to_string())
