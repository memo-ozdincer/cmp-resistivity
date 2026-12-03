"""Build polished vector PDF and matched notebook figure cutouts.
Run after analyze.py and marker audit. Original data/figures are not overwritten.
"""
from pathlib import Path
from io import BytesIO
import csv, json, zipfile, hashlib, math
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from pypdf import PdfReader, PdfWriter, Transformation
import pandas as pd
import xml.sax.saxutils as xml
F=Path(__file__).resolve().parent; B=F.parent/'recalibrated'; root=F.parents[2]; out=root/'output/pdf';out.mkdir(parents=True,exist_ok=True)
G=F/'figures'
W,H=612,792; M=43; CW=W-2*M
ink='#183348'; teal='#18796e'; grey='#526677'; muted='#e9f0f3'; soft='#f3f7f8'; rust='#9c4933'; blue='#216a98'
font='Helvetica'; bold='Helvetica-Bold'
writer=PdfWriter(); figure_registry=[]; pages=[]; c=None; buffer=None; placements=[]; y=0; num=0; report_title='BSCCO | Four-wire transport'
def pstyle(name,size=10.3,leading=14,colour=ink,face=font):
    return ParagraphStyle(name,fontName=face,fontSize=size,leading=leading,textColor=HexColor(colour),spaceAfter=0)
BODY=pstyle('body'); SMALL=pstyle('small',8.8,11.5,grey); CAP=pstyle('cap',8.5,11,grey); LEAD=pstyle('lead',14,19,ink); TBL=pstyle('table',8.3,10.5,ink); TH=pstyle('th',8.2,10.1,'#ffffff',bold)
def color(x):return HexColor(x)
def txt(text,x,yy,size=10,col=ink,face=font):
    c.setFillColor(color(col));c.setFont(face,size);c.drawString(x,yy,text)
def para(text,size=None,style=None,gap=9,x=None,w=None):
    global y
    style=style or BODY; x=M if x is None else x;w=CW if w is None else w
    p=Paragraph(text,style);_,h=p.wrap(w,1000);p.drawOn(c,x,y-h);y-=h+gap
    if y<43: print('WARNING low content',num,y,text[:60])
def section(s):
    global y
    txt(s,M,y-11,12,teal,bold);y-=24
def table(headers,rows,widths,caption=None):
    global y
    data=[[Paragraph(xml.escape(str(v)),TH) for v in headers]]+[[Paragraph(xml.escape(str(v)),TBL) for v in r] for r in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),color(ink)),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('ROWBACKGROUNDS',(0,1),(-1,-1),[color('#f3f7f8'),white]),('LINEBELOW',(0,-1),(-1,-1),.6,color('#d7e1e6'))]))
    _,h=t.wrap(CW,1000);t.drawOn(c,M,y-h);y-=h+9
    if caption:para(caption,style=CAP,gap=10)
    if y<43:print('WARNING table low',num,y)
def callout(title,text,col=teal):
    global y
    p=Paragraph(text,BODY);_,h=p.wrap(CW-24,1000);height=h+36
    c.setFillColor(color(soft)); c.roundRect(M,y-height,CW,height,6,stroke=0,fill=1)
    c.setFillColor(color(col));c.rect(M,y-height,4,height,stroke=0,fill=1)
    txt(title,M+12,y-16,10,col,bold);p.drawOn(c,M+12,y-height+9);y-=height+12
def page(kicker,title,subtitle=None):
    global c,buffer,placements,y,num
    if c is not None:end()
    num+=1;buffer=BytesIO();c=canvas.Canvas(buffer,pagesize=(W,H));placements=[]
    c.setFillColor(color(ink));c.rect(0,H-12,W,12,stroke=0,fill=1)
    txt(report_title,M,H-35,9,grey,bold);c.setFont(font,8.5);c.setFillColor(color(grey));c.drawRightString(W-M,H-35,'27–28 NOV 2026  |  ANALYSIS')
    txt(kicker.upper(),M,H-64,9,teal,bold)
    y=H-73
    titlep=Paragraph(title,pstyle('title',26,29,ink,bold));_,h=titlep.wrap(CW,150);titlep.drawOn(c,M,y-h);y-=h+9
    if subtitle:para(subtitle,style=SMALL,gap=12)
    c.setStrokeColor(color('#d5e1e5'));c.line(M,39,W-M,39)
    txt('CMP / Advanced Undergraduate Laboratory',M,24,8,grey)
    c.setFont(font,8);c.setFillColor(color(grey));c.drawRightString(W-M,24,f'{num:02d}')
def end():
    global c
    c.showPage();c.save();buffer.seek(0);p=PdfReader(buffer).pages[0]
    for f,s,x,b in placements:
        src=PdfReader(f).pages[0];p.merge_transformed_page(src,Transformation().scale(s).translate(x,b))
    writer.add_page(p);c=None
def fig(path, title, explanation, maxh=260, maxw=CW, printit=True):
    global y
    path=Path(path);src=PdfReader(path).pages[0]
    sw,sh=float(src.mediabox.width),float(src.mediabox.height)
    if printit and not any(p==path for p,_ in figure_registry):figure_registry.append((path,title))
    s=min(maxw/sw,maxh/sh);h=sh*s
    # Thin accent and figure title
    txt(title,M,y-10,10.2,ink,bold);y-=17
    placements.append((path,s,M+(CW-sw*s)/2,y-h));y-=h+4
    para(explanation,style=CAP,gap=10)
    if y<43:print('WARNING fig low',num,y,title)
