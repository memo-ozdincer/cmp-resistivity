"""Reproducible formal analysis. All temperatures are provisional; no current or geometry imputation."""
from pathlib import Path
import json, math
import numpy as np
import pandas as pd
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
F=Path(__file__).resolve().parent; B=F.parent/'recalibrated'; G=F/'figures'; G.mkdir(exist_ok=True)
d=pd.read_csv(B/'combined_recalibrated.csv.gz',low_memory=False)
d['t']=pd.to_datetime(d.timestamp_utc,utc=True,format='mixed')
d['min']=d.session_elapsed_s/60
valid=d[d.valid].copy()
X='X_mV'; Y='Y_mV'; S='sample_new_K'; P='base_plate_new_K'
ch1='diode_voltage_mv';ch2='diode_ch2_voltage_mv';ch3='diode_ch3_voltage_mv';ch4='diode_ch4_voltage_mv'
navy='#163650'; blue='#287baa'; orange='#bf602c'; teal='#217f74'; red='#a23b36'; grey='#637481'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,'axes.titlesize':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.22,'legend.frameon':False,'figure.dpi':130,'pdf.fonttype':42,'savefig.facecolor':'white','axes.axisbelow':True})
def save(fig,name):
    fig.savefig(G/(name+'.pdf'),bbox_inches='tight',pad_inches=.1);fig.savefig(G/(name+'.png'),dpi=180,bbox_inches='tight',pad_inches=.1);plt.close(fig)
def lines(ax,df,x,cols,labels,colors,**kw):
    for col,label,color in zip(cols,labels,colors):
        first=True
        for _,q in df.groupby('run',sort=False):
            ax.plot(q[x],q[col],label=label if first else None,color=color,lw=.9,**kw);first=False
def event_ts(s): return pd.Timestamp(s,tz='America/Toronto').tz_convert('UTC')
events=[('Major cooling drop',event_ts('2026-11-27 11:16:24')),('113 K candidate',event_ts('2026-11-28 06:08:00')),('115.5 K candidate',event_ts('2026-11-28 06:20:10')),('Later warming rise',event_ts('2026-11-28 09:58:20'))]
def nearest(ts): return d.loc[(d.t-ts).abs().idxmin()]
# phase summaries, excluding invalid electrical rows; no interpolation over restarts
p=valid.groupby('phase').agg(n=(X,'size'),X_min=(X,'min'),X_median=(X,'median'),X_max=(X,'max'),Y_median=(Y,'median'),base_min=(P,'min'),base_max=(P,'max'),sample_min=(S,'min'),sample_max=(S,'max')).reset_index()
p.to_csv(F/'phase_summary.csv',index=False)
runs=[]
for name,q in d.groupby('run',sort=False):
    delta=q.t.diff().dt.total_seconds().dropna()
    runs.append(dict(run=name,rows=len(q),valid=int(q.valid.sum()),start=q.t.min().tz_convert('America/Toronto').isoformat(),end=q.t.max().tz_convert('America/Toronto').isoformat(),cadence_s=delta.median(),read_duration_median_s=q.read_duration_s.median(),max_gap_s=delta.max()))
pd.DataFrame(runs).to_csv(F/'run_summary.csv',index=False)
# full session - three panels, source rows only.
fig,ax=plt.subplots(3,1,figsize=(10,6),sharex=True,layout='constrained')
valid['h']=valid.session_elapsed_s/3600
for a in ax:
    a.axvspan((d.loc[d.phase=='Cold hold','session_elapsed_s'].min())/3600,(d.loc[d.phase=='Cold hold','session_elapsed_s'].max())/3600,color='#d9e9e6',alpha=.6,label='Cold hold')
