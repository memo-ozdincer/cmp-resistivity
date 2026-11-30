"""Reproduce all analysis from the frozen real-run ZIPs; no instrument or network calls."""
from pathlib import Path
import hashlib, io, json, zipfile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
FIG=ROOT/'figures'; DATA=ROOT/'data'
FIG.mkdir(exist_ok=True); DATA.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.grid':True,'grid.alpha':.22,'figure.dpi':120,'svg.fonttype':'none'})
PROFILE={'base_plate':(433.18815384615385,981.166),'sample':(28.08,619.0)}
TW,TC=296.65,77.
frames=[]; inventory=[]; metadata={}
for path in sorted((ROOT.parent/'raw').glob('*.zip')):
    with zipfile.ZipFile(path) as z:
        name=next(n for n in z.namelist() if n.endswith('.csv'))
        meta=json.loads(z.read(name+'.json')); metadata[path.stem]=meta
        assert not meta['simulated']
        manifest=json.loads(z.read('backup_manifest.json'))
        for n,entry in manifest['files'].items():
            assert hashlib.sha256(z.read(n)).hexdigest()==entry['sha256'],n
        f=pd.read_csv(io.BytesIO(z.read(name)))
        f['run']=path.stem
        f['time']=pd.to_datetime(f.timestamp_utc,utc=True,format='mixed')
        assert f.time.is_monotonic_increasing and not f.time.duplicated().any()
        inventory.append(dict(run=path.stem,rows=len(f),start=f.time.iloc[0].isoformat(),end=f.time.iloc[-1].isoformat(),status=meta['status'], error=meta.get('error',''),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),meta_rows=meta.get('rows')))
        frames.append(f)
allruns=pd.concat(frames,ignore_index=True).sort_values('time')
assert not allruns.time.duplicated().any()
for sensor,(vw,vc) in PROFILE.items():
    col='diode_voltage_mv' if sensor=='base_plate' else 'diode_ch2_voltage_mv'
    allruns[sensor+'_K']=TW+(allruns[col]-vw)*(TC-TW)/(vc-vw)
allruns['X_mV']=allruns.lockin_x_v*1000
allruns['Y_mV']=allruns.lockin_y_v*1000
allruns['magnitude_from_XY_mV']=np.hypot(allruns.X_mV,allruns.Y_mV)
allruns['phase_from_XY_deg']=np.degrees(np.arctan2(allruns.Y_mV,allruns.X_mV))
allruns['valid']=allruns.quality.eq('ok') & allruns.X_mV.notna() & allruns.Y_mV.notna()
allruns.to_csv(DATA/'all_runs_derived.csv.gz',index=False,compression='gzip')
pd.DataFrame(inventory).to_csv(DATA/'run_inventory.csv',index=False)
run=max(frames,key=len).run.iloc[0]
d=allruns[allruns.run.eq(run)].copy()
d['h']=(d.time-d.time.iloc[0]).dt.total_seconds()/3600
cold=d.base_plate_K<=78
a,b=d.loc[cold,'h'].iloc[[0,-1]]
d['phase']=np.select([d.h<a,d.h<=b],['Cooling','Cold hold'],default='Warming')
d['R_assuming_79p8mA_mohm']=d.X_mV/.0798
d.to_csv(DATA/'long_run_derived.csv.gz',index=False,compression='gzip')
g=d[d.valid].copy()
colors={'Cooling':'#0072B2','Cold hold':'#009E73','Warming':'#D55E00'}
figures=[]
def save(fig,name,caption):
    for ext in ('png','pdf','svg'): fig.savefig(FIG/(name+'.'+ext),dpi=180,bbox_inches='tight')
    plt.close(fig); figures.append((name,caption))
def span(ax):
    ax.axvspan(a,b,color='#009E73',alpha=.07)
def trace(ax,col,label,color=None):
    gap=d.h.diff().gt(10/3600)
    ax.plot(d.h,d[col].mask(gap),lw=.8,label=label,color=color)
def scatter(ax,x,y='X_mV',phases=None):
    for phase,color in colors.items():
        if phases and phase not in phases: continue
        f=g[g.phase.eq(phase)]
        ax.scatter(f[x],f[y],s=3,alpha=.2,color=color,label=phase,rasterized=True)
    ax.set_ylabel('X (mV)' if y=='X_mV' else y)