def mf(name):return G/(name+'.pdf')
def old(name):return B/(name+'.pdf')
def legacy(name):return F.parent/'legacy/figures'/(name+'.pdf')
stat=pd.read_csv(F/'step_repeatability.csv'); st=stat[stat.block_rows==4].set_index('event'); ph=pd.read_csv(F/'phase_summary.csv'); run=pd.read_csv(F/'run_summary.csv'); ref=pd.read_csv(B/'reference_statistics.csv')
marker=json.loads((F/'event_marker_audit.json').read_text()) if (F/'event_marker_audit.json').exists() else {}
markers=marker.get('marker_files',[]); checked=marker.get('real_snapshot_blobs_checked',0)
marker_text=(f'All {checked} unique real historical snapshot archives were inspected; no event-marker JSONL was found.' if checked and not markers else f'Inspected {checked} historical archives; {len(markers)} contained event-marker files. See attached audit.' if checked else 'The latest archived run has no event-marker JSONL; the historical audit is not available.')
# report page 1: strong overview, no exaggeration
page('01 / Executive summary','Electrical transport in a BSCCO sample','Post-experiment analysis | Five acquisitions, 27–28 November 2026 | Measured voltages, provisional thermometry')
para('The goal was to observe the electrical signature of the superconducting transition during a four-terminal AC transport measurement on a Bi-2223 sample cooled with liquid nitrogen and subsequently warmed.',style=LEAD,gap=14)
# key metric cards
def metrics(items):
    global y
    bw=(CW-16)/3
    for i,(val,label,qual) in enumerate(items):
        x=M+i*(bw+8);c.setFillColor(color(soft));c.roundRect(x,y-84,bw,84,6,stroke=0,fill=1)
        txt(val,x+10,y-27,20,teal,bold);p=Paragraph(label,pstyle('metric',9.1,11,ink,bold));_,hh=p.wrap(bw-20,30);p.drawOn(c,x+10,y-35-hh)
        p=Paragraph(qual,pstyle('qual',8,10,grey));_,hh=p.wrap(bw-20,30);p.drawOn(c,x+10,y-62-hh)
    y-=97