lines(ax[0],valid,'h',[P,S],['Base plate Ch1','Sample Ch2'],[blue,orange]); ax[0].set_ylabel('Provisional T (K)'); ax[0].legend(ncol=3,loc='upper center')
lines(ax[1],valid,'h',[X,Y],['X','Y'],[navy,teal]);ax[1].set_ylabel('Lock-in (mV)');ax[1].legend(loc='upper right')
lines(ax[2],valid,'h',[ch1,ch2,ch3,ch4],['Ch1','Ch2','Ch3','Ch4'],[blue,orange,teal,grey]);ax[2].set_ylabel('Diode voltage (mV)');ax[2].legend(ncol=4,loc='lower right');ax[2].set_xlabel('Hours from first recorded row (Nov 27 10:45:49 EST)')
fig.suptitle('Complete session | all five runs; valid electrical rows',fontweight='bold');save(fig,'01_full_session')
# cooldown incl final setup run after warm reference, preserve gap and true global minutes.
cool=valid[(valid.t>=pd.Timestamp('2026-11-27T15:54:29Z')) & valid.phase.isin(['Earlier runs','Cooling'])].copy()
cool['cool_min']=(cool.t-pd.Timestamp('2026-11-27T15:54:29Z')).dt.total_seconds()/60
e=nearest(events[0][1]); em=(e.t-pd.Timestamp('2026-11-27T15:54:29Z')).total_seconds()/60
fig,axs=plt.subplots(2,2,figsize=(10,5.8),layout='constrained',sharex='col')
for col,subset in [(0,cool),(1,cool[cool.cool_min.between(em-5,em+6)])]:
    a,b=axs[:,col]
    lines(a,subset,'cool_min',[P,S],['Base plate','Sample'],[blue,orange]);a.set_ylabel('Provisional T (K)')
    lines(b,subset,'cool_min',[X,Y],['X','Y'],[navy,teal]);b.set_ylabel('Voltage (mV)');b.set_xlabel('Minutes from 10:54:29 EST')
    for q in (a,b):q.axvline(em,c=red,ls='--',lw=1)
    a.set_title('Entire initial cooldown' if col==0 else 'Zoom: major 11:16:24 EST drop')
    a.legend(loc='upper right');b.legend(loc='upper right')
fig.suptitle('First cooldown | time-resolved electrical and thermal signals',fontweight='bold');save(fig,'02_first_cooldown_time')
# voltage vs temperature first cooldown: raw chronological scatter by phase + zoom
fig,ax=plt.subplots(2,2,figsize=(10,5.8),layout='constrained',sharey='row')
for j,(sensor,label,color) in enumerate([(P,'Base plate Ch1',blue),(S,'Sample Ch2',orange)]):
    a,b=ax[:,j];a.scatter(cool[sensor],cool[X],s=4,c=color,alpha=.55,rasterized=True)
    a.scatter(e[sensor],e[X],marker='x',s=70,c=red,label='Major drop row');a.legend(loc='best')
    a.set_title(label);a.set_xlabel('Provisional temperature (K)')
    m=cool[cool[sensor].between(95,130)]
    b.scatter(m[sensor],m[X],s=9,c=color,alpha=.65,rasterized=True);b.axvspan(100,115,color='#dde8ef',alpha=.5);b.set_xlim(95,130);b.set_xlabel('Provisional temperature (K)')
    b.set_title('Zoom: 95–130 K')
ax[0,0].set_ylabel('X (mV)');ax[1,0].set_ylabel('X (mV)');fig.suptitle('Initial cooling branch | no clean drop in the nominal transition band',fontweight='bold');save(fig,'03_first_cooldown_voltage_temperature')
# early electrical drop at room temp and cooling, using recalibrated sensors
fig,ax=plt.subplots(2,2,figsize=(10,5.4),layout='constrained',sharex='col')
for j,(label,ts) in enumerate([('Room-temperature disturbance',event_ts('2026-11-27 10:48:52')),events[0]]):
    row=nearest(ts);q=valid[(valid.t-row.t).abs().dt.total_seconds()<=60].copy();q['rel']=(q.t-row.t).dt.total_seconds()
    lines(ax[0,j],q,'rel',[X,Y],['X','Y'],[navy,teal]);lines(ax[1,j],q,'rel',[P,S],['Base plate','Sample'],[blue,orange])
    ax[0,j].set_title(label);ax[0,j].legend();ax[1,j].legend();ax[1,j].set_xlabel('Seconds from selected event')
    for a in ax[:,j]:a.axvline(0,c=red,ls='--')
