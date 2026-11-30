"""Fit the handout's log model with fixed original-code c3 from measured session anchors."""
from pathlib import Path
import json,sys,math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from sensor_calibration import profile_coefficients,load_profile,invert_fixed_log
OUT=P/'recalibrated';OUT.mkdir(exist_ok=True)
d=pd.read_csv(P/'legacy/data/combined_session.csv.gz',low_memory=False)
d['time']=pd.to_datetime(d.timestamp_utc,utc=True,format='mixed')
start=pd.Timestamp('2026-11-27T16:03:56.241428Z')
d['long_run_h']=(d.time-start).dt.total_seconds()/3600
warm=d[(d.time<pd.Timestamp('2026-11-27T15:54:29Z'))&d.valid]
cold=d[d.long_run_h.between(4,5,inclusive='left')&d.valid]
columns={'base_plate':'diode_voltage_mv','sample':'diode_ch2_voltage_mv'}
TW,TC,C3=296.65,77.,.405
profile={'id':'nov27-measured-anchors-log-fixed-v1','status':'provisional','model':'log-fixed','c3_mv':C3,'sensors':{},'limitations':['Warm interval is the user-confirmed pre-LN2 baseline, assigned 23.5 C.','Cold interval is hours 4–5 of the long run, assigned nominal 77 K for both identified sensors at user request; sample equilibrium is not independently established.','c3=0.405 mV taken from original supplied code, not fitted independently.','Only ch1 and ch2 have both anchors. Ch3/4 remain unidentified.','Retains extrapolated temperatures and raw voltages; absolute accuracy and model validity not independently established.']}
stats=[]
for sensor,col in columns.items():
 for label,f,T in [('warm',warm,TW),('cold',cold,TC)]:
  v=f[col].dropna()
  stats.append(dict(sensor=sensor,interval=label,temperature_K=T,n=len(v),start_utc=f.time.iloc[0].isoformat(),end_utc=f.time.iloc[-1].isoformat(),mean_mV=v.mean(),SD_mV=v.std(),median_mV=v.median(),min_mV=v.min(),max_mV=v.max(),se_naive_mV=v.std()/np.sqrt(len(v))))
 a,b=stats[-2:]
 profile['sensors'][sensor]={'channel':1 if sensor=='base_plate' else 2,'warm':{'temperature_k':TW,'voltage_mv':a['mean_mV']},'cold':{'temperature_k':TC,'voltage_mv':b['mean_mV']},'provenance':f'Nov 27 combined CSV: warm before 15:54:29 UTC; cold long-run hours 4–5. Mean valid readings. See recalibrated/reference_statistics.csv.'}
profile_path=ROOT/'calibrations/nov27-measured-anchors.json'
profile_path.write_text(json.dumps(profile,indent=2)+'\n')
profile=load_profile(profile_path)
pd.DataFrame(stats).to_csv(OUT/'reference_statistics.csv',index=False)
def vec(v,params):
 c1,c2,c3=params
 v=np.asarray(v,float); lo=np.full(v.shape,-700.);hi=np.log(np.maximum(1000,abs(c1-v)/c2+1000))
 for _ in range(65):
  mid=(lo+hi)/2; positive=c1-c2*np.exp(mid)-c3*mid>v
  lo=np.where(positive,mid,lo);hi=np.where(positive,hi,mid)
 return np.where(np.isfinite(v),np.exp((lo+hi)/2),np.nan)
coeffs=[]
for sensor,col in columns.items():
 spec=profile['sensors'][sensor];params=profile_coefficients(profile,spec)
 coeffs.append(dict(sensor=sensor,c1_mV=params[0],c2_mV_per_K=params[1],c3_mV=params[2]))
 d[sensor+'_new_K']=vec(d[col],params)
 d[sensor+'_new_quality']=np.where(d[col].isna(),'not_read',np.where(d[col].between(spec['warm']['voltage_mv'],spec['cold']['voltage_mv']),'provisional_log_fixed','extrapolated'))
 for name in ('warm','cold'):
  a=spec[name]
  assert abs(invert_fixed_log(a['voltage_mv'],*params)-a['temperature_k'])<1e-9