def scanband(ax):
    ax.axvspan(100,115,color='#777777',alpha=.12,label='Bi-2223 search band (100–115 K)')
def timeband(ax):
    ax.set_xlabel('Hours from long-run start')
fig,ax=plt.subplots(3,1,figsize=(11,8),sharex=True,layout='constrained')
trace(ax[0],'base_plate_K','Base plate');trace(ax[0],'sample_K','Sample')
ax[0].set_ylabel('Provisional T (K)');ax[0].legend();ax[0].axhspan(100,115,color='gray',alpha=.12)
trace(ax[1],'X_mV','X');trace(ax[1],'Y_mV','Y');ax[1].set_ylim(0,1.6);ax[1].set_ylabel('Voltage (mV)');ax[1].legend()
trace(ax[2],'diode_ch3_voltage_mv','Unknown ch3');trace(ax[2],'diode_ch4_voltage_mv','Unknown ch4');ax[2].legend();ax[2].set_ylabel('Raw voltage (mV)');timeband(ax[2])
for q in ax:span(q)
fig.suptitle('34.9-hour run: temperature, lock-in and unidentified thermodiodes')
save(fig,'01_long_run_overview','Shaded interval is the operational cold hold (base plate ≤78 K, first to last crossing). Main signal scale excludes high spikes visually; all original rows preserved.')
fig,ax=plt.subplots(2,2,figsize=(11,7),sharex=True,layout='constrained')
for i,q in enumerate(ax.flat,1):
 col='diode_voltage_mv' if i==1 else f'diode_ch{i}_voltage_mv'
 trace(q,col,f'Ch{i}');q.set_ylabel('Diode mV');q.set_title({1:'Ch1 base plate',2:'Ch2 sample (reported)',3:'Ch3 unidentified',4:'Ch4 unidentified'}[i]);span(q)
for q in ax[-1]:timeband(q)
save(fig,'02_all_four_raw_diodes','Channel 3 reaches ~991 mV, while channel 2 does not reach its assumed 619 mV anchor. Mapping must be independently traced.')
fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained',sharey=True)
for q,col in zip(ax,['base_plate_K','sample_K']):
 scatter(q,col);scanband(q);q.set_xlabel(col.replace('_K','').replace('_',' ').title()+' T (K)');q.set_ylim(0,1.6)
ax[0].legend(markerscale=3);fig.suptitle('Voltage vs both calibrated temperature estimates')
save(fig,'03_voltage_vs_both_temperatures','Same electrical measurements against two temperature estimates. Sample never reaches literature search band under current calibration.')
for phase,num in [('Cooling','04'),('Warming','05')]:
 fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained')
 scatter(ax[0],'base_plate_K',phases=[phase]);scanband(ax[0]);ax[0].set(xlim=(75,125),ylim=(0,.9 if phase=='Cooling' else .35),xlabel='Base plate temperature (K)')
 scatter(ax[1],'sample_K',phases=[phase]);ax[1].set(xlabel='Sample temperature (K)',ylim=(0,.9 if phase=='Cooling' else .35))
 fig.suptitle(phase+' — search for superconducting transition')
 save(fig,num+'_'+phase.lower()+'_zoom','100–115 K shaded on base plate axis; sample axis shows measured range. No smoothing; y zoom differs between directions.')
fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained')
scatter(ax[0],'base_plate_K');scanband(ax[0]);ax[0].set(xlim=(75,125),ylim=(0,.9),xlabel='Base plate T (K)');ax[0].legend(markerscale=3)
scatter(ax[1],'base_plate_K',phases=['Warming']);scanband(ax[1]);ax[1].set(xlim=(75,125),ylim=(.10,.28),xlabel='Base plate T (K)')
fig.suptitle('Cooling versus warming: same range, then expanded warming voltage')
save(fig,'06_hysteresis_and_warming_detail','Large separation between cooling and warming curves, with no corresponding return to initial voltage.')
fig,ax=plt.subplots(2,1,figsize=(10,6),sharex=True,layout='constrained')
f=d[d.phase.eq('Cold hold')];ax[0].plot(f.h,f.base_plate_K,lw=.8,label='Base plate');ax[0].set_ylabel('Base plate K');ax[0].legend()
ax[1].plot(f.h,f.X_mV,lw=.7,label='X');ax[1].plot(f.h,f.Y_mV,lw=.7,label='Y');ax[1].set(ylabel='mV',ylim=(0,.8));ax[1].legend();timeband(ax[1])
save(fig,'07_cold_hold_drift','Voltage continues falling during nearly constant base plate temperature; time dependence confounds R(T).')
fig,ax=plt.subplots(2,1,figsize=(10,6),sharex=True,layout='constrained')
for col in ['X_mV','Y_mV','magnitude_from_XY_mV']:trace(ax[0],col,col)
ax[0].set(ylim=(0,1.6),ylabel='Voltage (mV)');ax[0].legend()
trace(ax[1],'phase_from_XY_deg','atan2(Y,X)');ax[1].set_ylabel('Phase (degrees)');timeband(ax[1]);span(ax[1])
save(fig,'08_xy_magnitude_phase','Phase calculated from reported X and Y. Sequential readouts may disagree with independently queried magnitude/phase during transients.')
# all segments time plot distinguishes instrument restarts
fig,ax=plt.subplots(2,1,figsize=(11,6),sharex=True,layout='constrained')
for runid,f in allruns.groupby('run'):
 t=(f.time-allruns.time.iloc[0]).dt.total_seconds()/3600
 ax[0].plot(t,f.base_plate_K,lw=.8,label=runid);ax[0].plot(t,f.sample_K,lw=.7,ls='--')
 ax[1].plot(t,f.X_mV.where(f.valid),lw=.7)
ax[0].set_ylabel('T (K), solid base / dashed sample');ax[0].legend(fontsize=7);ax[1].set(ylabel='X (mV)',xlabel='Hours from first saved segment',ylim=(0,1.6))
save(fig,'09_all_real_segments','Includes early runs; each run plotted separately, not bridged across missing intervals.')
# binned medians and within-bin 16–84% spread (not independent statistical confidence intervals)
bins=[]
for phase,f in g.groupby('phase'):
 for sensor in ['base_plate_K','sample_K']:
  for lo,q in f.groupby(np.floor(f[sensor]).astype(int)):
   bins.append(dict(phase=phase,sensor=sensor,low_K=lo,high_K=lo+1,n=len(q),median_mV=q.X_mV.median(),p16_mV=q.X_mV.quantile(.16),p84_mV=q.X_mV.quantile(.84),sd_mV=q.X_mV.std()))
bins=pd.DataFrame(bins);bins.to_csv(DATA/'temperature_bins_1K.csv',index=False)
fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
for phase,color in colors.items():
 q=bins[(bins.phase==phase)&(bins.sensor=='base_plate_K')&(bins.n>=5)].sort_values('low_K')
 ax.errorbar(q.low_K+.5,q.median_mV,yerr=[q.median_mV-q.p16_mV,q.p84_mV-q.median_mV],fmt='.',ms=4,color=color,label=phase,alpha=.8,capsize=1)
scanband(ax);ax.set(xlim=(75,125),ylim=(0,.9),xlabel='Base plate temperature bin (K)',ylabel='Median X (mV)');ax.legend()
save(fig,'10_binned_voltage_spread','1 K median and 16–84 percentile bars, at least five rows per bin. Temporal drift and correlation mean these are descriptive spreads, not confidence intervals.')
# uncertainty: actual block statistics, and calibration parameter sensitivity
windows=[]
for label,start,end in [('first 10 min',0,1/6),('early cold',3,3+1/6),('late cold',16,16+1/6),('last 10 min',d.h.max()-1/6,d.h.max())]:
 f=g[g.h.between(start,end)]; q=f.X_mV
 if len(f)<3:continue
 blocks=f.groupby(np.floor(f.h*60)).X_mV.mean()
 windows.append(dict(window=label,n=len(f),start_h=start,end_h=end,base_K_median=f.base_plate_K.median(),sample_K_median=f.sample_K.median(),X_mean_mV=q.mean(),X_sd_mV=q.std(),X_median_mV=q.median(),Y_sd_mV=f.Y_mV.std(),X_first_difference_sd_over_sqrt2_mV=q.diff().std()/np.sqrt(2),one_minute_block_means_sd_mV=blocks.std(),blocks=len(blocks),X_linear_drift_mV_per_h=np.polyfit(f.h,q,1)[0]))