metrics([('63,671','Recorded rows','63,664 valid'),('+19.2 µV','Primary warming rise','06:20:10 EST'),('115.50 K','Provisional sample T','Not a confirmed critical T')])
section('What was established')
para('A large early cooling decrease and a smaller later warming rise were observed near similar raw sample-diode voltages (~205–209 mV), but both map near 183–185 K with the measured-anchor model. A separate, reproducible approximately 19 µV upward step during slow warming lies at 315.102 mV on channel 2, provisionally 115.50 K. A weaker feature occurs near 113 K. Both overlap the scale expected for Bi-2223 only under uncertain thermometry.')
callout('Interpretation', 'The most defensible result is a candidate change in transport near the expected temperature region, not confirmation of zero resistance. The sample diode response is anomalous, absolute current was not logged, and two anchors cannot independently determine all three calibration coefficients. A nitrogen-gas intervention recalled near the large cooling drop is a plausible alternative explanation; its timing is not verified.',rust)
section('Report roadmap')
para('02–04  Measurement model, data integrity and calibration<br/>05–08  Full session, first cooling, comparison with warming<br/>09–12  Candidate steps, uncertainty, conditional resistance and event catalogue<br/>13–17  Event catalogue, sensor/systematics checks, discussion and evidence',style=SMALL)
# p2
page('02 / Experimental method','Four-wire transport and the measured quantity','The lock-in measures voltage, not resistivity directly.')
fig(F/'four_wire_setup_diagram.pdf','Figure 1. Four-terminal measurement concept','The two outer contacts inject and collect current; the inner pair senses the drop across the BSCCO region. Terminal numbers and actual final shield configuration were not traced.',maxh=204,printit=False)
section('Measurement equations')
para('<b>Complex voltage:</b> V = X + jY; |V| = (X² + Y²)<super>1/2</super>; φ = atan2(Y, X). For current-phase alignment, <b>R = X / I<sub>rms</sub></b>. In general, R = [X cos θ + Y sin θ] / (G I<sub>rms</sub>) where θ is the actual current phase relative to the reference and G is voltage gain. |V|/I is impedance magnitude, not automatically resistance.')
para('<b>Geometry:</b> ρ = R A/L for a uniform sample, where A is cross-section and L is inner-contact separation. The original TeachSpin superconductivity manual [5] independently specifies nominal BSCCO dimensions: 2.0 mm thick, 3.0 mm wide, 20 mm overall, inner-contact spacing 9.4 mm.')
section('Instrument roles')
table(['Instrument','Recorded / observed quantity'],[['7270 lock-in','37 Hz reference; X, Y, magnitude, phase, status'],['Hartshorn drive','AC load current; CURR MON uses nominal 1 Ω sense transfer'],['SIM900 / SIM922','Raw diode voltages and nominal displayed T; sensors separately calibrated'],['Scope and computer','Reference and current-monitor waveform checks; logger saves CSV, not continuous scope current']],[147,CW-147])
para('Startup metadata in all five runs: 37 Hz, 0.800004 V oscillator, 2 mV full-scale sensitivity, 0.2 s time constant, zero reference phase; VMODE=1 (A-only). The ideal differential schematic is not verified actual final wiring. Settings were not continuously queried.',style=SMALL)
# p3
page('03 / Acquisition','Data integrity and the recorded stream','No rows added by interpolation or simulation. Local time is Toronto EST (UTC−05:00).')
table(['Start (Nov 27 EST)','Rows','Valid','Median cadence','Median read time'],[[r.start[11:19],f'{r.rows:,}',f'{r.valid:,}',f'{r.cadence_s:.3f} s' if pd.notna(r.cadence_s) else '—',f'{r.read_duration_median_s:.3f} s'] for _,r in run.iterrows()],[147,76,76,112,115])
para('The last run ends Nov 28 at 21:56:15 EST (34.872 h). Six overloads and one interrupted row are retained in the full file but omitted from valid electrical analysis. All 425 historical real snapshots were previously reconciled as exact prefixes of the five frozen acquisitions. Distinct restarts remain distinct. Timestamp fields identify rows; sensor and voltage queries are sequential.')
fig(mf('05_csv_stream'),'Figure 2. Example CSV data stream (actual readings)','Selected and renamed columns are shown at readable precision. Ch3/4 were not logged at the start. Raw acquisition files and full 55-column derived dataset are enclosed as attachments.',maxh=235)
callout('Recorded vs unknown','All 63,671 rows have null sample-current, area and spacing fields. A unity voltage-gain setting was logged, but does not independently calibrate the complete electrical chain.')
# p4
page('04 / Thermometry','Temperature calibration','Handout Eq. (4): a nonlinear diode curve constrained by two measured reference voltages.')
para('V(T) = c<sub>1</sub> − c<sub>2</sub>T − c<sub>3</sub> ln(T/1 K). With warm T<sub>w</sub> = 296.65 K and cold T<sub>c</sub> = 77 K, c<sub>2</sub> = [V<sub>c</sub> − V<sub>w</sub> − c<sub>3</sub> ln(T<sub>w</sub>/T<sub>c</sub>)]/(T<sub>w</sub> − T<sub>c</sub>), and c<sub>1</sub> = V<sub>w</sub> + c<sub>2</sub>T<sub>w</sub> + c<sub>3</sub> ln(T<sub>w</sub>/1 K). Two anchors cannot fit three parameters; fix c<sub>3</sub> = 0.405 mV from the supplied calibration code and invert numerically.')
table(['Sensor','Warm mean ± SD (mV)','Cold mean ± SD (mV)','c1 (mV)','c2 (mV/K)'],[['Ch1 base','431.539 ± 0.015','980.759 ± 0.009','1174.860','2.497943'],['Ch2 sample','28.382 ± 0.635','376.131 ± 9.035','499.605','1.580707']],[104,115,119,88,100],caption='Warm: n=338, early runs before 10:54:29 EST; cold: n=1,800, long-run hours 4–5. SD is descriptive spread, not uncertainty of an independent reference temperature.')
fig(old('02_calibration_curves'),'Figure 3. Two measured-anchor calibration curves','The sample axis differs markedly in voltage scale. The cold assignment to 77 K needs independent evidence of sample equilibrium.',maxh=205)
callout('Calibration warning','The handout expects approximately 990 mV at 77 K. Ch1 agrees reasonably with that scale; Ch2 does not. 8,388 sample rows are extrapolated outside the references (minimum indicated 52.87 K), an implausible result for this LN2 experiment. Do not interpret these as real sub-77 K measurements.',rust)
# p5
page('05 / Main data','Full session overview','All recorded valid data: cooling, hold, and natural warm-up.')
fig(mf('01_full_session'),'Figure 4. Full-session raw and calibrated time history','Separate run traces preserve acquisition restarts. The warm-up is much slower than the initial cooling; the electrical baseline decreases substantially through the cold hold and warming.',maxh=345)
table(['Phase','Valid rows','Median X (mV)','Min X (mV)','Max X (mV)'],[[r.phase,f'{r.n:,}',f'{r.X_median:.4f}',f'{r.X_min:.4f}',f'{r.X_max:.4f}'] for _,r in ph.iterrows()],[150,87,99,95,95])
para('The cold-hold X median is 0.3054 mV; the warming median is 0.1748 mV. The lowest valid X is 0.1098 mV, not a resolved zero. Ch2/4 fluctuate strongly while Ch1/3 are smoother; the diode labels are not physically verified.',style=BODY)
# p6
page('06 / Cooling','First cooldown in time','The main electrical drop at 11:16:24 EST is visible in the first-stage data.')
fig(mf('02_first_cooldown_time'),'Figure 5. Initial cooldown and time zoom','Time zero is 10:54:29 EST, the end of the warm-reference interval; no interpolation across restarts. Vertical marker indicates the large drop. X changes much faster than either temperature estimate.',maxh=335)
section('Quantification')
para('At 11:16:22, X = 1.2600 mV; at 11:16:24, X = 0.9704 mV; at 11:16:30, X = 0.8640 mV. The earlier 15-reading median comparison was 1.2606 → 0.8246 mV (−436.0 µV). A strict 30 s time-window median gives −430.1 µV, with four-reading block-resampled conditional interval [−436.0, −416.0] µV.')
callout('New observation: nitrogen admission','The operator recalls allowing nitrogen gas into the tank roughly around 11:16. Exchange gas can alter thermal coupling between the sample and cryostat and may change the measured trajectory or accompany an electrical disturbance. This is a plausible intervention near the drop, not a timestamp-confirmed trigger. '+marker_text,rust)
# p7
page('07 / Cooling','First cooldown versus temperature','A large drop is present; its indicated temperature is not the expected Bi-2223 scale.')
fig(mf('03_first_cooldown_voltage_temperature'),'Figure 6. Cooling X versus both temperature estimates','The cross marks the selected major cooling drop. Shading in the lower panels marks 100–115 K. These are chronological samples plotted without connecting nonmonotonic temperatures.',maxh=330)
para('At the drop row, Ch1 = 801.326 mV (148.73 K) and Ch2 = 205.046 mV (185.01 K). In the nominal 100–115 K sample band, the median X is 0.7286 mV. There is no isolated sharp drop there comparable with the 11:16 event. The candidate warming features are at much higher Ch2 voltages (~315–319 mV).')
para('The 10–90% electrical change crosses the thresholds during successive timestamp brackets between 11:16:22 and 11:16:30; this is a short electrical settling timescale, not a thermal transition width. Ch2 is nonmonotonic across these rows. The recalled intervention strengthens the case against treating this drop as an unambiguous Tc observation.')
# p8
page('08 / Branch comparison','Warming is the better-resolved branch','A slow temperature sweep improves opportunities for thermal equilibration, not guaranteed equality.')
fig(old('warming-primary/01_warming_primary_comparison'),'Figure 7. Cooling and warming on both thermometer axes','The branches are highly displaced in voltage. The enlarged views show structure near the literature scale but do not identify a unique critical temperature.',maxh=315)
table(['Sensor','Cooling trend (K/h)','Warming trend (K/h)','Speed ratio'],[['Base plate','−111.01','+14.57','7.62'],['Sample','−109.98','+8.75','12.57']],[130,137,137,122],caption='Least-squares trend in 100–115 K indicated range. The first-to-last spans are 8.03/61.77 min (base) and 9.17/89.74 min (sample); sample revisits the interval.')
para('Median X in the sample band is 0.7286 mV on cooling and 0.1946 mV on warming (factor 3.74). That large mismatch and the sustained cold-hold drift are not a reproducible equilibrium R(T) curve. A thermal lag, drift in current/contact conditions or an unverified sample temperature scale could contribute. The gas admission makes the two branches still less directly comparable.')
# p9
page('09 / Transition-region features','Two candidate warming events','Selected after inspecting the data. The same near-transition region, not two confirmed superconducting phases.')
fig(old('warming-primary/05_compare_near_transition_events'),'Figure 8. Native-resolution comparison of candidate rises','Left: strongest electrical step. Right: noisier secondary candidate with net local sample warming. Vertical zero marks the selected comparison row rather than necessarily the precise first change.',maxh=330)
table(['Selected time (EST)','Ch2 (mV)','Sample T (K)','Base T (K)','ΔX (µV), 30 s'],[['06:08:00','319.083','112.99','94.35','+8.1'],['06:20:10','315.102','115.50','97.52','+19.2']],[130,86,104,99,107])
para('The 06:08 selected row is ~4 s after X first reaches 0.1890 mV at 06:07:56. The corresponding sample estimate is 113.70 K then; the preceding row is 114.01 K. Fifteen-row windows give +8.4 µV; strict time windows give +8.1 µV. The net pre/post sample median rises by 2.06 K, but the immediate crossing is not strictly monotonic.')
para('The 06:20 step is resolved between adjacent rows (0.1930 → 0.2130 mV), approximately 2 s. Sample T changes 116.01 → 115.50 K at those rows, while base T rises 97.509 → 97.518 K. The 0.50 K bracket is a sampling bracket on the provisional axis, not a measured transition width.')
# p10
page('10 / Uncertainty','Electrical repeatability and sensitivity','Statistical spread and systematic uncertainty are different quantities.')
fig(mf('06_uncertainty'),'Figure 9. Local voltage repeatability and thermometer sensitivity','Left: central 95% percentile intervals from moving-block bootstrap; right: alternative cold-reference windows with each assigned 77 K. Neither quantifies the probability of superconductivity.',maxh=205)
table(['Selected event','ΔX (µV)','Pre/post SD (µV)','Block-4 95% range (µV)','Window range (µV)'],[['11:16 cooling','−430.1','0.63 / 18.90','−436.0 to −416.0','see attached CSV'],['06:08 warming','+8.1','6.72 / 1.27','+0.6 to +8.8','+4.2 to +9.2'],['06:20 warming','+19.2','0.67 / 0.60','+18.0 to +19.6','+18.1 to +19.5'],['09:58 warming','+18.4','2.00 / 0.98','+17.3 to +21.2','see attached CSV']],[112,64,95,136,119])
para('For each selected boundary, use valid rows within 30 s before and after, excluding the event row (14 each for main warming). Resample overlapping consecutive blocks independently within each window, concatenate and truncate to original n, then compute the median difference; 20,000 replicates, seed 20261202. Block lengths 1, 2, 4 and 7 test sensitivity to serial correlation. Small windows and selection after inspection limit inferential interpretation; the secondary interval can include zero at lengths 1–2.')
para('At 06:20 the block-4 bootstrap SD is 0.45 µV; magnitude increases 18.37 µV while median Y is unchanged. A local linear step model gives 18.66 µV with 0.66 µV residual SD. The 7270 published voltage gain accuracy is ±1% max [3]; if a common gain error applies to the step, its scale bound is ±0.19 µV. Separate absolute X readings carry approximately ±1.9–2.1 µV gain bounds. These are nominal specifications, not a calibration certificate.',style=SMALL)
# p11
page('11 / Thermometry uncertainty','Temperature error budget','Absolute calibration is dominated by non-equilibrium and model ambiguity.')
section('Local differential propagation')
para('Let f(T) = V. Then ∂T/∂V = −1/(c<sub>2</sub>+c<sub>3</sub>/T). Refitting anchors under finite perturbations gives the sensitivity coefficients below. Each term is shown separately; errors in warm/cold reference assignments are not measured. Input covariance and physical sensor accuracy are unknown, so summing them in quadrature would suggest unjustified precision.')
table(['At 06:20 event','Ch1 base','Ch2 sample'],[['T estimate','97.518 K','115.505 K'],['dT/dV (K/mV)','−0.3997','−0.6312'],['dT/dVwarm (K/mV)','+0.0373','+0.1107'],['dT/dVcold (K/mV)','+0.3623','+0.5206'],['dT/dTwarm (K/K)','0.0933','0.1751'],['dT/dTcold (K/K)','0.9070','0.8256'],['dT/dc3 (K/mV)','−0.0441','−0.1067'],['Warm voltage SD × sensitivity','0.00055 K','0.070 K'],['Cold 10-min block mean SD × sensitivity','0.0020 K','3.51 K'],['Cold individual SD × sensitivity','0.0034 K','4.70 K'],['Illustrative ±0.5 K room / ±1 K cold','0.047 / 0.907 K','0.088 / 0.826 K']],[250,138,138])
callout('Temperature sensitivity (not confidence limits)','The SIM922 nominal accuracy at 23 ± 1 °C is 20 µV + 0.01% of reading [4]. At the 06:20 raw Ch2 = 315.102 mV, this gives a 0.0515 mV voltage bound, corresponding to ~0.033 K if the fitted curve is right. Including warm/cold voltage bounds via absolute derivatives gives a conservative ~0.065 K voltage-readout scale (Ch1 ~0.090 K). This is far smaller than equilibrium and model uncertainty. Cold-reference windows from hours 1.5–5 give 111.02–125.31 K for the 06:20 candidate and 108.45–122.93 K for the 06:08 candidate. The 06:20 nominal estimate is 5.50 K above a 110 K literature scale. With the two anchors fixed but arbitrary monotonic curvature, the mathematically allowed sample event range is about 89.3–147.2 K; this is a model-identifiability warning, not a physical uncertainty distribution.',rust)
# p12
page('12 / Resistivity','Conditional resistance and resistivity','The reported 79.8 mA check was not continuously measured during the experiment.')
fig(mf('08_conditional_resistivity'),'Figure 10. Conditional resistivity versus temperature','Assume 79.8 mA RMS, unity gain and aligned phase. TeachSpin nominal cross-section 6.0 mm² and inner-contact spacing 9.4 mm give A/L = 6.383e-4 m [5].',maxh=180)
table(['Quantity','R (mΩ)','ρ (µΩ m)'],[['06:20 before','2.405','1.535'],['06:20 after','2.645','1.689'],['06:20 change','+0.241','+0.1536'],['Block-4 local interval for change','0.226–0.246','0.1440–0.1568'],['Lowest valid X = 0.1098 mV','1.376','0.8783']],[240,126,160])
section('Uncertainty propagation if inputs are later measured')
para('For independent errors and aligned phase, u²(R)/R² ≈ [u(X)/X]² + [u(I)/I]² + [u(G)/G]². For rectangular cross-section A = wt, u²(ρ)/ρ² ≈ u²(R)/R² + [u(w)/w]² + [u(t)/t]² + [u(L)/L]²; include covariance where appropriate. Phase uncertainty adds the term [(−X sinθ + Y cosθ)u(θ)/(G I)]² to u²(R). Near zero use absolute, not relative propagation.')
callout('Conditional numerical resistivity','The manufacturer dimensions are nominal, not specimen measurements. Current was not continuously logged; geometry tolerances, phase and current uncertainty are unknown. The block-bootstrap interval includes voltage repeatability only. These resistivity estimates are conditional, not evidence of zero resistivity.',rust)
# p13
page('13 / Diagnostics','Event catalogue and intervention evidence','Raw voltages are independent of the assumed temperature calibration; all times are EST.')
raw=pd.read_csv(B/'raw_event_account.csv'); rows=[]
for _,r in raw.iterrows():
    rows.append([r.event_EST[5:10]+' '+r.event_EST[11:19],r.event.replace('Warming reverse step near 147 K','Later warming rise').replace('Warming step near 98 K','Primary warming step'),f'{r.delta_X_mV*1000:+.1f}',f'{r.ch2_mV:.3f}',f'{r.base_plate_K:.2f}',f'{r.sample_K:.2f}'])
