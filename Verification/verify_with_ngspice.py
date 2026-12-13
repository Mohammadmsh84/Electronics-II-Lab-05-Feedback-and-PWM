from pathlib import Path
import os, sys, json, csv, shutil
import numpy as np
from spice_api import Spice
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'Verification'/'run_cache';WORK.mkdir(exist_ok=True)
RES=ROOT/'Results'; RES.mkdir(exist_ok=True)
VER=ROOT/'Verification';VER.mkdir(exist_ok=True)
s=Spice()
summary={'engine':'ngspice 44.2 shared library','temperature_C':27,'opamp_supply_V':[12,-12]}

def linear_poly_to_b(text):
    import re
    result=[]
    for line in text.splitlines():
        m=re.match(r'^([EG]\S*)\s+(\S+)\s+(\S+)\s+POLY\((\d+)\)\s+(.*)$',line,re.I)
        if not m: result.append(line);continue
        name,p,n,count,tail=m.groups();count=int(count)
        words=re.sub(r'[(),]',' ',tail).split();pairs=words[:2*count];coef=words[2*count:]
        assert len(coef)==count+1, line
        expr=coef[0]+''.join(f'+({c})*V({pairs[2*k]},{pairs[2*k+1]})' for k,c in enumerate(coef[1:]))
        result.append(f'B{name} {p} {n} '+('V' if name[0].upper()=='E' else 'I')+'='+expr)
    return '\n'.join(result)+'\n'

def load(path,extra=None):
    path=Path(path).resolve()
    txt=path.read_text()
    # LTspice .step and .meas commands are replaced by explicit, equivalent runs.
    lines=[l for l in txt.splitlines() if not l.lower().startswith(('.step','.meas','.tran','.ac','.op','.save'))]
    if extra and any(l.lower().startswith('.param rv=') for l in extra):
        lines=[l for l in lines if not l.lower().startswith('.param rv=')]
    lines=[l for l in lines if l.strip().lower()!='.end']+(extra or [])
    if not any(l.lower().startswith('.temp ') for l in lines): lines.append('.temp 27')
    lines.append('.end')
    out=WORK/'current.cir'
    for ext in ('.lib','.cir'):
        for inc in path.parent.glob('*'+ext):
            if inc.name in ('LABNPN.lib','ADTL082.cir'):
                if inc.name=='ADTL082.cir':
                    # This ngspice build lacks XSPICE poly codemodels. All POLYs
                    # here are linear; equivalent B sources preserve their equations.
                    (WORK/inc.name).write_text(linear_poly_to_b(inc.read_bytes().decode('cp1252')))
                else:shutil.copyfile(inc,WORK/inc.name)
    out.write_text('\n'.join(lines)+'\n')
    os.chdir(WORK);s.source(out)

def op(qnames,nodes):
    s.cmd('op')
    r={n:float(s.vector(n)[0]) for n in nodes}
    for q in qnames:
        r[q]={}
        for key in ('ic','ib','ie','vbe','vbc','gm','gpi','gmu','go','cpi','cmu','gx'):
            r[q][key]=float(s.vector('@'+q+'['+key+']')[0])
    return r

def cutoff(f,a,ref):
    b=np.abs(a)-ref/np.sqrt(2)
    cross=np.flatnonzero(b[:-1]*b[1:]<0)
    ans=[]
    for j in cross:
        x=np.log10(f[j])+(-b[j])/(b[j+1]-b[j])*(np.log10(f[j+1])-np.log10(f[j]))
        ans.append(float(10**x))
    return ans