ax[0,0].set_ylabel('Lock-in (mV)');ax[1,0].set_ylabel('Provisional T (K)');save(fig,'04_early_event_comparison')
# actual data stream: raw first rows from second run and long run. Actual logger fields, not synthetic.
fig,ax=plt.subplots(figsize=(10,3.4));ax.axis('off')
cols=['sample_index','elapsed_s',ch1,ch2,ch3,ch4,'lockin_x_v','lockin_y_v','quality']
for i,(label,q) in enumerate([('Run 2 | 27 Nov 10:47:53 EST | beginning of room-temperature collection',d[d.run==runs[1]['run']].head(5)),('Run 5 | 27 Nov 11:03:56 EST | four channels active',d[d.run==runs[-1]['run']].head(5))]):
    ax.text(0,.96-i*.48,label,transform=ax.transAxes,fontsize=9,weight='bold',color=navy)
    rows=['index, t_s, ch1_mV, ch2_mV, ch3_mV, ch4_mV, lockin_x_V, lockin_y_V, quality']
    for _,r in q.iterrows():
        def fmt(col,dec): return '' if pd.isna(r[col]) else f'{r[col]:.{dec}f}'
        rows.append(', '.join([str(int(r.sample_index)),fmt('elapsed_s',3),*[fmt(c,3) for c in [ch1,ch2,ch3,ch4]],fmt('lockin_x_v',7),fmt('lockin_y_v',7),r.quality]))
    ax.text(0,.87-i*.48,'\n'.join(rows),transform=ax.transAxes,fontsize=8.4,fontfamily='DejaVu Sans Mono',va='top',bbox=dict(boxstyle='round,pad=.55',facecolor='#f3f6f8',edgecolor='#d5dfe5'))
fig.text(.015,.012,'Actual acquired rows; columns selected/renamed and numbers rounded for display. Blank = not logged.',fontsize=8,color=grey)
save(fig,'05_csv_stream')
# locally conditional bootstrap of median differences, separate from selection/systematics
rng=np.random.default_rng(20261202)
def boot_med(x,nrep,k):
    x=np.asarray(x); n=len(x); starts=rng.integers(0,n-k+1,size=(nrep,math.ceil(n/k)));ids=(starts[:,:,None]+np.arange(k)).reshape(nrep,-1)[:,:n];return np.median(x[ids],axis=1)
stat=[]; windows=[]
for label,ts in events:
    row=nearest(ts); q=valid[valid.run==row.run].copy(); rel=(q.t-row.t).dt.total_seconds()
    for w in [10,20,30,60,90,120]:
        a=q[(rel<0)&(rel>=-w)]; b=q[(rel>0)&(rel<=w)]
        if min(len(a),len(b))<2:continue
        delta=(b[X].median()-a[X].median())*1000
        windows.append(dict(event=label,window_s=w,delta_uV=delta,n_pre=len(a),n_post=len(b)))
        if w!=30:continue
        for k in [1,2,4,7]:
            if min(len(a),len(b))<k:continue
            vals=(boot_med(b[X].to_numpy(),20000,k)-boot_med(a[X].to_numpy(),20000,k))*1000
            stat.append(dict(event=label,block_rows=k,n_pre=len(a),n_post=len(b),step_uV=delta,pre_uV=a[X].median()*1000,post_uV=b[X].median()*1000,pre_sd_uV=a[X].std()*1000,post_sd_uV=b[X].std()*1000,bootstrap_sd_uV=vals.std(ddof=1),p025_uV=np.percentile(vals,2.5),p975_uV=np.percentile(vals,97.5),delta_Y_uV=(b[Y].median()-a[Y].median())*1000,delta_mag_uV=(b.magnitude_from_XY_mV.median()-a.magnitude_from_XY_mV.median())*1000,pre_sample_median_K=a[S].median(),post_sample_median_K=b[S].median(),sample_K=row[S],base_K=row[P],sample_mV=row[ch2],base_mV=row[ch1],time_EST=row.t.tz_convert('America/Toronto').isoformat()))
stat=pd.DataFrame(stat);stat['nominal_7270_max_common_gain_step_bound_uV']=stat.step_uV.abs()*.01;stat.to_csv(F/'step_repeatability.csv',index=False)
windows=pd.DataFrame(windows);windows.to_csv(F/'step_window_sensitivity.csv',index=False)
# temperature model derivative & sensitivity to each anchor. Do not treat assumed temperature errors as measured.
def invert(v,vw,vc,tw=296.65,tc=77.,c3=.405):
    c2=(vc-vw-c3*np.log(tw/tc))/(tw-tc);c1=vw+c2*tw+c3*np.log(tw)
    return brentq(lambda t:c1-c2*t-c3*np.log(t)-v,1,650)
