"""Compare early drops, room-temperature recovery, and subsequent warming steps."""
from pathlib import Path
import json,zipfile
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
d=pd.read_csv(P/'data/combined_session.csv.gz',low_memory=False)
d['time']=pd.to_datetime(d.timestamp_utc,utc=True,format='mixed')
events=[
 ('Room-temperature drop','2026-11-27T15:48:52Z',(-15,-1),(5,20)),
 ('Room-temperature recovery','2026-11-27T15:52:31Z',(-60,-25),(3,18)),
 ('Cooling drop','2026-11-27T16:16:24Z',(-30,-2),(20,48)),
 ('Warming step near 98 K','2026-11-28T11:20:10Z',(-30,-2),(2,30)),
 ('Warming reverse step near 147 K','2026-11-28T14:58:20Z',(-30,-2),(4,32)),
]
stats=[]
for label,stamp,pre,post in events:
 t=pd.Timestamp(stamp)
 delta=(d.time-t).dt.total_seconds()
 pair=[]
 for interval in (pre,post):
  f=d[delta.between(*interval)&d.valid]
  pair.append(f)
 a,b=pair
 r=dict(event=label,utc=stamp,EST=t.tz_convert('America/Toronto').isoformat(),pre_window_s=str(pre),post_window_s=str(post),n_pre=len(a),n_post=len(b))
 for col in ['X_mV','Y_mV','magnitude_from_XY_mV','base_plate_K','sample_K','diode_ch3_voltage_mv','diode_ch4_voltage_mv','phase_from_XY_deg']:
  r[col+'_before']=a[col].median();r[col+'_after']=b[col].median()
 r['delta_X_mV']=r['X_mV_after']-r['X_mV_before'];r['percent_X']=100*r['delta_X_mV']/r['X_mV_before']
 r['pre_X_sd_mV']=a.X_mV.std();r['post_X_sd_mV']=b.X_mV.std()
 stats.append(r)
pd.DataFrame(stats).to_csv(P/'data/drop_event_statistics.csv',index=False)
settings=[]
for f in sorted((P.parent/'raw').glob('*.zip')):
 with zipfile.ZipFile(f) as z:
  name=next(n for n in z.namelist() if n.endswith('.csv')); m=json.loads(z.read(name+'.json'))
  settings.append(dict(run=f.stem,extra_channels=str(m['arguments']['extra_channels']),**m['lockin_settings']))
pd.DataFrame(settings).to_csv(P/'data/initial_settings_comparison.csv',index=False)
# Show recovery between early runs, including overloads explicitly rather than clipping.
f=d[d.time.between(pd.Timestamp('2026-11-27T15:47:50Z'),pd.Timestamp('2026-11-27T15:54:28Z'))].copy()
f['min']=(f.time-pd.Timestamp('2026-11-27T15:47:50Z')).dt.total_seconds()/60
fig,axes=plt.subplots(3,1,figsize=(11,8),sharex=True,layout='constrained')
for _,q in f.groupby('run'):
 axes[0].plot(q['min'],q.X_mV.where(q.valid),'.-',ms=2,lw=.8,color='#0072B2')
 axes[1].plot(q['min'],q.X_mV,'.-',ms=2,lw=.7,color='#0072B2')
 axes[1].scatter(q.loc[~q.valid,'min'],q.loc[~q.valid,'X_mV'],marker='x',color='#D55E00',s=25)
 axes[2].plot(q['min'],q.base_plate_K,color='#0072B2',lw=.8)
 axes[2].plot(q['min'],q.sample_K,color='#D55E00',lw=.8)
for label,stamp,_,_ in events[:2]:
 x=(pd.Timestamp(stamp)-pd.Timestamp('2026-11-27T15:47:50Z')).total_seconds()/60
 for ax in axes:ax.axvline(x,ls='--',color='#555')
axes[0].set(ylabel='Valid X (mV)',ylim=(.4,1.6));axes[1].set_ylabel('All X (mV)\nOrange × = flagged rows')
axes[2].set(ylabel='Provisional T (K)',xlabel='Minutes since 10:47:50 EST')
axes[2].legend(['Base plate','Sample'],loc='center right')
fig.suptitle('Room-temperature drop and recovery before significant cooling')
for ext in ('png','pdf','svg'):fig.savefig(P/'figures'/('20_room_temperature_drop_recovery.'+ext),dpi=180)
print(pd.DataFrame(stats)[['event','X_mV_before','X_mV_after','percent_X','base_plate_K_before','sample_K_before','Y_mV_before','Y_mV_after','pre_X_sd_mV','post_X_sd_mV']].to_string(index=False))
