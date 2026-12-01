"""Calibration identifiability, alternate channel hypotheses, and event consistency.
Exploratory scenarios only; never overwrite the measured-anchor profile.
"""
from pathlib import Path
import json,math
import numpy as np
import pandas as pd
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
d=pd.read_csv(P.parent/'combined_recalibrated.csv.gz',low_memory=False)
e=pd.read_csv(P.parent/'raw_event_account.csv')
profile=json.loads((P.parents[3]/'calibrations/nov27-measured-anchors.json').read_text())
g=d[d.valid & d.long_run_h.ge(0)].copy()
TW,TC=296.65,77.;L=np.log(TW/TC);D=TW-TC
colors={'Cooling':'#0072B2','Cold hold':'#009E73','Warming':'#D55E00'}
events={'Cooling drop':'Cooling drop','Warming step near 98 K':'Early warming step','Warming reverse step near 147 K':'Matched warming step'}
q=e[e.event.isin(events)].copy()
def fit(vw,vc,k):
    c2=(vc-vw-k*L)/D
    return vw+c2*TW+k*np.log(TW),c2,k
def inverse(v,params):
    a,b,k=params
    if v> a-b*TC-k*np.log(TC) or v<a-b*TW-k*np.log(TW):return np.nan
    return brentq(lambda t:a-b*t-k*np.log(t)-v,TC,TW,xtol=1e-8)
def bounds(vw,vc):
    dv=vc-vw
    return -dv/(D/TC-L),dv/(L-D/TW),dv/L
def save(fig,name):
    for ext in ('png','pdf','svg'):fig.savefig(P/(name+'.'+ext),dpi=180,bbox_inches='tight')
    plt.close(fig)
# A two-anchor family of fits, and third-point target-fitting to quantify required curvature.
family=[];targets=[]
for sensor,col in [('base_plate','ch1_mV'),('sample','ch2_mV')]:
    sp=profile['sensors'][sensor];vw=sp['warm']['voltage_mv'];vc=sp['cold']['voltage_mv']
    lo,hi,pos=bounds(vw,vc)
    for k in np.linspace(lo+1e-5,hi-1e-5,801):
        a,b,k=fit(vw,vc,k)
        for _,r in q.iterrows():
            family.append(dict(sensor=sensor,event=r.event,c3_mV=k,c2_mV_per_K=b,T_K=inverse(r[col],(a,b,k)),positive_coefficients=(b>=0 and k>=0)))
    for _,r in q.iterrows():
        for T in [100.,110.,115.,120.]:
            a,b,k=np.linalg.solve([[1,-TW,-np.log(TW)],[1,-TC,-np.log(TC)],[1,-T,-np.log(T)]],[vw,vc,r[col]])
            targets.append(dict(sensor=sensor,event=r.event,target_K=T,c1_mV=a,c2_mV_per_K=b,c3_mV=k,
                                dVdT_77=-b-k/TC,dVdT_296=-b-k/TW,
                                monotonic_on_reference_interval=(-b-k/TC<=0 and -b-k/TW<=0),
                                positive_coefficients=(b>=0 and k>=0)))
    # Include coefficient values corresponding to explicit 990 mV alternative.
family=pd.DataFrame(family);family.to_csv(P/'c3_family.csv',index=False)
pd.DataFrame(targets).to_csv(P/'forced_target_diagnostic.csv',index=False)
ranges=family.groupby(['sensor','event']).T_K.agg(['min','max']).reset_index()
positive=family[family.positive_coefficients].groupby(['sensor','event']).T_K.agg(['min','max']).reset_index()
ranges.to_csv(P/'monotonic_event_ranges.csv',index=False);positive.to_csv(P/'positive_coefficient_event_ranges.csv',index=False)
fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained')
for a,sensor in zip(ax,['base_plate','sample']):
    f=family[family.sensor.eq(sensor)]
    for event,sub in f.groupby('event'):a.plot(sub.c3_mV,sub.T_K,label=events[event])
    sp=profile['sensors'][sensor];_,_,pos=bounds(sp['warm']['voltage_mv'],sp['cold']['voltage_mv'])
    a.axvspan(0,pos,color='#0072B2',alpha=.08,label='Both c2 and c3 nonnegative')
    a.axhspan(100,115,color='#D55E00',alpha=.12,label='Bi-2223 search region')
    a.axvline(.405,color='black',ls='--',lw=1,label='Original c3=0.405')
    a.set(title=sensor.replace('_',' ').title(),xlabel='Fixed c3 (mV)',ylabel='Inferred event T (K)');a.grid(alpha=.2);a.legend(fontsize=7)