refs=pd.read_csv(B/'reference_statistics.csv'); cal=[]
for label,ts in events:
    row=nearest(ts)
    for sensor,col in [('base_plate',ch1),('sample',ch2)]:
        rw=refs[(refs.sensor==sensor)&(refs.interval=='warm')].iloc[0];rc=refs[(refs.sensor==sensor)&(refs.interval=='cold')].iloc[0]
        v=row[col]; args=[v,rw.mean_mV,rc.mean_mV,296.65,77.,.405]; t=invert(*args)
        der=[]
        for j in range(6):
            a=args.copy();b=args.copy();a[j]+=.01;b[j]-=.01;der.append((invert(*a)-invert(*b))/.02)
        # observational spread, not standard error; repeatability of 10-min cold blocks from actual reference hour
        q=valid[valid.long_run_h.between(4,5,inclusive='left')].copy(); block=q.groupby(np.floor((q.long_run_h-4)*6+1e-8))[col].mean()
        cal.append(dict(event=label,sensor=sensor,T_K=t,raw_mV=v,dT_dV_K_per_mV=der[0],dT_dVwarm_K_per_mV=der[1],dT_dVcold_K_per_mV=der[2],dT_dTwarm=der[3],dT_dTcold=der[4],dT_dc3_K_per_mV=der[5],cold_10min_block_mean_SD_mV=block.std(),cold_block_T_scale_K=abs(der[2])*block.std(),warm_reference_SD_T_scale_K=abs(der[1])*rw.SD_mV,cold_reference_SD_T_scale_K=abs(der[2])*rc.SD_mV,example_thermometer_0p5K_warm_shift_K=abs(der[3])*.5,example_cold_assignment_1K_shift_K=abs(der[4])))
cal=pd.DataFrame(cal)
# SIM922 nominal 23 +/-1 C specification, voltage bound in mV = 0.020 + 0.0001*reading.
cal['nominal_SIM922_row_voltage_bound_mV']=.020+.0001*cal.raw_mV.abs()
cal['nominal_SIM922_row_T_bound_K']=cal.nominal_SIM922_row_voltage_bound_mV*cal.dT_dV_K_per_mV.abs()
for sensor in ['base_plate','sample']:
    rw=refs[(refs.sensor==sensor)&(refs.interval=='warm')].iloc[0]
    rc=refs[(refs.sensor==sensor)&(refs.interval=='cold')].iloc[0]
    m=cal.sensor==sensor
    cal.loc[m,'nominal_SIM922_conservative_all_voltage_readout_T_bound_K']=cal.loc[m,'nominal_SIM922_row_T_bound_K']+(.020+.0001*abs(rw.mean_mV))*cal.loc[m,'dT_dVwarm_K_per_mV'].abs()+(.020+.0001*abs(rc.mean_mV))*cal.loc[m,'dT_dVcold_K_per_mV'].abs()
cal.to_csv(F/'temperature_sensitivity_derivatives.csv',index=False)
# chart for primary and secondary step precision versus block size and temperature sensitivity
cold=pd.read_csv(B/'warming-primary/candidate_cold_window_sensitivity.csv')
fig,ax=plt.subplots(1,2,figsize=(10,3.5),layout='constrained')
for label,c in [('115.5 K candidate',blue),('113 K candidate',orange)]:
    q=stat[stat.event==label];ax[0].errorbar(q.block_rows,q.step_uV,yerr=[q.step_uV-q.p025_uV,q.p975_uV-q.step_uV],fmt='o-',capsize=3,label=label,c=c)
ax[0].set_xticks([1,2,4,7]);ax[0].set_xlabel('Bootstrap block length (readings)');ax[0].set_ylabel('Median X step (µV)');ax[0].set_title('Local repeatability | conditional 95% intervals');ax[0].legend()
for rank,label,c in [(1,'115.5 K candidate',blue),(3,'113 K candidate',orange)]:
    q=cold[cold['rank']==rank];ax[1].plot(q.cold_start_h,q.T_K,'o-',ms=3,c=c,label=label)