def smallsignal(q,f,fb,mode='gain'):
    # Full hybrid-pi model, retaining g_mu and g_o in saturation and series Rb/Rc/Re.
    names=['vb1','vc1','ve1','vb2','out','b1i','c1i','e1i','b2i','c2i','e2i']
    ix={n:i for i,n in enumerate(names)};n=len(names)
    Y=np.zeros((n,n),complex);rhs=np.zeros(n,complex);jw=2j*np.pi*f
    def stamp(a,b,y):
        if a is not None:Y[ix[a],ix[a]]+=y
        if b is not None:Y[ix[b],ix[b]]+=y
        if a is not None and b is not None:Y[ix[a],ix[b]]-=y;Y[ix[b],ix[a]]-=y
    for a,b,r in [('vb1',None,100e3),('vc1',None,3.3e3),('ve1',None,2e3),('vb2',None,470e3),('out',None,4.7e3)]:stamp(a,b,1/r)
    stamp('vb1',None,jw*10e-6);stamp('vc1','vb2',jw*10e-6)
    if mode=='gain':rhs[ix['vb1']]+=jw*10e-6
    if mode=='zout':rhs[ix['out']]+=1
    if fb:stamp('ve1','out',1/18e3)
    for k,(b,c,e) in enumerate([('vb1','vc1','ve1'),('vb2','out',None)],1):
        p=q['q'+str(k)];bi,ci,ei=[z+str(k)+'i' for z in 'bce']
        stamp(b,bi,1/10);stamp(c,ci,1);stamp(e,ei,1/.1)
        stamp(bi,ei,p['gpi']+jw*p['cpi']);stamp(bi,ci,p['gmu']+jw*p['cmu']);stamp(ci,ei,p['go'])
        for x,y,v in [(ci,bi,p['gm']),(ci,ei,-p['gm']),(ei,bi,-p['gm']),(ei,ei,p['gm'])]:Y[ix[x],ix[y]]+=v
    v=np.linalg.solve(Y,rhs)
    return v[ix['out']],1/((1-v[ix['vb1']])*jw*10e-6) if mode=='gain' else None

plt.rcParams.update({'figure.figsize':(8.4,4.8),'font.size':10,'axes.grid':True,'grid.alpha':.2,'savefig.dpi':170})

# First circuit: nominal bias and temperature changes, same emitter resistor.
p=ROOT/'LTspice'/'01_Emitter_Feedback'/'01_bias.cir'
load(p)
summary['circuit1']={'temperatures':[]}
for t in (27,50,75):
    load(p,[f'.temp {t}']);r=op(['q1'],['vb','ve','vc','vout']);r['temp_C']=t;r['vce']=r['vc']-r['ve'];summary['circuit1']['temperatures'].append(r)
    print('C1 TEMP',t,{k:r[k] for k in ('vb','ve','vc','vce')},flush=True)
load(ROOT/'LTspice'/'01_Emitter_Feedback'/'01_transient.cir')
s.cmd('tran 1u 10m 5m 1u')
t=s.vector('time');vi=s.vector('vin');vo=s.vector('vout')
np.savetxt(RES/'01_transient.csv',np.column_stack([t,vi,vo]),delimiter=',',header='time_s,VIN_V,VOUT_V',comments='')
plt.figure();plt.plot(t*1e3,vi*1e3,label='Vin');plt.plot(t*1e3,vo*1e3,label='Vout');plt.xlabel('Time (ms)');plt.ylabel('Voltage (mV)');plt.legend();plt.tight_layout();plt.savefig(RES/'01_transient.png');plt.close()