pd.DataFrame(coeffs).to_csv(OUT/'coefficients.csv',index=False)
# Apply same operational time phases, not silently redefine based on new anchors.
d['phase']=np.where(d.long_run_h<0,'Earlier runs',np.where(d.long_run_h<1.463333465,'Cooling',np.where(d.long_run_h<=17.424886534444447,'Cold hold','Warming')))
d['new_calibration_id']=profile['id']
d.to_csv(OUT/'combined_recalibrated.csv.gz',index=False,compression='gzip')
g=d[d.valid].copy()
colors={'Earlier runs':'#9467bd','Cooling':'#0072B2','Cold hold':'#009E73','Warming':'#D55E00'}
events=[('Room-temp drop','2026-11-27T15:48:52Z'),('Room-temp recovery','2026-11-27T15:52:31Z'),('Cooling drop','2026-11-27T16:16:24Z'),('Warming step 1','2026-11-28T11:20:10Z'),('Warming step 2','2026-11-28T11:55:36Z'),('Warming matching step','2026-11-28T14:58:20Z')]
ev=[]
for label,t in events:
 t=pd.Timestamp(t);r=d.loc[(d.time-t).abs().idxmin()]
 ev.append(dict(event=label,time_EST=r.time.tz_convert('America/Toronto').isoformat(),base_plate_old_K=r.base_plate_K,sample_old_K=r.sample_K,base_plate_new_K=r.base_plate_new_K,sample_new_K=r.sample_new_K,base_plate_mV=r.diode_voltage_mv,sample_mV=r.diode_ch2_voltage_mv,ch3_mV=r.diode_ch3_voltage_mv,ch4_mV=r.diode_ch4_voltage_mv,X_mV=r.X_mV,quality=r.quality))
pd.DataFrame(ev).to_csv(OUT/'event_temperatures.csv',index=False)
# sensitivity to cold interval: 10-minute blocks around plateau; use actual block means
sens=[]
for h in np.arange(1.5,5,1/6):
 f=g[g.long_run_h.between(h,h+1/6,inclusive='left')]
 if len(f)<20:continue
 for sensor,col in columns.items():
  spec=dict(profile['sensors'][sensor]);spec['cold']={'temperature_k':TC,'voltage_mv':float(f[col].mean())}
  params=profile_coefficients(profile,spec)
  for row in ev:
   v=row['base_plate_mV' if sensor=='base_plate' else 'sample_mV']
   sens.append(dict(sensor=sensor,cold_start_h=h,cold_mean_mV=f[col].mean(),cold_sd_mV=f[col].std(),event=row['event'],event_K=invert_fixed_log(v,*params)))
pd.DataFrame(sens).to_csv(OUT/'cold_window_sensitivity.csv',index=False)
def save(fig,name):
 for ext in ['png','pdf','svg']:fig.savefig(OUT/(name+'.'+ext),dpi=180)
 plt.close(fig)
# Reference audit and fitted curves.
fig,ax=plt.subplots(2,2,figsize=(12,7),layout='constrained')
for i,(sensor,col) in enumerate(columns.items()):
 a=ax[i,0];a.scatter((warm.time-warm.time.iloc[0]).dt.total_seconds()/60,warm[col],s=5,alpha=.6);a.axhline(profile['sensors'][sensor]['warm']['voltage_mv'],ls='--',color='gray');a.set(xlabel='Minutes from first uploaded reading',ylabel='mV',title=sensor.replace('_',' ').title()+' warm reference')
 a=ax[i,1];a.plot(cold.long_run_h,cold[col],lw=.6);a.axhline(profile['sensors'][sensor]['cold']['voltage_mv'],ls='--',color='gray');a.set(xlabel='Hours into long run',ylabel='mV',title=sensor.replace('_',' ').title()+' cold reference, assigned 77 K')
 for a in ax[i]:a.grid(alpha=.2)