pd.DataFrame(windows).to_csv(DATA/'uncertainty_repeatability.csv',index=False)
sensitivity=[]
for sensor,(vw,vc) in PROFILE.items():
 for v in [vw,(vw+vc)/2,vc,g['diode_voltage_mv' if sensor=='base_plate' else 'diode_ch2_voltage_mv'].max()]:
  w=(v-vw)/(vc-vw); k=(TC-TW)/(vc-vw)
  sensitivity.append(dict(sensor=sensor,voltage_mV=v,T_K=TW+w*(TC-TW),dT_dV_K_per_mV=k,dT_dVwarm_K_per_mV=-k*(1-w),dT_dVcold_K_per_mV=-k*w,dT_dTwarm=1-w,dT_dTcold=w,example_uT_K_if_all_voltage_u1mV_and_anchor_T_u1K=np.sqrt(k*k+(k*(1-w))**2+(k*w)**2+(1-w)**2+w*w)))
pd.DataFrame(sensitivity).to_csv(DATA/'calibration_sensitivity.csv',index=False)
fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained')
for q,(sensor,(vw,vc)) in zip(ax,PROFILE.items()):
 v=np.linspace(vw,vc,250);w=(v-vw)/(vc-vw);t=TW+w*(TC-TW)
 for delta in [-10,0,10]:
  q.plot(v,TW+(v-vw)*(TC-TW)/(vc+delta-vw),label=f'Cold anchor {vc+delta:.1f} mV')
 q.set(title=sensor.replace('_',' ').title(),xlabel='Diode voltage (mV)',ylabel='Model T (K)');q.legend(fontsize=8)
save(fig,'11_calibration_sensitivity','Illustrative ±10 mV change of cold anchor only; scenario, not measured uncertainty.')
fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
for phase,color in colors.items():
 f=g[g.phase.eq(phase)];ax.scatter(f.base_plate_K,f.X_mV/.0798,s=3,alpha=.2,rasterized=True,color=color,label=phase)
ax.set(xlabel='Base plate T (K)',ylabel='Conditional X/I (mΩ)',ylim=(0,20));ax.legend(markerscale=3)
save(fig,'12_conditional_resistance','Assumes unchanged 79.8 mA RMS from previous bench check and unity gain/phase alignment; not a verified resistance or resistivity.')
# unidentified channel diagnostic, no inferred temperature calibration
fig,ax=plt.subplots(1,2,figsize=(11,5),layout='constrained')
for q,col in zip(ax,['diode_ch3_voltage_mv','diode_ch4_voltage_mv']):
 scatter(q,col);q.set(xlabel=col.replace('_',' '),ylim=(0,1.6));q.legend(markerscale=3)
save(fig,'13_voltage_vs_unidentified_channels','Raw diode voltage only, useful for investigating the physical sensor mapping; no assumed conversion.')
summary=dict(rows=len(d),all_real_rows=len(allruns),valid=int(d.valid.sum()),run=run,start=d.time.iloc[0].isoformat(),end=d.time.iloc[-1].isoformat(),hours=float(d.h.max()),cold_start_h=float(a),cold_end_h=float(b),min_base_K=float(d.base_plate_K.min()),min_sample_K=float(d.sample_K.min()),end_base_K=float(d.base_plate_K.iloc[-1]),end_sample_K=float(d.sample_K.iloc[-1]),period_median_s=float(d.time.diff().dt.total_seconds().median()),read_duration_median_s=float(d.read_duration_s.median()),max_gap_s=float(d.time.diff().dt.total_seconds().max()),X_min_mV=float(g.X_mV.min()),quality_counts=d.quality.value_counts().to_dict(),current_logged=int(d.current_rms_a.notna().sum()),settings=metadata[run].get('lockin_settings'),termination_error=metadata[run].get('error'),figures=figures)
for phase,f in g.groupby('phase'):
 summary[phase]={'rows':len(f),'X_median_mV':float(f.X_mV.median()),'first_5min_median_mV':float(f[f.h<=f.h.min()+5/60].X_mV.median()),'last_5min_median_mV':float(f[f.h>=f.h.max()-5/60].X_mV.median())}
(DATA/'summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!='figures'},indent=2))