# Third circuit: both DC solutions, AC, input and output impedance.
summary['circuit3']={}
plot=[]
for fb in (False,True):
    tag='FB_ON' if fb else 'FB_OFF'
    p=ROOT/'LTspice'/'03_TwoStage_Feedback'/('03_'+tag+'_AC.cir')
    load(p);r=op(['q1','q2'],['vb1','ve1','vc1','vb2','vout']);r['vce1']=r['vc1']-r['ve1'];r['vce2']=r['vout']
    s.cmd('ac dec 200 0.1 10G');f=s.vector('frequency').real;vo=s.vector('vout');i=s.vector('vin#branch');zin=-1/i
    j=int(np.argmin(abs(f-1e3)));cuts=cutoff(f,vo,abs(vo[j]));mid=complex(vo[j]);r.update({'gain_1k_real':mid.real,'gain_1k_imag':mid.imag,'gain_1k_abs':abs(mid),'gain_1k_dB':20*np.log10(abs(mid)),'phase_1k_deg':float(np.angle(mid,deg=True)),'fL_Hz':cuts[0],'fH_Hz':cuts[-1],'Rin_1k_ohm':float(zin[j].real),'Zin_1k_mag_ohm':float(abs(zin[j]))})
    ana=np.array([smallsignal(r,ff,fb)[0] for ff in f]);pred_zin=smallsignal(r,1e3,fb)[1];pred_zout=smallsignal(r,1e3,fb,'zout')[0]
    ana_cuts=cutoff(f,ana,abs(ana[j]));r['nodal_analysis']={'gain_1k_abs':float(abs(ana[j])),'fL_Hz':ana_cuts[0],'fH_Hz':ana_cuts[-1],'Rin_1k_ohm':float(pred_zin.real),'Rout_1k_ohm':float(pred_zout.real),'max_gain_relative_error':float(np.max(abs(ana-vo)/np.maximum(abs(vo),1e-10)))}
    np.savetxt(RES/('03_'+tag+'_AC.csv'),np.column_stack([f,vo.real,vo.imag,abs(vo),np.angle(vo,deg=True),zin.real,zin.imag]),delimiter=',',header='frequency_Hz,gain_real,gain_imag,gain_mag,phase_deg,Zin_real_ohm,Zin_imag_ohm',comments='')
    plot.append((tag,f,vo,zin))
    load(ROOT/'LTspice'/'03_TwoStage_Feedback'/('03_'+tag+'_Rout.cir'));s.cmd('ac dec 200 0.1 10G');zo=s.vector('vout');r['Rout_1k_ohm']=float(zo[j].real);r['Zout_1k_mag_ohm']=float(abs(zo[j]))
    np.savetxt(RES/('03_'+tag+'_Rout.csv'),np.column_stack([f,zo.real,zo.imag]),delimiter=',',header='frequency_Hz,Zout_real_ohm,Zout_imag_ohm',comments='')
    load(ROOT/'LTspice'/'03_TwoStage_Feedback'/('03_'+tag+'_transient.cir'));s.cmd('tran 1u 30m 20m 1u');t=s.vector('time');vout=s.vector('vout');vin=s.vector('vin')
    np.savetxt(RES/('03_'+tag+'_transient.csv'),np.column_stack([t,vin,vout]),delimiter=',',header='time_s,VIN_V,VOUT_V',comments='')
    r['transient_output_pp_V']=float(np.ptp(vout[t>.025]));r['transient_output_mean_V']=float(np.mean(vout[t>.025]))
    summary['circuit3'][tag]=r
    print('C3',tag,{k:r[k] for k in ('vce1','gain_1k_abs','fL_Hz','fH_Hz','Rin_1k_ohm','Rout_1k_ohm')},'MNA',r['nodal_analysis'],flush=True)
fig,ax=plt.subplots(2,1,sharex=True)
for tag,f,vo,zin in plot:ax[0].semilogx(f,20*np.log10(abs(vo)),label=tag);ax[1].semilogx(f,np.angle(vo,deg=True),label=tag)
ax[0].set_ylabel('Gain (dB)');ax[1].set_ylabel('Phase (deg)');ax[1].set_xlabel('Frequency (Hz)');ax[0].legend();fig.tight_layout();fig.savefig(RES/'03_AC_comparison.png');plt.close(fig)

def crossing(t,v,rising):
    idx=np.flatnonzero((v[:-1]<0)&(v[1:]>=0)) if rising else np.flatnonzero((v[:-1]>0)&(v[1:]<=0))
    return t[idx]+(t[idx+1]-t[idx])*(-v[idx])/(v[idx+1]-v[idx])

def pulses(t,vo):
    rises=crossing(t,vo,True);falls=crossing(t,vo,False);out=[]
    for a,b in zip(rises,rises[1:]):
        q=falls[(falls>a)&(falls<b)]
        if len(q)==1:out.append([float(a),float(q[0]-a),float(b-a),float((q[0]-a)/(b-a))])
    return np.array(out)