fig.suptitle('All monotonic handout fits through the same two measured anchors')
save(fig,'01_c3_sweep')
# Cold-anchor voltage required for a chosen third point if supplied c3 is kept fixed.
anchor=[]
for sensor,col in [('base_plate','ch1_mV'),('sample','ch2_mV')]:
    sp=profile['sensors'][sensor];vw=sp['warm']['voltage_mv'];vc=sp['cold']['voltage_mv']
    for _,r in q.iterrows():
        for T in [110.,115.]:
            k=.405;b=(r[col]-vw-k*np.log(TW/T))/(TW-T)
            a=vw+b*TW+k*np.log(TW)
            cold=a-b*TC-k*np.log(TC)
            anchor.append(dict(scenario="solve_cold_anchor_for_target",sensor=sensor,event=r.event,target_K=T,cold_required_mV=cold,measured_cold_mean_mV=vc,cold_difference_mV=cold-vc))
    # hypothetical direct 990 mV cold anchor on raw channels; not supported for ch2.
    for _,r in q.iterrows():
        anchor.append(dict(scenario="assume_990mV_at_77K",sensor=sensor,event=r.event,target_K=inverse(r[col],fit(vw,990,.405)),cold_required_mV=990,measured_cold_mean_mV=vc,cold_difference_mV=990-vc))
pd.DataFrame(anchor).to_csv(P/'cold_anchor_requirements.csv',index=False)
# Raw channel relationship diagnostics, per actual regime.
cols=['diode_voltage_mv','diode_ch2_voltage_mv','diode_ch3_voltage_mv','diode_ch4_voltage_mv']
rel=[]
fig,axes=plt.subplots(2,3,figsize=(13,7),layout='constrained')
for j,phase in enumerate(colors):
    f=g[g.phase.eq(phase)]
    for i,(a,b,la,lb) in enumerate([(cols[0],cols[2],'Ch1','Ch3'),(cols[1],cols[3],'Ch2','Ch4')]):
        h=f[[a,b]].dropna();m,c=np.polyfit(h[a],h[b],1);res=h[b]-m*h[a]-c
        rel.append(dict(phase=phase,pair=la+'–'+lb,n=len(h),slope=m,intercept_mV=c,correlation=h[a].corr(h[b]),residual_sd_mV=res.std(),median_difference_mV=(h[b]-h[a]).median()))
        ax=axes[i,j];ax.scatter(h[a],h[b],s=2,alpha=.2,color=colors[phase],rasterized=True)
        xx=np.array([h[a].min(),h[a].max()]);ax.plot(xx,m*xx+c,color='black',lw=1)
        ax.set(xlabel=la+' raw mV',ylabel=lb+' raw mV',title=f'{phase}: r={h[a].corr(h[b]):.4f}');ax.grid(alpha=.2)
fig.suptitle('Measured channel relationships change between thermal regimes')
save(fig,'02_channel_relationships')
rel=pd.DataFrame(rel);rel.to_csv(P/'channel_regression.csv',index=False)
# Alternative channel hypotheses, warm anchors predicted ONLY by warming affine relationships.
# This is an explicitly hypothetical extrapolation, not another independent thermometer reference.
hyp=[]
for raw,pair,orig in [('ch3_mV','Ch1–Ch3','base_plate'),('ch4_mV','Ch2–Ch4','sample')]:
    rr=rel[(rel.phase=='Warming')&(rel.pair==pair)].iloc[0];vw_pred=rr.slope*profile['sensors'][orig]['warm']['voltage_mv']+rr.intercept_mV
    col=cols[2] if raw=='ch3_mV' else cols[3]
    vc=g[g.long_run_h.between(4,5,inclusive='left')][col].mean()
    params=fit(vw_pred,vc,.405)
    # log model extrapolation around cold anchor via wider positive monotonic bracket
    def broad(v):
        a,b,k=params
        return brentq(lambda t:a-b*t-k*np.log(t)-v,1,400)
    for _,r in q.iterrows():
        hyp.append(dict(channel=raw,event=r.event,predicted_warm_mV=vw_pred,cold_mean_mV=vc,raw_mV=r[raw],hypothetical_K=broad(r[raw])))
pd.DataFrame(hyp).to_csv(P/'alternate_channel_scenarios.csv',index=False)
# Direct comparison of voltage in expected sample-temperature range under current profile.
bins=[]
for phase in ['Cooling','Warming']:
    f=g[g.phase.eq(phase)]
    for lo in range(80,201,5):
        h=f[f.sample_new_K.between(lo,lo+5,inclusive='left')]
        if len(h):bins.append(dict(phase=phase,lo_K=lo,hi_K=lo+5,n=len(h),X_median_mV=h.X_mV.median(),p16=h.X_mV.quantile(.16),p84=h.X_mV.quantile(.84)))
b=pd.DataFrame(bins);b.to_csv(P/'sample_temperature_bins.csv',index=False)
fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained')
for a,ylim in zip(ax,[(0,1.4),(.15,.25)]):
    for phase in ['Cooling','Warming']:
        f=g[g.phase.eq(phase)]
        a.scatter(f.sample_new_K,f.X_mV,s=3,alpha=.2,color=colors[phase],label=phase,rasterized=True)
    a.axvspan(100,115,color='gray',alpha=.15);a.set(xlim=(80,200),ylim=ylim,xlabel='Recalibrated sample T (K)',ylabel='X (mV)');a.legend();a.grid(alpha=.2)
