"""Inspect abrupt early events without fitting a superconducting Tc."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
d=pd.read_csv(ROOT/'data/all_runs_derived.csv.gz',low_memory=False)
d['time']=pd.to_datetime(d.time,utc=True,format='mixed')
events=[('Early setup step','2026-11-27T15:48:52Z'),('Initial cooling step','2026-11-27T16:16:24Z')]
fig,axes=plt.subplots(2,2,figsize=(12,7),sharex='col',layout='constrained')
rows=[]
for i,(label,stamp) in enumerate(events):
 t=pd.Timestamp(stamp); f=d[d.time.between(t-pd.Timedelta(seconds=30),t+pd.Timedelta(seconds=55))].copy()
 f['relative_s']=(f.time-t).dt.total_seconds()
 f['event']=label
 rows.append(f)
 ax=axes[0,i]
 for col,color in [('X_mV','#0072B2'),('Y_mV','#D55E00')]:ax.plot(f.relative_s,f[col],'.-',ms=3,lw=1,label=col,color=color)
 ax.set_title(label+' · '+t.tz_convert('America/Toronto').strftime('%H:%M:%S EST'))
 ax.set_ylabel('Lock-in voltage (mV)');ax.legend()
 ax=axes[1,i]
 for col,color in [('base_plate_K','#0072B2'),('sample_K','#D55E00')]:ax.plot(f.relative_s,f[col],'.-',ms=3,lw=1,label=col,color=color)
 ax.set_ylabel('Provisional temperature (K)');ax.set_xlabel('Seconds relative to event');ax.legend()
 for ax in axes[:,i]:ax.axvline(0,color='#555',ls='--');ax.grid(alpha=.25)
fig.suptitle('Two abrupt voltage decreases at the beginning of the experiment')
for ext in ['png','pdf','svg']:fig.savefig(ROOT/'figures'/('14_early_abrupt_drops.'+ext),dpi=180)
pd.concat(rows).to_csv(ROOT/'data/early_event_rows.csv',index=False)