table(['Date/time (EST)','Observation','ΔX (µV)','Ch2 (mV)','Base K','Sample K'],rows,[109,159,68,73,57,60],caption='15-reading median-window event catalogue, not an exhaustive changepoint test. Raw row Ch2 plus recalibrated T shown; Ch1/3/4, raw X/Y, exact times and quality are in the attached full event CSV. Separately selected 06:08 candidate is discussed on p. 9.')
para('The largest early room-temperature drop precedes significant cooling; it demonstrates that a voltage step can occur without crossing a superconducting temperature. User recalls admitting nitrogen gas near 11:16; no confirmed matching event marker. The 11:18:12 Ch4 spike (629.906 mV) and 11:19:36 overload are nearby but distinct observations. Preserve all rows and avoid assigning every change to one physical transition.',style=SMALL)
# p14
page('14 / Diagnostics','Check against room-temperature behaviour','A control-like disturbance before nitrogen cooldown is a useful counterexample.')
fig(mf('04_early_event_comparison'),'Figure 11. Room-temperature drop versus cooling drop','Both abrupt electrical changes occur much faster than thermometer evolution. The first is near 296.65 K, so cannot be a low-temperature superconducting transition.',maxh=265)
fig(old('09_ch4_transient'),'Figure 12. Early Ch4 excursion and adjacent signals','The Ch4 transient follows the large cooling drop; chronology alone does not establish causation. The gas-admission recollection requires the original event-marker file or independent notes.',maxh=170)
# p15
page('15 / Sensor diagnostics','What the other channels tell us','Three physical thermodiodes are specified by the handout; four monitor outputs were acquired.')
fig(old('05_channel_identity_clues'),'Figure 13. Cross-channel relationships','Ch1 and Ch3 track each other on warm-up. Ch2 and Ch4 correlate but differ considerably in instantaneous raw voltage.',maxh=300)
table(['Channel','Evidence','Assignment'],[['1','431.539 mV warm; 980.759 cold; smooth','Reported base plate; plausible'],['2','28.382 warm; 376.131 cold; noisy/late','Reported sample; scale questionable'],['3','988.128 at run start; 990.635 cold','Likely near-LN2 reservoir; unverified'],['4','406.183 cold; tracks Ch2; transient','Unidentified; no independent warm anchor']],[60,255,211])
para('Ch3 and Ch4 were not captured at room temperature. A two-point fit for them is unsupported. The low Ch2 signal was also visible on the physical monitor, so a plotting unit error alone does not explain it. Changing c3 to force a chosen event to 110 K would be circular and, for the large cooling drop on Ch2, violates monotonicity for the measured endpoints.')
# p16
page('16 / Conclusion','Results, limitations and next steps','Report the observed transport feature with calibrated-temperature assumptions explicit.')
section('Comparison to expected behaviour')
para('The course experiment seeks a decrease of resistance on cooling toward zero and a reciprocal increase on warming, ideally resolving a finite transition slope. A published study by Liang et al. (2002) reports Bi-2223 crystal transition temperatures from 102 K as-grown to 110 K after oxygen annealing [2]. The strongest observed warming step occurs at a provisional 115.50 K, and its cold-anchor sensitivity approaches the 110 K scale; the secondary candidate is near 113 K. The composition, microstructure and true sensor temperature of this specimen are not independently measured.')
section('Why a definitive critical temperature cannot be claimed')
para('A physical resistive transition width is usually defined using the 10–90% change between a stable local normal baseline and a low-resistance baseline on a monotonic temperature sweep. Here the signal never approaches resolved zero, the branches differ considerably, and the sample thermometer moves downward locally at the clearest rise. A single adjacent-row jump is not a resolved slope. The data support a <b>candidate transition-region electrical feature</b>, but not a validated critical temperature or transition width. No independent magnetic susceptibility measurement was made.')
callout('Most defensible quantitative result','During overall warming, X increases by 19.2 µV (four-reading local bootstrap interval 18.0–19.6 µV; window sensitivity 18.1–19.5 µV) at Ch2 = 315.102 mV. The two-point model assigns 115.50 K, with alternative cold windows yielding 111.02–125.31 K. This range is not a confidence interval. If the earlier current check remains valid, the conditional resistance change is +0.241 mΩ and resistivity change +0.1536 µΩ m. The sampled temperature midpoint is 115.76 K with a 0.51 K bracket; this is not a resolved intrinsic width.')
section('Priorities for a repeat measurement')
para('Trace sample and base thermometer leads; independently verify each diode voltage at room and LN2 equilibrium; log gas admission and pressure, heater changes and reconnections; continuously log current monitor and phase; measure specimen geometry and voltage spacing; obtain slow, monotonic warming and cooling curves at matched conditions. Measure lead/offset noise in a reference resistor and repeat the transition region.')
# p17
page('17 / References and evidence','Complete data and reproducibility','The original measurements are preserved unchanged; processed files retain all quality flags.')
section('References')
para('[1] Advanced Undergraduate Laboratory, <i>CMP: Condensed Matter Physics</i>, 2023 course handout. Sec. 2, Eq. (1)–(2), Fig. 1; Sec. 4.1, Eq. (4); Sec. 5.1. Local copy: docs/handouts/cmp-lab-handout.pdf.')
para('[2] Liang, B., Lin, C. T., Shang, P., &amp; Yang, G. (2002). Single crystals of triple-layered cuprates Bi2Sr2Ca2Cu3O10+delta: growth, annealing and characterization. <i>Physica C</i>, 383(1–2), 75–88. <link href="https://research.birmingham.ac.uk/en/publications/single-crystals-of-triple-layered-cuprates-bi2sr2ca2cu3o10delta-g/" color="#216a98">University research record</link>.')
para('[3] SIGNAL RECOVERY, Model 7270 DSP Lock-in Amplifier specification sheet, voltage-input gain accuracy. <link href="https://yiqi-oss.oss-cn-hangzhou.aliyuncs.com/aliyun/900101667/goods_img/76105.pdf" color="#216a98">Manufacturer datasheet (archived copy)</link>.', style=SMALL)
para('[4] Stanford Research Systems, SIM922 Diode Temperature Monitor, operation manual, specifications p. vi. <link href="https://thinksrs.com/downloads/pdfs/manuals/SIM922m.pdf" color="#216a98">Manufacturer manual</link>.', style=SMALL)
para('[5] TeachSpin, CMP Superconductivity manual, rev. 0.9 (10/2019), p. 2-3, PDF p. 15. <link href="https://drive.google.com/file/d/1uA_uXytEExMdC5Lh8UktwG7mPQeB1Zmk/view" color="#216a98">Manual hosted by University of Minnesota</link>. Nominal BSCCO bar geometry.',style=SMALL)
section('Data package embedded in this PDF')
para('The PDF Attachments panel contains <b>bscco_complete_data.zip</b>, a complete evidence package with all five original acquisition archives, the 63,671-row recalibrated CSV (gzip), the exact reference and event tables, bootstrap and calibration-derivative tables, conditional resistance scenarios, and analysis scripts. A separate copy is delivered alongside this report. The report contains summary tables and figures rather than tens of thousands of printed rows.')
table(['File / group','Purpose'],[['raw/*.zip','Original CSV and metadata snapshots, unaltered'],['combined_recalibrated.csv.gz','All 63,671 rows, 55 columns, quality and provisional axes'],['step_repeatability.csv','Moving-block bootstrap estimates by event and block size'],['temperature_sensitivity_derivatives.csv','Finite-difference calibration sensitivity for both thermometers'],['conditional_resistance.csv.gz','Valid rows only; explicitly conditional on 79.8 mA'],['event_marker_audit.json','Historical backup search for the optional markers'],['analyze.py, build_report.py','Reproducible calculations and PDF generation']],[225,301])
para('To reproduce new calculations from the repository root: <font name="Courier" size="8">python3 results/nov27-28-analysis/formal-analysis/analyze.py</font>. Requires NumPy, pandas, SciPy and Matplotlib; report builder also uses ReportLab and pypdf. The older provisional calibration is not used for any temperature in this report.',style=SMALL)
end()
# Include other validated prior figures in the print pack, preserving setup and original data graphs.
# All figures in the report are in this registry; additional print-only plots extend the evidence.
extras=[
(old('01_reference_windows'),'Reference-window diode voltage histories'),
(legacy('02_all_four_raw_diodes'),'Raw diode voltages versus time'),
(legacy('08_xy_magnitude_phase'),'Lock-in X, Y, magnitude and phase'),
(old('03_temperature_comparison'),'Full provisional temperature histories'),
(old('04_voltage_temperature_recalibrated'),'Main voltage versus both temperature axes'),
(old('07_warming_transition_zoom'),'Zoomed-in warming voltage versus diode temperature'),
(old('warming-primary/02_candidate_native_resolution'),'Primary candidate at native temporal resolution'),
(old('warming-primary/03_candidate_raw_diodes'),'Primary candidate raw diode signals'),
(old('06_event_temperature_locations'),'Selected voltage events on temperature axes'),
(old('08_cold_reference_sensitivity'),'Cold-anchor sensitivity for all main events'),
(old('warming-primary/04_sensitivity_and_rates'),'Step-window sensitivity and cooling/warming rates'),
]
# Report diagrams included in setup PDF; include report-only data plots and extras in print pack.
priority=[(mf('05_csv_stream'),'Data collection stream | actual CSV rows'),(old('02_calibration_curves'),'Diode calibration curves'),(old('01_reference_windows'),'Reference intervals'),(mf('01_full_session'),'Full session: temperature, lock-in and raw diodes'),(mf('02_first_cooldown_time'),'First cooldown: time and enlarged drop'),(mf('03_first_cooldown_voltage_temperature'),'First cooldown: voltage vs temperature and zoom'),(mf('04_early_event_comparison'),'Early room-temperature and cooling events'),(old('warming-primary/01_warming_primary_comparison'),'Cooling versus warming'),(old('07_warming_transition_zoom'),'Warming voltage vs temperature zoom'),(old('warming-primary/05_compare_near_transition_events'),'113 and 115.5 K warming candidates'),(mf('06_uncertainty'),'Voltage repeatability and thermometer sensitivity'),(mf('07_conditional_resistance'),'Conditional resistance vs temperature and current')]
ordered=[];seen=set()
for p,t in priority+figure_registry+extras:
    if p not in seen:seen.add(p);ordered.append((p,t))