# Circuit 2. Official ADTL082 macro-model, not an ideal comparator.
summary['circuit2']={'oscillator':[]}
for rv in (0,500,1000):
    load(ROOT/'LTspice'/'02_Schmitt_PWM'/'02a_Oscillator.cir',[f'.param RV={rv}'])
    s.cmd('tran 200n 20m 15m 200n')
    try:
        t=s.vector('time');vo=s.vector('vout');vc=s.vector('vcap');vth=s.vector('vth')
    except KeyError:
        print('\n'.join(s.messages[-20:]),flush=True);raise
    z=pulses(t,vo);z=z[z[:,0]>.018]
    high=float(np.median(vo[vo>.8*np.max(vo)]));low=float(np.median(vo[vo<.8*np.min(vo)]))
    q={'RV_ohm':rv,'VOH_V':high,'VOL_V':low,'VTH_high_V':high/2,'VTH_low_V':low/2,'T_s':float(np.median(z[:,2])),'frequency_Hz':float(1/np.median(z[:,2])),'D':float(np.median(z[:,3]))}
    rtot=1e3+rv;H=high/2;L=low/2
    th=rtot*10e-9*np.log((high-L)/(high-H));tl=rtot*10e-9*np.log((H-low)/(L-low));q['T_RC_estimate_s']=float(th+tl)
    summary['circuit2']['oscillator'].append(q)
    if rv==1000:
        keep=t>t[-1]-.3e-3
        np.savetxt(RES/'02a_waveform.csv',np.column_stack([t[keep],vo[keep],vc[keep],vth[keep]]),delimiter=',',header='time_s,VOUT_V,VCAP_V,VTH_V',comments='')
        plt.figure();plt.plot(t[keep]*1e6,vo[keep],label='Vout');plt.plot(t[keep]*1e6,vc[keep],label='Vcap');plt.plot(t[keep]*1e6,vth[keep],label='Vth',alpha=.7);plt.xlabel('Time (us)');plt.ylabel('Voltage (V)');plt.legend();plt.tight_layout();plt.savefig(RES/'02a_waveform.png');plt.close()
    print('OSC',q,flush=True)

load(ROOT/'LTspice'/'02_Schmitt_PWM'/'02b_PWM.cir')
s.cmd('tran 200n 0.55 0.5 200n')
t=s.vector('time');vo=s.vector('vout');vc=s.vector('vcap');vi=s.vector('vin');z=pulses(t,vo)
np.savetxt(RES/'02b_PWM_pulses.csv',z,delimiter=',',header='pulse_rising_time_s,ton_s,period_s,duty',comments='')
sel=t>.54;step=4
np.savetxt(RES/'02b_PWM_waveform.csv',np.column_stack([t[sel][::step],vi[sel][::step],vo[sel][::step],vc[sel][::step]]),delimiter=',',header='time_s,VIN_V,VOUT_V,VCAP_V',comments='')
summary['circuit2']['pwm']=[]
for target,label in [(0.5425,'positive_peak'),(.545,'zero_crossing'),(.5475,'negative_peak')]:
    # Match the *middle* of a pulse to the requested input phase.
    row=z[np.argmin(abs(z[:,0]+z[:,2]/2-target))]
    center=row[0]+row[2]/2
    q={'phase':label,'pulse_start_s':float(row[0]),'Vin_center_V':float(5*np.sin(2*np.pi*100*center)),'ton_s':float(row[1]),'T_s':float(row[2]),'D':float(row[3])}
    summary['circuit2']['pwm'].append(q);print('PWM',q,flush=True)
fig,axs=plt.subplots(3,1,sharex=True,figsize=(9,7));mask=t>.54
axs[0].plot(t[mask][::5]*1e3,vi[mask][::5]);axs[0].set_ylabel('Vin (V)')
last=z[z[:,0]>.54];axs[1].plot(last[:,0]*1e3,last[:,3]*100);axs[1].set_ylabel('Duty (%)')
axs[2].plot(last[:,0]*1e3,last[:,2]*1e6);axs[2].set_ylabel('Period (us)');axs[2].set_xlabel('Time (ms)');fig.tight_layout();fig.savefig(RES/'02b_PWM_duty_period.png');plt.close(fig)
summary['circuit2']['pwm_ranges']={'D_min':float(np.min(last[:,3])),'D_max':float(np.max(last[:,3])),'T_min_s':float(np.min(last[:,2])),'T_max_s':float(np.max(last[:,2]))}

(RES/'simulation_summary.json').write_text(json.dumps(summary,indent=2))
(VER/'ngspice_run.log').write_text('\n'.join(s.messages))
print('All simulations complete.',flush=True)