ax[1].axhline(110,c=grey,ls='--',label='Literature scale ~110 K');ax[1].set_xlabel('Cold reference window start (h into run)');ax[1].set_ylabel('Provisional event T (K)');ax[1].set_title('Cold-reference sensitivity | not confidence intervals');ax[1].legend()
save(fig,'06_uncertainty')
# conditional R as X/I at explicit current assumptions. Avoid claim about actual resistivity or phase.
fig,ax=plt.subplots(1,2,figsize=(10,3.5),layout='constrained')
for phase,c in [('Cooling',blue),('Warming',orange)]:
    q=valid[valid.phase==phase];ax[0].scatter(q[S],q[X]/.0798,s=3,alpha=.35,label=phase,c=c,rasterized=True)
ax[0].set(xlabel='Provisional sample temperature (K)',ylabel='Conditional X/I (mΩ)',title='If I = 79.8 mA RMS and phase is aligned');ax[0].legend()
q=stat[(stat.block_rows==4)&stat.event.isin(['115.5 K candidate','113 K candidate'])]; curr=np.linspace(.06,.10,100)
for _,r in q.iterrows(): ax[1].plot(curr*1000,r.step_uV/1000/curr,label=r.event)
ax[1].axvline(79.8,c=grey,ls='--',label='Earlier check');ax[1].set(xlabel='Assumed RMS current (mA)',ylabel='Conditional step ΔR (mΩ)',title='Current uncertainty | scenarios, not measurements');ax[1].legend()
save(fig,'07_conditional_resistance')
# Manufacturer nominal BSCCO geometry: TeachSpin CMP-SC rev 0.9, p. 2-3.
w_m,t_m,L_m=3e-3,2e-3,9.4e-3
A_m2=w_m*t_m; geometry=A_m2/L_m
fig,ax=plt.subplots(1,2,figsize=(10,3.5),layout='constrained')
for phase,c in [('Cooling',blue),('Warming',orange)]:
    q=valid[valid.phase==phase]
    ax[0].scatter(q[S],q[X]*1e-3/.0798*geometry*1e5,s=3,alpha=.35,label=phase,c=c,rasterized=True)
    z=q[q[S].between(95,130)]
    ax[1].scatter(z[S],z[X]*1e-3/.0798*geometry*1e5,s=6,alpha=.55,label=phase,c=c,rasterized=True)
for a,title in zip(ax,['Full cooling and warming branches','Zoom: 95–130 K']):
    a.set(xlabel='Provisional sample temperature (K)',ylabel='Conditional resistivity (mΩ cm)',title=title)
    a.legend()
fig.suptitle('Nominal BSCCO geometry | 79.8 mA RMS assumed; phase aligned',fontweight='bold')
save(fig,'08_conditional_resistivity')
# all derived numbers, including nominal geometry; raw data unchanged.
res=valid[['timestamp_utc','run','phase',S,P,X,Y,'magnitude_from_XY_mV']].copy();res['conditional_R_mOhm_79p8mA']=res[X]/.0798;res['conditional_rho_ohm_m_nominal_geometry']=res['conditional_R_mOhm_79p8mA']*1e-3*geometry;res.to_csv(F/'conditional_resistance.csv.gz',index=False,compression='gzip')
meta={'rows':len(d),'valid':int(d.valid.sum()),'overload':int((d.quality=='lockin_overload').sum()),'interrupted':int((d.quality=='interrupted').sum()),'sample_extrapolated':int((d.sample_new_quality=='extrapolated').sum()),'base_extrapolated':int((d.base_plate_new_quality=='extrapolated').sum()),'long_run_h':float(d.long_run_h.max()),'current_values':int(d.current_rms_a.notna().sum()),'geometry_values':int(d.area_m2.notna().sum()),'current_scenario_A':.0798,'nominal_width_m':w_m,'nominal_thickness_m':t_m,'nominal_contact_spacing_m':L_m,'nominal_area_m2':A_m2,'warm_anchor_K':296.65,'cold_anchor_K':77,'c3_mV':.405,'source':str(B.relative_to(F.parent.parent.parent)/'combined_recalibrated.csv.gz') if False else '../recalibrated/combined_recalibrated.csv.gz'}
(F/'summary.json').write_text(json.dumps(meta,indent=2))
print(stat[stat.block_rows==4][['event','step_uV','p025_uV','p975_uV','pre_sd_uV','post_sd_uV','delta_Y_uV','delta_mag_uV','sample_K','base_K']].to_string(index=False))
print(cal[(cal.event=='115.5 K candidate')].to_string(index=False))
print(p.to_string(index=False))
