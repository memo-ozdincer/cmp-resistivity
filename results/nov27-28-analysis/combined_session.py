"""Full chronologically merged experiment, preserving restart gaps."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parent
d=pd.read_csv(P/'data/all_runs_derived.csv.gz',low_memory=False)
d['time']=pd.to_datetime(d.timestamp_utc,utc=True,format='mixed')
assert d.time.is_monotonic_increasing and not d.time.duplicated().any()
d['session_elapsed_s']=(d.time-d.time.iloc[0]).dt.total_seconds()
groups=list(d.groupby('run',sort=False))
colors=['#9467bd','#009E73','#CC79A7','#56B4E9','#D55E00']
gaps=[]
for (r,a),(s,b) in zip(groups[:-1],groups[1:]):
 gaps.append({'from_run':r,'to_run':s,'last_utc':a.time.iloc[-1].isoformat(),'next_utc':b.time.iloc[0].isoformat(),'gap_s':(b.time.iloc[0]-a.time.iloc[-1]).total_seconds()})
pd.DataFrame(gaps).to_csv(P/'data/restart_gaps.csv',index=False)
# Preserve original sample numbers and start times, do not artificially stitch elapsed_s.
d.to_csv(P/'data/combined_session.csv.gz',index=False,compression='gzip')
fig,axes=plt.subplots(3,1,figsize=(12,8),sharex=True,layout='constrained')
for i,((run,f),color) in enumerate(zip(groups,colors),1):
 t=f.time
 axes[0].plot(t,f.base_plate_K,color=color,marker='.' if len(f)<10 else None,lw=1,label=f'Run {i} ({len(f):,})')
 axes[1].plot(t,f.sample_K,color=color,marker='.' if len(f)<10 else None,lw=1)
 axes[2].plot(t,f.X_mV.where(f.valid),color=color,marker='.' if len(f)<10 else None,lw=1)
for gap in gaps:
 for ax in axes:ax.axvspan(pd.Timestamp(gap['last_utc']),pd.Timestamp(gap['next_utc']),color='#999',alpha=.16)
for ax,label in zip(axes,['Base plate T (K)','Sample T (K)','Lock-in X (mV)']):
 ax.grid(alpha=.25);ax.set_ylabel(label)
axes[0].legend(ncol=3,fontsize=8);axes[2].set_ylim(0,1.6)
axes[2].xaxis.set_major_formatter(mdates.DateFormatter('%m/%d %H:%M',tz=ZoneInfo('America/Toronto')))
axes[2].set_xlabel('Toronto time (EST)')
fig.suptitle(f'Entire session — all {len(d):,} recorded rows across {len(groups)} acquisitions\nGray bands mark restart gaps; invalid electrical readings omitted')
for ext in ['png','pdf','svg']:fig.savefig(P/'figures'/('17_combined_session.'+ext),dpi=180)
# Same plot zoomed on morning; show all runs and both distinct early steps.
for ax in axes:ax.set_xlim(pd.Timestamp('2026-11-27T15:45:00Z'),pd.Timestamp('2026-11-27T16:25:00Z'))
axes[2].xaxis.set_major_formatter(mdates.DateFormatter('%H:%M',tz=ZoneInfo('America/Toronto')))
fig.suptitle('Nov 27 morning — baseline, four restarts and initial cooling\nSeparate traces by run; gray gaps contain no uploaded readings')
for ext in ['png','pdf','svg']:fig.savefig(P/'figures'/('18_morning_restarts_zoom.'+ext),dpi=180)
plt.close(fig)
# Full temperature view of all segments, avoiding line joins across restarts.
fig,axes=plt.subplots(1,2,figsize=(12,5),sharey=True,layout='constrained')
for i,((run,f),color) in enumerate(zip(groups,colors),1):
 q=f[f.valid]
 for ax,col in zip(axes,['base_plate_K','sample_K']):
  ax.scatter(q[col],q.X_mV,s=4,alpha=.35,color=color,rasterized=True,label=f'Run {i}')
for ax,label in zip(axes,['Base plate','Sample']):
 ax.set(xlabel=label+' provisional temperature (K)',ylim=(0,1.6));ax.grid(alpha=.25)
axes[0].set_ylabel('Lock-in X (mV)');axes[0].legend(markerscale=3)
fig.suptitle('Combined voltage–temperature data, including room-temperature restarts')
for ext in ['png','pdf','svg']:fig.savefig(P/'figures'/('19_combined_voltage_temperature.'+ext),dpi=180)
print('Merged',len(d),'rows; gaps:',gaps)
