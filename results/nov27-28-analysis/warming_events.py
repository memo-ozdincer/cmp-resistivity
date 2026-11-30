"""Identify local warming steps using non-overlapping 15-reading median windows."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
d=pd.read_csv(P/'data/long_run_derived.csv.gz',low_memory=False)
d['time']=pd.to_datetime(d.timestamp_utc,utc=True,format='mixed')
g=d[d.phase.eq('Warming') & d.valid].copy().reset_index(drop=True)
# Compare preceding 15 and subsequent 15 readings centered at a candidate boundary.
g['before']=g.X_mV.rolling(15,min_periods=15).median().shift(1)
g['after']=g.X_mV.iloc[::-1].rolling(15,min_periods=15).median().iloc[::-1]
g['rise']=g.after-g.before
scores=g.rise.copy()
rows=[]
for rank in range(1,9):
 i=scores.idxmax(); r=g.loc[i]
 rows.append(dict(rank=rank,time_utc=r.time.isoformat(),time_EST=r.time.tz_convert('America/Toronto').isoformat(),h=r.h,base_plate_K=r.base_plate_K,sample_K=r.sample_K,before_mV=r.before,after_mV=r.after,rise_mV=r.rise,percent=100*r.rise/r.before))
 scores[(g.h-r.h).abs()<.12]=np.nan
pd.DataFrame(rows).to_csv(P/'data/warming_step_candidates.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))
fig,axes=plt.subplots(2,2,figsize=(12,7),layout='constrained')
near=g[g.base_plate_K.between(90,120)]
ax=axes[0,0];ax.plot(near.base_plate_K,near.X_mV,'.',ms=2,color='#D55E00');ax.axvspan(100,115,color='gray',alpha=.15);ax.set(xlabel='Base plate K',ylabel='X (mV)',title='Warming: expected-transition neighborhood')
ax=axes[0,1];ax.plot(near.h,near.X_mV,lw=.8,color='#D55E00');ax.set(xlabel='Hours from long-run start',ylabel='X (mV)',title='Same readings in time order')
chosen=[rows[0],max((r for r in rows if 90<=r['base_plate_K']<=115),key=lambda r:r['rise_mV'])]
for ax,r in zip(axes[1],chosen):
 t=pd.Timestamp(r['time_utc']);f=g[g.time.between(t-pd.Timedelta(seconds=60),t+pd.Timedelta(seconds=60))]
 ax.plot((f.time-t).dt.total_seconds(),f.X_mV,'.-',lw=.8,ms=3,color='#D55E00')
 ax.axhline(r['before_mV'],ls='--',color='#777');ax.axhline(r['after_mV'],ls='--',color='#777');ax.axvline(0,color='gray',ls=':')
 ax.set(title=f"{r['base_plate_K']:.1f} K base plate · +{r['rise_mV']*1000:.1f} µV",xlabel='Seconds relative to candidate step',ylabel='X (mV)')
for ax in axes.flat:ax.grid(alpha=.23)
fig.suptitle('Warming voltage increases: transition-range feature and strongest local step')
for ext in ['png','pdf','svg']:fig.savefig(P/'figures'/('15_warming_step_search.'+ext),dpi=180)
# Compare the reverse-direction event near the cooling step's indicated temperatures.
fig,axes=plt.subplots(2,2,figsize=(11,6.5),sharex='col',layout='constrained')
for i,(label,t) in enumerate([('Cooling','2026-11-27T16:16:24Z'),('Warming','2026-11-28T14:58:20Z')]):
 t=pd.Timestamp(t)
 f=d[d.time.between(t-pd.Timedelta(seconds=45),t+pd.Timedelta(seconds=75)) & d.valid]
 x=(f.time-t).dt.total_seconds()
 axes[0,i].plot(x,f.X_mV,'.-',lw=.9,ms=3,label='X');axes[0,i].set_title(label+' · '+t.tz_convert('America/Toronto').strftime('%H:%M:%S EST'));axes[0,i].set_ylabel('X (mV)')
 for col,lab in [('base_plate_K','Base plate'),('sample_K','Sample')]:axes[1,i].plot(x,f[col],'.-',ms=2,lw=.8,label=lab)
 axes[1,i].set_ylabel('Provisional T (K)');axes[1,i].set_xlabel('Seconds relative to visible step');axes[1,i].legend()
 for ax in axes[:,i]:ax.axvline(0,color='#777',ls='--');ax.grid(alpha=.25)
fig.suptitle('Opposite-direction steps near similar indicated temperatures\nVoltage scales differ; warming recovery is much smaller')
for ext in ['png','pdf','svg']:fig.savefig(P/'figures'/('16_matched_temperature_steps.'+ext),dpi=180)