fig.suptitle('Actual warm and late cold reference intervals (different sensor variability)')
save(fig,'01_reference_windows')
fig,ax=plt.subplots(1,2,figsize=(11,4.6),layout='constrained')
for a,(sensor,_) in zip(ax,columns.items()):
 s=profile['sensors'][sensor];c1,c2,c3=profile_coefficients(profile,s);T=np.linspace(60,310,400)
 a.plot(T,c1-c2*T-c3*np.log(T),label='Handout log model')
 a.plot(T,s['warm']['voltage_mv']+(T-TW)*(s['cold']['voltage_mv']-s['warm']['voltage_mv'])/(TC-TW),'--',label='Linear, same anchors')
 a.scatter([TW,TC],[s['warm']['voltage_mv'],s['cold']['voltage_mv']],color='#D55E00',label='Measured reference means');a.set(xlabel='T (K)',ylabel='V (mV)',title=sensor.replace('_',' ').title());a.grid(alpha=.2);a.legend(fontsize=8)
save(fig,'02_calibration_curves')
fig,ax=plt.subplots(2,1,figsize=(11,7),sharex=True,layout='constrained')
for a,sensor in zip(ax,columns):
 for _,f in d.groupby('run'):
  t=f.session_elapsed_s/3600
  a.plot(t,f[sensor+'_K'],color='#999',lw=.8)
  a.plot(t,f[sensor+'_new_K'],color='#0072B2',lw=.9)
 a.axhspan(100,115,color='gray',alpha=.15);a.set_ylabel(sensor.replace('_',' ').title()+' K');a.grid(alpha=.2)
ax[0].legend(['Previous linear profile','Recalibrated log profile'],loc='best');ax[-1].set_xlabel('Hours since first uploaded reading')
fig.suptitle('Temperature estimates before and after measured-anchor recalibration')
save(fig,'03_temperature_comparison')
fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
for i,sensor in enumerate(columns):
 for j,which in enumerate(['full','zoom']):
  a=axes[i,j]
  for phase,color in colors.items():
   f=g[g.phase.eq(phase)]
   a.scatter(f[sensor+'_new_K'],f.X_mV,s=3,alpha=.25,color=color,label=phase,rasterized=True)
  a.axvspan(100,115,color='gray',alpha=.14);a.set(xlabel=sensor.replace('_',' ').title()+' recalibrated T (K)',ylabel='X (mV)',ylim=(0,1.6 if which=='full' else .9));a.grid(alpha=.2)
  if which=='zoom':a.set_xlim(65,160)
axes[0,0].legend(fontsize=8)
fig.suptitle('Combined X versus measured-anchor log calibration — full range and transition zoom')
save(fig,'04_voltage_temperature_recalibrated')
fig,ax=plt.subplots(2,1,figsize=(11,7),sharex=True,layout='constrained')
for label,col in [('1 base plate','diode_voltage_mv'),('2 reported sample','diode_ch2_voltage_mv'),('3 unknown','diode_ch3_voltage_mv'),('4 unknown','diode_ch4_voltage_mv')]:
 for i,(_,f) in enumerate(d.groupby('run')):
  ax[0].plot(f.session_elapsed_s/3600,f[col],lw=.7,label=label if i==4 else None)
f=d[d.long_run_h>=0];ax[1].plot(f.session_elapsed_s/3600,f.diode_ch4_voltage_mv-f.diode_ch2_voltage_mv,lw=.7,color='#CC79A7')
ax[0].legend();ax[0].set_ylabel('Raw diode mV');ax[1].set(xlabel='Hours since first uploaded reading',ylabel='Ch4 − ch2 (mV)')
for a in ax:a.grid(alpha=.2)
fig.suptitle('Sensor identification clues: raw diode voltages and ch4–ch2 difference')
save(fig,'05_channel_identity_clues')
fig,axes=plt.subplots(2,1,figsize=(10,7),layout='constrained')
for a,sensor in zip(axes,columns):
 for phase,color in colors.items():
  f=g[g.phase.eq(phase)];a.scatter(f[sensor+'_new_K'],f.X_mV,s=3,alpha=.15,color=color,rasterized=True)
 for r in ev:
  T=r[sensor+'_new_K'];a.scatter(T,r['X_mV'],s=36,color='black',marker='x');a.annotate(str(ev.index(r)+1),(T,r['X_mV']),xytext=(-5,8 if r['event']!='Warming step 2' else -13),ha='right' if T>280 else 'left',textcoords='offset points',fontsize=8)
 a.axvspan(100,115,color='gray',alpha=.12);a.set(xlabel=sensor.replace('_',' ').title()+' recalibrated T (K)',ylabel='X (mV)',ylim=(0,1.5));a.grid(alpha=.2)