fig.suptitle('Same temperature range on cooling and warming; right panel magnifies warming')
save(fig,'03_sample_transition_comparison')
# Time-order early anomaly, all four sensors and differential offsets; use valid electrical status.
fig,ax=plt.subplots(3,1,figsize=(11,8),sharex=True,layout='constrained')
f=g[g.long_run_h<.55].copy();t=f.long_run_h*60
ax[0].plot(t,f.X_mV,lw=.7,label='X');ax[0].plot(t,f.Y_mV,lw=.7,label='Y');ax[0].set(ylim=(0,1.6),ylabel='mV');ax[0].legend()
for i,col in enumerate(cols,1):ax[1].plot(t,f[col],label=f'Ch{i}',lw=.8)
ax[1].set_ylabel('Raw diode mV');ax[1].legend(ncol=4)
ax[2].plot(t,f.diode_ch4_voltage_mv-f.diode_ch2_voltage_mv,lw=.7,label='Ch4–Ch2');ax[2].plot(t,f.diode_ch3_voltage_mv-f.diode_voltage_mv,lw=.7,label='Ch3–Ch1')
ax[2].set(xlabel='Minutes after long-run start',ylabel='Difference (mV)');ax[2].legend()
for a in ax:
    for x in [12.4667,14.2667,15.6667]:a.axvline(x,color='gray',ls='--',lw=.7)
    a.grid(alpha=.2)
fig.suptitle('Initial cooling: abrupt X drop, later ch4 spike and lock-in overload')
save(fig,'04_early_anomaly_context')
print(ranges.to_string(index=False));print(positive.to_string(index=False));print(pd.DataFrame(hyp).to_string(index=False))
# Explicit target-fit visual: illustrate what would be needed, never adopt it.
fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
T=np.linspace(77,296.65,500)
target=pd.DataFrame(targets)
for ax,sensor,col in zip(axes,['base_plate','sample'],['ch1_mV','ch2_mV']):
    sp=profile['sensors'][sensor];vw=sp['warm']['voltage_mv'];vc=sp['cold']['voltage_mv']
    for label,k,color in [('Original fixed c3=.405',.405,'#0072B2'),('Largest c3 with c2≥0',bounds(vw,vc)[2],'#009E73')]:
        a,b,k=fit(vw,vc,k);ax.plot(T,a-b*T-k*np.log(T),label=label,color=color)
    for event,color in [('Cooling drop','#D55E00'),('Warming step near 98 K','#9467bd')]:
        r=target[(target.sensor==sensor)&(target.event==event)&(target.target_K==110)].iloc[0]
        ax.plot(T,r.c1_mV-r.c2_mV_per_K*T-r.c3_mV*np.log(T),'--',color=color,label=f'Force {events[event]} to 110 K')
    ax.scatter([TW,TC],[vw,vc],color='black',zorder=5,label='Measured anchors')
    ax.set(xlabel='T (K)',ylabel='Diode voltage (mV)',title=sensor.replace('_',' ').title());ax.grid(alpha=.2);ax.legend(fontsize=8)
fig.suptitle('Hypothetical target fits: forcing the event is not an independent calibration')
save(fig,'05_target_fit_diagnostic')
# Raw sample axis: look around the actual diode voltage of the candidate first warming event.
fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
for ax,ylim in zip(axes,[(0,1.3),(.17,.225)]):
    for phase in ['Cooling','Warming']:
        f=g[g.phase.eq(phase)&g.diode_ch2_voltage_mv.between(295,340)]
        ax.scatter(f.diode_ch2_voltage_mv,f.X_mV,s=4,alpha=.28,rasterized=True,label=phase,color=colors[phase])
    ax.axvline(315.102,color='gray',ls='--',label='Observed warming step diode voltage')
    ax.set(xlabel='Ch2 measured diode voltage (mV)',ylabel='Lock-in X (mV)',ylim=ylim);ax.legend(fontsize=8);ax.grid(alpha=.2)
fig.suptitle('Calibration-independent search for a cooling counterpart to the 115.5 K warming event')
save(fig,'06_raw_voltage_counterpart')
raw_summary=[]
for event,v in [('Early warming step',315.102),('Matched cooling drop',205.046)]:
 for phase in ['Cooling','Warming']:
    f=g[g.phase.eq(phase)&g.diode_ch2_voltage_mv.between(v-5,v+5)]
    raw_summary.append(dict(event=event,ch2_center_mV=v,window_halfwidth_mV=5,phase=phase,n=len(f),X_median_mV=f.X_mV.median(),X_min_mV=f.X_mV.min(),X_max_mV=f.X_mV.max()))
pd.DataFrame(raw_summary).to_csv(P/'raw_voltage_counterpart.csv',index=False)