# save archive for data; no duplicate original snapshots in report pages.
zip_path=out/'bscco_complete_data.zip'
with zipfile.ZipFile(zip_path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for file in sorted((F.parent/'raw').glob('*')):z.write(file,'raw/'+file.name)
    for file in sorted(B.glob('*.csv*')):z.write(file,'recalibrated/'+file.name)
    for file in sorted((B/'warming-primary').glob('*.csv')):z.write(file,'warming-primary/'+file.name)
    for file in sorted(F.glob('*')):
        if file.is_file() and file.suffix in {'.py','.csv','.gz','.json','.md'}:z.write(file,'formal-analysis/'+file.name)
    for file in sorted(G.glob('*.pdf')):z.write(file,'formal-analysis/figures/'+file.name)
    z.write(F/'four_wire_setup_diagram.pdf','formal-analysis/four_wire_setup_diagram.pdf')
    for file,title in ordered:
        if not file.is_relative_to(G):z.write(file,'source_figures/'+str(file.relative_to(F.parent)))
    for file in [F.parent/'legacy/data/github_history_audit.json',F.parent/'legacy/data/github_snapshot_history.csv',F.parent/'legacy/data/run_inventory.csv',F.parent/'recalibrate_from_run.py',B/'warming-primary/analyze_warming.py']:
        z.write(file,'provenance/'+file.name)
    z.writestr('README.txt','Original snapshots and full recalibrated dataset; unaltered original rows. Temperature calibration is provisional. Conditional resistance is not a verified actual resistance. Use report for interpretations.\n')
writer.add_attachment(zip_path.name,zip_path.read_bytes())
writer.add_metadata({'/Title':'BSCCO | Experimental transport analysis','/Subject':'Four-wire voltage, provisional temperature calibration and uncertainty','/Author':'CMP laboratory analysis','/Keywords':'BSCCO; four wire; cooldown; warming; uncertainty'})
report=out/'bscco_formal_analysis.pdf'
with report.open('wb') as file:writer.write(file)
# printable figures (letter, 2-3 per page, each cutout ~180 mm wide)
pr=PdfWriter(); jobs=[]; top=263; page_n=0
def flush():
    global jobs,top,page_n
    if not jobs:return
    page_n+=1;b=BytesIO();cc=canvas.Canvas(b,pagesize=(W,H))
    cc.setFont(bold,11);cc.setFillColor(color(ink));cc.drawString(12*mm,H-10*mm,'BSCCO | Analysis figure cutouts')
    cc.setFont(font,8);cc.drawRightString(W-12*mm,H-10*mm,f'Sheet {page_n} | Actual size (100%)')
    cc.setFillColor(color(grey));cc.drawCentredString(W/2,8*mm,'Cut along dashed borders. Notebook: 190 x 247 mm. Temperatures are provisional.')
    for f,title,x,bottom,h,s in jobs:
        cc.setStrokeColor(color('#a6b5be'));cc.setDash(2,2);cc.rect(x*mm,bottom*mm,180*mm,h*mm);cc.setDash()
        cc.setFillColor(color(ink));cc.setFont(bold,9);cc.drawString((x+3)*mm,(bottom+h-5)*mm,title)
    cc.showPage();cc.save();b.seek(0);pp=PdfReader(b).pages[0]
    for f,title,x,bottom,h,s in jobs:
        src=PdfReader(f).pages[0];sw=float(src.mediabox.width)
        pp.merge_transformed_page(src,Transformation().scale(s).translate((x+90)*mm-sw*s/2,(bottom+2)*mm))
    pr.add_page(pp);jobs=[];top=263
for f,title in ordered:
    a=PdfReader(f).pages[0];sw,sh=float(a.mediabox.width),float(a.mediabox.height)
    s=min(174*mm/sw,105*mm/sh);h=sh*s/mm+9
    if top-h<16:flush()
    jobs.append((f,title,(W/mm-180)/2,top-h,h,s));top-=h+3
flush()
# Compact quantitative cards for the notebook: reported values, not invented final quantities.
page_n+=1;b=BytesIO();cc=canvas.Canvas(b,pagesize=(W,H))
cc.setFont(bold,11);cc.setFillColor(color(ink));cc.drawString(12*mm,H-10*mm,'BSCCO | Quantitative result cutouts')
cc.setFont(font,8);cc.drawRightString(W-12*mm,H-10*mm,f'Sheet {page_n} | Actual size (100%)')
cc.setFillColor(color(grey));cc.drawCentredString(W/2,8*mm,'Cut along dashed borders. Notebook: 190 x 247 mm. Temperatures are provisional.')
def card(y0,height,title,lines):
    x=(W/mm-180)/2
    cc.setStrokeColor(color('#a6b5be'));cc.setDash(2,2);cc.rect(x*mm,(y0-height)*mm,180*mm,height*mm);cc.setDash()
    cc.setFillColor(color(ink));cc.setFont(bold,10);cc.drawString((x+3)*mm,(y0-6)*mm,title)
    yy=(y0-11)*mm
    for line in lines:
        q=Paragraph(line,SMALL);_,hh=q.wrap(174*mm,1000);q.drawOn(cc,(x+3)*mm,yy-hh);yy-=hh+3
    if yy<(y0-height)*mm:raise ValueError('Card too short')
card(263,58,'Calibration and sensor uncertainty',[
    'V = c1 − c2 T − c3 ln(T/1 K). c3 fixed at 0.405 mV; 296.65 K and nominal 77 K anchors.',
    'Ch1: 431.539 / 980.759 mV; c1=1174.860 mV, c2=2.497943 mV/K.',
    'Ch2: 28.382 / 376.131 mV; c1=499.605 mV, c2=1.580707 mV/K.',
    'At 115.5 K, sample sensitivity to cold-window block means is 3.51 K (descriptive SD scale).',
    'Ch2 cold equilibrium is unverified; 8,388 sample rows are extrapolated. Ch3/4 are uncalibrated.'])
card(200,67,'Primary warming candidate',[
    'Nov 28, 06:20:10 EST: X = 0.1919 → 0.2111 mV (+19.2 µV); median Y unchanged.',
    'Local block-4 bootstrap interval 18.0–19.6 µV; window sensitivity 18.1–19.5 µV.',
    'Ch2 = 315.102 mV; T = 115.50 K; cold-window sensitivity 111.02–125.31 K.',
    'Secondary selected row: 06:08:00 EST, Ch2=319.083 mV, T=112.99 K; +8.1 µV in 30 s windows.',
    'At 79.8 mA (assumed) and nominal geometry (2 × 3 mm², L=9.4 mm), ΔR=+0.241 mΩ; Δρ=+0.1536 µΩ m.',
    'Apparent bracket: 115.76 K midpoint, 0.51 K span. Intrinsic width unresolved.'])
card(128,53,'First cooldown and nitrogen intervention',[
    'Nov 27 11:16:24 EST: −430.1 µV in 30 s time windows; Ch2=205.046 mV.',
    'Provisional T: 185.01 K sample, 148.73 K base; no clear cooling step near 100–115 K.',
    'Operator recalls introducing nitrogen gas around 11:16; plausible confounding intervention.',
    '425 historic real snapshots checked; no event marker files available. Timing not confirmed.',
    'Electrical changes also occur at room temperature. Preserve raw data; no confirmed Tc from this drop.'])
cc.showPage();cc.save();b.seek(0);pr.add_page(PdfReader(b).pages[0])
with (out/'analysis_print_pack.pdf').open('wb') as fp:pr.write(fp)
print('REPORT',len(writer.pages),'pages; PRINT',len(pr.pages),'pages;',len(ordered),'figure cutouts; data',zip_path.stat().st_size,'bytes')