fig.suptitle('Event locations after recalibration\n1 room drop · 2 recovery · 3 cooling drop · 4/5 warming steps · 6 matched warming')
save(fig,'06_event_temperature_locations')
print(pd.DataFrame(stats).to_string(index=False))
print(pd.DataFrame(ev)[['event','base_plate_old_K','sample_old_K','base_plate_new_K','sample_new_K']].to_string(index=False))
print('New range',d[['base_plate_new_K','sample_new_K']].agg(['min','max']).to_string())

# Warming zoom on the actual recalibrated sample axis, with reference-band markers.
fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
f=g[g.phase.eq('Warming')]
for a,sensor in zip(axes,columns):
    q=f[f[sensor+'_new_K'].between(85,155)]
    a.scatter(q[sensor+'_new_K'],q.X_mV,s=5,alpha=.35,color='#D55E00',rasterized=True)
    a.axvspan(100,115,color='gray',alpha=.15)
    r=ev[3]; a.scatter(r[sensor+'_new_K'],r['X_mV'],marker='x',s=70,c='black',label='Warming step 1')
    a.set(xlabel=sensor.replace('_',' ').title()+' recalibrated T (K)',ylabel='X (mV)',xlim=(85,155),ylim=(.15,.24));a.grid(alpha=.2);a.legend()
fig.suptitle('Warming close-up using the new sample and base plate calibration')
save(fig,'07_warming_transition_zoom')
# Sample cold reference choice sensitivity as actual data-derived range, not a confidence interval.
s=pd.DataFrame(sens); fig,a=plt.subplots(figsize=(10,5),layout='constrained')
for event,color in [('Cooling drop','#0072B2'),('Warming matching step','#009E73'),('Warming step 1','#D55E00')]:
 f=s[(s.sensor=='sample')&(s.event==event)]
 a.plot(f.cold_start_h,f.event_K,'o-',ms=3,label=event,color=color)
a.axhspan(100,115,color='gray',alpha=.15);a.set(xlabel='Cold calibration window start (hours into long run, 10 min windows)',ylabel='Recalibrated sample event T (K)');a.grid(alpha=.2);a.legend()
fig.suptitle('How much do inferred event temperatures depend on the cold-reference interval?')
save(fig,'08_cold_reference_sensitivity')
# Channel 4 spike: preserve raw observations, no identity or causal assignment.
t=pd.Timestamp('2026-11-27T16:18:12Z');f=d[d.time.between(t-pd.Timedelta(seconds=100),t+pd.Timedelta(seconds=120))]
fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True,layout='constrained')
x=(f.time-t).dt.total_seconds()
axes[0].plot(x,f.diode_ch2_voltage_mv,'.-',ms=3,label='Ch2');axes[0].plot(x,f.diode_ch4_voltage_mv,'.-',ms=3,label='Ch4');axes[0].set_ylabel('Raw mV');axes[0].legend()
axes[1].plot(x,f.X_mV,'.-',ms=3,label='X');axes[1].plot(x,f.Y_mV,'.-',ms=3,label='Y');axes[1].set(ylabel='mV',xlabel='Seconds relative to ch4 maximum');axes[1].legend()
for a in axes:a.axvline(0,ls='--',color='gray');a.grid(alpha=.2)
fig.suptitle('Channel 4 transient near early cooling: possible connection disturbance')
save(fig,'09_ch4_transient')
