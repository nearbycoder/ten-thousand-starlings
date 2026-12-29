"""The players: every instrument of the score, computed. Sustained instruments are a source (string, lips, reed, glottis) through a body;
struck and plucked ones are sums of decaying partials. The loops are in score_kernel.c."""
import os, ctypes, subprocess, functools, hashlib
import numpy as np
from scipy import signal, fft as sfft
from synth import SR, hz, m, rng, smooth, db, eq, lp, hp, bump, noise, lufs, tpeak
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'out'); os.makedirs(OUT,exist_ok=True)
HOP=64; CR=SR/HOP; TN=2048
def _lib():
    src=os.path.join(HERE,'score_kernel.c'); h=hashlib.md5(open(src,'rb').read()).hexdigest()[:8]; so=os.path.join(OUT,f'kernel_{h}.so')
    if not os.path.exists(so):
        tmp=so+f'.{os.getpid()}'; subprocess.check_call([os.environ.get('CC','cc'),'-O3','-ffast-math','-shared','-fPIC','-o',tmp,src,'-lm']); os.replace(tmp,so)
    return ctypes.CDLL(so)
K=_lib(); F=ctypes.c_float; D=ctypes.c_double; I=ctypes.c_int
def P(a): return a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
def f32(a): return np.ascontiguousarray(a,dtype=np.float32)
def modes(n,f,al,ar,ph,dec):
    f,al,ar,ph,dec=[f32(np.broadcast_to(v,np.shape(f))) for v in (f,al,ar,ph,dec)]; ok=f<SR*.45; o=np.argsort(-dec[ok]); f,al,ar,ph,dec=[f32(v[ok][o]) for v in (f,al,ar,ph,dec)]
    out=np.zeros((2,n),np.float32); L=np.zeros(n,np.float32); R=np.zeros(n,np.float32); K.modes(P(L),P(R),I(n),I(len(f)),P(f),P(al),P(ar),P(ph),P(dec),F(SR)); out[0]=L; out[1]=R; return out
def slew(x,ku,kd,s0=0.):
    x,ku,kd=f32(x),f32(ku),f32(kd); y=np.zeros(len(x),np.float32); K.slew(P(y),P(x),P(ku),P(kd),I(len(x)),F(s0)); return y
def pole(tau): return 1-np.exp(-1/(np.maximum(tau,1e-4)*CR))

# ---------------------------------------------------------------- bodies: minimum phase answers with many small resonances
def minphase(curve,n=8192):
    f=np.maximum(np.arange(n//2+1)*SR/n,1.); g=np.log(np.maximum(curve(f),1e-5)); c=np.fft.irfft(g,n); w=np.zeros(n); w[0]=1; w[1:n//2]=2; w[n//2]=1
    h=np.fft.irfft(np.exp(np.fft.rfft(c*w)),n); ref=(f>150)&(f<2500); G=np.abs(np.fft.rfft(h)); h/=np.sqrt((G[ref]**2/f[ref]).sum()/(1/f[ref]).sum()); h[-n//4:]*=np.linspace(1,0,n//4); return h.astype(np.float32)
def shape(pts,rip=0.,key=0,lo=180,hi=6500,cnt=46):
    x=np.log([p[0] for p in pts]); y=[p[1] for p in pts]; R=rng('body',key); fc=np.exp(np.linspace(np.log(lo),np.log(hi),cnt)+R.normal(0,.05,cnt)); g=R.uniform(-1,1.15,cnt)*rip; q=R.uniform(9,24,cnt)
    def c(f):
        d=np.interp(np.log(f),x,y)
        for a,b,z in zip(fc,g,q): d=d+b/(1+(z*(f/a-a/f))**2)
        return 10**(d/20)
    return c
def formants(fs,floor=.02,tilt=9000):
    def c(f):
        s=0j
        for fc,bw,g in fs: s=s+g*db(0)*(1j*f*bw)/(fc*fc-f*f+1j*f*bw)
        return (np.abs(s)+floor)*lp(f,tilt,1)*hp(f,70,1)
    return c
BODY={
 'violin':lambda k:shape([(60,-30),(150,-14),(230,-3),(290,3),(480,3),(800,0),(1200,-1),(2000,-1),(2800,0),(3800,-4),(6000,-14),(10000,-28),(18000,-50)],6.5,('vn',k)),
 'sord':  lambda k:shape([(60,-30),(150,-14),(230,-2),(290,3),(480,3),(800,0),(1200,-4),(2000,-9),(2800,-12),(4500,-19),(8000,-32),(18000,-55)],5.5,('sd',k)),
 'viola': lambda k:shape([(50,-26),(110,-9),(180,0),(240,4),(400,3),(650,0),(950,1),(1300,-1),(2000,-4),(3000,-7),(5000,-17),(9000,-32),(18000,-52)],6.,('va',k),130,5000),
 'cello': lambda k:shape([(35,-18),(60,-7),(98,1),(180,3),(300,1),(500,0),(800,-3),(1300,-4),(2000,-7),(3000,-12),(5000,-22),(10000,-40),(18000,-60)],5.5,('vc',k),80,3500),
 'bass':  lambda k:shape([(25,-14),(42,-3),(65,1),(110,3),(200,1),(400,-3),(800,-8),(1500,-15),(3000,-26),(8000,-46),(18000,-66)],4.5,('cb',k),50,2000,30),
 'horn':  lambda k:shape([(40,-10),(120,-1),(250,2),(420,3),(700,0),(1000,-4),(1600,-9),(2600,-17),(5000,-32),(18000,-60)],1.5,('hn',k),100,3000,20),
 'cornet':lambda k:shape([(60,-12),(200,-2),(400,0),(800,2),(1300,3),(2000,0),(3000,-6),(5000,-15),(9000,-30),(18000,-55)],1.5,('ct',k),200,5000,20),
 'tuba':  lambda k:shape([(30,-6),(70,1),(150,3),(300,2),(500,-1),(900,-7),(1500,-15),(3000,-30),(18000,-66)],1.5,('tb',k),60,1500,18),
 'harmon':lambda k:shape([(60,-26),(250,-9),(450,-5),(700,-5),(1100,-1),(1700,6),(2300,4),(3000,-1),(4000,1),(5500,-7),(9000,-20),(18000,-45)],2.5,('hm',k),300,6000,24),
 'reed':  lambda k:shape([(40,-12),(100,-2),(220,2),(400,1),(700,2),(1100,0),(1800,-4),(3000,-8),(5000,-15),(9000,-30),(18000,-52)],3.,('rd',k),120,5000,30),
 'clar':  lambda k:shape([(60,-12),(150,0),(400,1),(900,0),(1500,0),(2500,-6),(4000,-13),(8000,-28),(18000,-52)],1.5,('cl',k),200,4000,20),
 'flute': lambda k:shape([(100,-14),(250,0),(700,1),(1500,0),(3000,-4),(6000,-12),(12000,-26),(18000,-40)],1.,('fl',k),300,5000,20),
 'guitar':lambda k:shape([(40,-20),(80,-4),(105,5),(150,0),(205,5),(300,0),(420,2),(700,0),(1500,-3),(3000,-7),(6000,-16),(18000,-44)],4.,('gt',k),110,3500,34),
 'wood':  lambda k:shape([(30,-10),(80,0),(200,1),(600,0),(2000,0),(5000,-2),(18000,-10)],2.5,('wd',k),70,3000,40),
 'S_oo':lambda k:formants(((360,95,1.),(830,110,.32),(2750,190,.05),(3700,260,.03)),.012,5000),'S_ah':lambda k:formants(((790,130,1.),(1220,150,.62),(2850,210,.20),(3850,280,.14),(4950,350,.05)),.012,9000),
 'A_oo':lambda k:formants(((340,85,1.),(740,100,.32),(2600,190,.05),(3400,260,.03)),.012,5000),'A_ah':lambda k:formants(((720,120,1.),(1150,140,.6),(2750,210,.18),(3500,280,.12)),.012,8000),
 'T_oo':lambda k:formants(((330,75,1.),(720,90,.30),(2500,180,.06),(3000,220,.04)),.012,5000),'T_ah':lambda k:formants(((650,100,1.),(1080,120,.55),(2600,180,.2),(3000,220,.16)),.012,8000),
 'B_oo':lambda k:formants(((310,70,1.),(640,85,.30),(2350,170,.05),(2750,200,.03)),.012,4500),'B_ah':lambda k:formants(((590,95,1.),(1010,110,.5),(2400,170,.18),(2750,200,.12)),.012,7000),
 'mm':  lambda k:formants(((250,80,1.),(1000,200,.07),(2200,300,.02)),.012,2500)}
@functools.lru_cache(64)
def body(name,k=0): return minphase(BODY[name](k))
def conv(x,h): return signal.oaconvolve(x,np.atleast_2d(h),axes=1)[:,:x.shape[1]].astype(np.float32)

# ---------------------------------------------------------------- sources: how the harmonics grow with loudness (b 0..1)
def bow(k,f,b): return k**-1.02*(.55+.45*np.abs(np.sin(np.pi*k*.13)))*np.exp(-f/(950*(10.5**b)))
def lips(lo,hi,sh=1.15):
    def s(k,f,b): fc=lo*(hi/lo)**b; return (.5+.5*np.minimum(1,f/320))*np.exp(-(f/fc)**sh)*k**-.12
    return s
def reed(k,f,b): return k**-(1.35-.4*b)*np.where(k%2==0,.75,1)*np.exp(-f/(2600+4200*b))
def single(k,f,b): return k**-(1.0-.15*b)*np.where(k%2==0,.10+.5*np.clip((f-900)/2600,0,1),1)*np.exp(-f/(700*(4.2**b)))
def glot(k,f,b): return k**-(1.75-.65*b)*np.exp(-f/(3500+6000*b))
def pipe(k,f,b): return np.where(k==1,1,np.where(k==2,.10+.36*b,np.where(k==3,.04+.18*b,.10*b*k**-1.4)))
FB=36.708; SP=3.; NS=19; NB=6
@functools.lru_cache(32)
def tabs(src):
    fn=SRC[src]; T=np.zeros((NS,NB,TN+1),np.float32); ph=rng('phase',src).uniform(-.35,.35,1025)
    for s in range(NS):
        f0=FB*2**(s/SP); Kn=int(np.clip(16500/(f0*2**(1/SP)),2,240)); k=np.arange(1,Kn+1.); sp=np.zeros(TN//2+1,complex)
        for b in range(NB):
            a=fn(k,k*f0,b/(NB-1)); sp[1:Kn+1]=-1j*a*np.exp(1j*ph[1:Kn+1]); w=np.fft.irfft(sp,TN); w/=np.sqrt((w**2).mean()); T[s,b,:TN]=w; T[s,b,TN]=w[0]
    return np.ascontiguousarray(T)
SRC=dict(bow=bow,horn=lips(330,2300),cornet=lips(520,4300),tuba=lips(210,1100),reed=reed,single=single,glot=glot,pipe=pipe)
# attack, release, vibrato cents/rate/delay, noise level/centre/q/pulse, jitter, brightness floor and range, detune and time scatter of a section, slide
INS={
 'violin':dict(src='bow',body='violin',a=.10,r=.16,vib=17,vr=5.6,vd=.16,nz=.095,nf=2900,nq=.6,np=.55,jit=.0035,sh=.05,b0=.12,b1=.75,sl=.020),
 'sord':  dict(src='bow',body='sord',a=.16,r=.22,vib=12,vr=5.3,vd=.22,nz=.085,nf=2100,nq=.6,np=.5,jit=.003,sh=.05,b0=.05,b1=.6,sl=.022),
 'viola': dict(src='bow',body='viola',a=.11,r=.18,vib=16,vr=5.2,vd=.20,nz=.10,nf=2100,nq=.6,np=.55,jit=.004,sh=.06,b0=.12,b1=.75,sl=.024),
 'cello': dict(src='bow',body='cello',a=.11,r=.20,vib=15,vr=5.1,vd=.20,nz=.095,nf=1500,nq=.6,np=.6,jit=.004,sh=.06,b0=.12,b1=.8,sl=.026),
 'bass':  dict(src='bow',body='bass',a=.15,r=.26,vib=7,vr=4.7,vd=.3,nz=.09,nf=900,nq=.6,np=.6,jit=.004,sh=.05,b0=.1,b1=.75,sl=.03),
 'horn':  dict(src='horn',body='horn',a=.075,r=.13,vib=2.5,vr=4.6,vd=.5,nz=.028,nf=900,nq=.7,np=.2,jit=.0025,sh=.03,b0=.0,b1=1.,sl=.016,blip=.35),
 'cornet':dict(src='cornet',body='cornet',a=.050,r=.10,vib=11,vr=5.3,vd=.28,nz=.03,nf=1900,nq=.7,np=.2,jit=.0025,sh=.03,b0=.0,b1=.9,sl=.012,blip=.25),
 'harmon':dict(src='cornet',body='harmon',a=.045,r=.10,vib=12,vr=5.1,vd=.30,nz=.05,nf=2300,nq=.8,np=.2,jit=.003,sh=.04,b0=.15,b1=.8,sl=.014,blip=.3),
 'tuba':  dict(src='tuba',body='tuba',a=.075,r=.14,vib=2,vr=4.8,vd=.5,nz=.02,nf=500,nq=.7,np=.2,jit=.002,sh=.03,b0=.0,b1=1.,sl=.018,blip=.2),
 'reed':  dict(src='reed',body='reed',a=.09,r=.12,vib=0,vr=5,vd=.5,nz=.022,nf=1500,nq=.5,np=.1,jit=.0012,sh=.015,b0=.05,b1=.7,sl=.002,blip=.05),
 'clar':  dict(src='single',body='clar',a=.055,r=.11,vib=2.5,vr=4.9,vd=.4,nz=.035,nf=1800,nq=.5,np=.2,jit=.0018,sh=.025,b0=.0,b1=.9,sl=.010),
 'flute': dict(src='pipe',body='flute',a=.065,r=.13,vib=11,vr=5.0,vd=.25,nz=.22,nf=-1.0,nq=2.2,np=.1,jit=.002,sh=.03,b0=.05,b1=.9,sl=.010,blip=.2),
 'voice': dict(src='glot',body='S_oo',a=.17,r=.24,vib=20,vr=5.3,vd=.25,nz=.10,nf=2200,nq=.4,np=.45,jit=.006,sh=.07,b0=.12,b1=.7,sl=.032,blip=.45)}

def perform(notes,ins,nc,R,sect,hair=None,trem=0.,vibx=1.,atk=1.,swl=.22,porta=1.):
    """notes [(t,d,midi,vel,flag)] of one monophonic line -> control curves of one player."""
    p=INS[ins]; tp=np.full(nc,float(notes[0][2])); kp=np.full(nc,pole(p['sl'])); ta=np.zeros(nc); ku=np.full(nc,pole(p['a']*.4)); kd=np.full(nc,pole(p['r']*.42)); vb=np.zeros(nc); nb=np.zeros(nc); bl=np.zeros(nc); tt=np.arange(nc)/CR
    pe=-9; pn=None; late=R.normal(0,.012) if sect else 0
    for t,d,n,v,fl in notes:
        t=max(0,t+(late+R.normal(0,.013) if sect else 0)); d=d+(R.normal(0,.02) if sect else 0); i0=int(t*CR); i1=min(nc,int((t+d)*CR)+1)
        if i0>=nc or i1<=i0+1: continue
        leg=pn is not None and t-pe<.07 and 'b' not in fl; x=(tt[i0:i1]-t)/d; u=tt[i0:i1]-t
        sh=1+swl*min(1,d/1.6)*(np.sin(np.pi*np.clip(x,0,1)**.8)-.62)
        if 'c' in fl: sh=sh*(.55+.6*x)      # grows
        if 'd' in fl: sh=sh*(1.08-.55*x)    # fades
        if leg: sh=sh*(1-(.34 if n!=pn else .5)*np.exp(-(u/.045)**2)); ta[max(0,i0-int(.02*CR)):i0]*=.8
        ta[i0:i1]=v*sh; tp[i0:]=n; a=p['a']*atk*(1.3-.6*v)*(.75 if leg else 1); ku[i0:i1]=pole(a*.4)
        if leg: kp[i0:min(nc,i0+int(.35*CR))]=pole(p['sl']*porta*(1+.05*abs(n-pn))*(1.0 if 'g' not in fl else 3.2))
        else: kp[i0]=1.; nb[i0:i1]+=np.exp(-u/.05)*1.3; bl[i0:i1]-=p.get('blip',.12)*np.exp(-u/.03)*R.uniform(.5,1.4)
        vb[i0:i1]=smooth((u-p['vd'])/.55)*np.clip((d-.25)/.7,0,1)*(.75+.5*v)*(1+.35*x*(d>1.4)); pe=t+d; pn=n
    if hair is not None: ta=ta*hair(tt)
    A=slew(ta,ku,kd); M=slew(tp,kp,kp,tp[0]); vb=slew(vb,np.full(nc,pole(.05)),np.full(nc,pole(.05)))
    def wander(rate): k=int(nc/CR*rate)+4; q=R.normal(0,1,k); z=np.linspace(0,k-1.001,nc); i=z.astype(int); fr=smooth(z-i); return q[i]*(1-fr)+q[np.minimum(i+1,k-1)]*fr
    vr=p['vr']*R.uniform(.93,1.07); ph=2*np.pi*np.cumsum(vr*(1+.07*wander(1.2)))/CR+R.uniform(0,6); vs=np.sin(ph); dep=p['vib']*vibx*R.uniform(.8,1.2)
    cents=dep*vb*vs*(1+.2*wander(1.))+3.*wander(1.5)*(1 if p['vib']>0 else .3)+(R.normal(0,5.) if sect else 0)
    fr=hz(M+bl+cents/100.); A=A*(1+.05*wander(2.5)+.035*vb*np.sin(ph+.8)*(p['vib']>0))
    if trem: tr=2*np.pi*np.cumsum(R.uniform(10.5,13.)*(1+.12*wander(3)))/CR+R.uniform(0,6); A=A*(1-trem*(.5+.5*np.sin(tr))**1.5)
    A=np.maximum(A,0); amp=A**1.35; amp[A<2e-3]=0; br=np.clip(p['b0']+p['b1']*A,0,1); nz=amp*p['nz']*3.*(1+nb)*(1.35-.7*A)
    return fr,amp,br,nz
def voice(n,ins,cur,ph,seed,src=None):
    p=INS[ins]; fr,am,br,nz=[f32(np.append(c,[c[-1]]*4)) for c in cur]; out=np.zeros(n,np.float32); t=tabs(src or p['src'])
    K.wt(P(out),I(n),I(HOP),P(fr),P(am),P(br),P(nz),P(t),I(NS),I(NB),F(FB),F(SP),F(SR),D(ph),F(p['jit']),F(p['sh']),F(p['nf']),F(p['nq']),F(p['np']),ctypes.c_uint32(seed)); return out

# ---------------------------------------------------------------- struck and plucked, stereo, about rms .1 at the start for vel 1
def fin(x,L,dur,rel):
    n=x.shape[1]; t=np.arange(n)/SR; return (x*(np.where(t<dur,1,np.exp(-(t-dur)*rel))*smooth((L-t)/.12))).astype(np.float32)
@functools.lru_cache(4096)
def piano(n,v,dur,felt=1.):
    f0=hz(n); L=min(dur+.8,9. if n<55 else 6.5); N=int(L*SR); R=rng('pn',n); K_=int(np.clip(8500/f0,4,38)); k=np.arange(1,K_+1.); B=2.2e-4*2**((n-60)/8.5) if n>44 else 1.1e-4
    fk=f0*k*np.sqrt(1+B*k*k); reg=(f0/261.6)**.42; fc=(430+2700*v**1.6)*reg/felt**.7
    a=(.12+np.abs(np.sin(np.pi*k/8.3)))*k**-.72*np.exp(-(fk/fc)**.9)*10**(R.uniform(-1.6,1.6,K_)/20); a/=np.sqrt((a**2).sum()); d0=.30*2**((n-60)/15.)
    f=[];al=[];ar=[];ph=[];de=[]; pp=np.clip((n-62)/40,-.55,.55)*.7
    # una corda: the hammer meets two of the three strings, the third wakes up late and sings on
    for s,(c,g,dm,q) in enumerate(((-.45,.62,2.6,-.22),(.38,.50,1.9,.22),(.05,.30,.62,-.08),(.05+.35,-.14,3.4,.05)) if n>43 else ((-.25,.8,2.0,-.15),(.22,.45,.75,.15))):
        det=2**(c*R.uniform(.7,1.3,K_)/1200); f.append(fk*det); q=np.clip(pp+q+R.uniform(-.25,.25,K_),-1,1); al.append(a*g*np.sqrt((1-q)/2)); ar.append(a*g*np.sqrt((1+q)/2)); ph.append(R.uniform(-.25,.25,K_)); de.append(d0*dm*(.75+.25*k**1.15)*R.uniform(.85,1.15,K_))
    x=modes(N,*[np.concatenate(z) for z in (f,al,ar,ph,de)])*.33; t=np.arange(N)/SR; at=(.0035+.0085*(1-v))*(60/ max(n,30))**.5; x*=smooth(t/at)
    # the wood under the key, the felt, the breath of the action
    j=26; kn=modes(int(.35*SR),R.uniform(62,420,j)*(1+.004*(n-60)),R.normal(0,1,j),R.normal(0,1,j),R.uniform(0,6,j),R.uniform(16,46,j))*.011*(.45+.75*v); nn=int(.09*SR); tn=np.arange(nn)/SR
    fz=noise(nn,('felt',n%7),lambda q:bump(q,1150,.7,1.)*hp(q,250,1)*lp(q,4200,1),2)*np.exp(-tn*55)*smooth(tn/.0025)*.020*(.3+v)
    x[:,:kn.shape[1]]+=kn[:,:N]; x[:,:nn]+=fz[:,:N]; return fin(x,L,dur,7. if n>50 else 4.5)*v**1.25
@functools.lru_cache(4096)
def pluck(n,v,dur,kind='harp'):
    pos,sl,br,dm,L,kn=dict(harp=(.42,1.15,1900,.62,5.,.004),guitar=(.21,1.0,2300,1.05,4.,.010),pizz=(.27,.95,1100,3.4,1.9,.016),bpizz=(.24,.9,700,1.9,2.6,.016))[kind]
    f0=hz(n); L=min(dur+.6,L); N=int(L*SR); R=rng('pl',n,kind); K_=int(np.clip(9000/f0,4,34)); k=np.arange(1,K_+1.); fk=f0*k*np.sqrt(1+9e-5*k*k); a=(.05+np.abs(np.sin(np.pi*k*pos)))*k**-sl*np.exp(-fk/(br*(.45+1.1*v)*(f0/200)**.3)); a/=np.sqrt((a**2).sum()); d0=dm*2**((n-60)/14.)
    f=np.concatenate((fk,fk*2**(.9/1200))); g=np.concatenate((a*.8,a*.4)); q=R.uniform(-.2,.2,2*K_); x=modes(N,f,g*np.sqrt((1-q)/2),g*np.sqrt((1+q)/2),R.uniform(-.3,.3,2*K_),np.concatenate((d0*2.*(.6+.4*k),d0*.7*(.6+.4*k))))*.33
    t=np.arange(N)/SR; x*=smooth(t/.0022); nn=int(.06*SR); tn=np.arange(nn)/SR; x[:,:nn]+=noise(nn,('nail',n%5,kind),lambda q:bump(q,1400 if kind!='bpizz' else 600,.7,1),2)*np.exp(-tn*85)*smooth(tn/.001)*kn*6*v; return fin(x,L,dur,6.)*v**1.2
BAR={'marimba':((1,3.95,9.6,14.),(1,.20,.05,.02),(2.6,8,20,30)),'vibe':((1,3.99,10.2),(1,.13,.035),(.62,1.9,6)),'celesta':((1,2.01,4.08,6.3),(1,.20,.13,.04),(1.5,2.8,5,8)),'glass':((1,2.02,3.03,4.6,6.9),(1,.16,.07,.05,.02),(.8,1.2,2.0,3.4,6)),
     'glock':((1,2.75,5.4,8.9),(1,.35,.14,.05),(.9,2.2,4.5,8)),'kalimba':((1,2.02,5.9),(1,.12,.06),(2.2,5,16))}
@functools.lru_cache(4096)
def bar(n,v,dur,kind='vibe'):
    fr,am,de=map(np.array,BAR[kind]); f0=hz(n); L=min(dur+.5,{'marimba':1.7,'vibe':5.,'celesta':3.,'glass':5.,'glock':4.,'kalimba':2.2}[kind]); N=int(L*SR); R=rng('br',n,kind); g=am*v**(.55*(fr>1.2)); g/=np.sqrt((g**2).sum())
    f=np.concatenate((f0*fr*2**(-.6/1200),f0*fr*2**(.7/1200))); g=np.concatenate((g,g))*.5; q=R.uniform(-.3,.3,len(f)); x=modes(N,f,g*np.sqrt((1-q)/2),g*np.sqrt((1+q)/2),R.uniform(0,.5,len(f)),np.concatenate((de,de*.9))*2**((n-72)/18.))*.36; t=np.arange(N)/SR
    if kind=='vibe': x*=1-.13*(1+np.sin(2*np.pi*3.7*t+n))
    x*=smooth(t/{'glass':.035,'marimba':.0035,'vibe':.004}.get(kind,.003)); nn=int(.05*SR); tn=np.arange(nn)/SR; x[:,:nn]+=noise(nn,('mlt',n%5,kind),lambda q:bump(q,{'marimba':420,'vibe':700,'glass':2500}.get(kind,1800),.7,1),2)*np.exp(-tn*95)*smooth(tn/.001)*(.05 if kind!='glass' else .006)*v
    return fin(x,L,dur,5.)*v**1.15
@functools.lru_cache(512)
def drum(kind,v,n=38,dur=3.):
    f0=hz(n); R=rng('dr',kind,n)
    if kind=='timp':
        N=int(3.4*SR); fr=np.array((.5,1,1.504,1.742,2.0,2.245,2.494,2.98,3.4)); am=np.array((.10,1,.55,.22,.36,.10,.18,.09,.05))*np.array([1]*2+[v**.4]*7); de=np.array((9,1.6,2.0,3.2,2.7,4,3.6,5,7)); x=modes(N,f0*fr,am*.24,am*.24*R.uniform(.7,1.2,9),R.uniform(0,.5,9),de); cut=420+900*v
    elif kind in('low','frame'):
        N=int((1.6 if kind=='low' else 1.1)*SR); fr=np.array((1,1.59,2.14,2.30,2.65,2.92,3.5)); am=np.array((1,.42,.2,.16,.12,.1,.06)); de=np.array((3.8,7,10,11,13,14,18))*(1 if kind=='low' else 1.7); x=modes(N,f0*fr,am*.3,am*.3*R.uniform(.8,1.2,7),R.uniform(0,.5,7),de); cut=300+500*v
    t=np.arange(N)/SR; x+=noise(N,('hd',kind),lambda q:lp(q,cut,2)*hp(q,45,1),2)*np.exp(-t*32)*.35*(.4+v*.6); x*=smooth(t/(.004+.008*(1-v)))*smooth((N/SR-t)/.2); return (x*v**1.2).astype(np.float32)
@functools.lru_cache(256)
def brush(kind,v,var=0):
    L={'tap':.22,'sweep':.75,'shake':.14,'train':.10}[kind]; N=int(L*SR); t=np.arange(N)/SR
    if kind=='tap': x=noise(N,('bt',var),lambda q:hp(q,900,1)*lp(q,5200,1),2)*np.exp(-t*30)*smooth(t/.004)
    elif kind=='sweep': x=noise(N,('bs',var),lambda q:bump(q,2600,.6,1)*lp(q,6500,2),2)*np.sin(np.pi*np.clip(t/L,0,1))**1.6*.7
    elif kind=='shake': x=noise(N,('bk',var),lambda q:hp(q,3200,2)*lp(q,8500,1),2)*np.exp(-((t-.045)/.024)**2)
    else: x=noise(N,('bn',var),lambda q:bump(q,1500,.8,1)*lp(q,5000,1),2)*np.exp(-t*48)*smooth(t/.003)
    return (x*.3*v**1.2*smooth((L-t)/.02)).astype(np.float32)

# ---------------------------------------------------------------- rooms
@functools.lru_cache(8)
def room(name):
    T60,pre,sz,hf,on=dict(near=(.75,.004,.35,1.,.004),chamber=(1.55,.012,.7,.9,.010),hall=(2.5,.022,1.,.85,.022),vast=(4.0,.034,1.5,.8,.045))[name]; N=int(min(4.9,T60*1.15+pre)*SR); t=np.arange(N)/SR; R=rng('room',name); out=np.zeros((2,N),np.float32); tl=np.maximum(t-pre,0)
    ed=[0,140,280,560,1100,2200,4000,7000,14000]; rt=[1.12,1.15,1.08,1.,.9,.72*hf,.52*hf,.34*hf]; lv=[.75,1.,1.,.95,.85,.70,.5,.28]
    nn=R.standard_normal((2,N)).astype(np.float32); mid=R.standard_normal(N).astype(np.float32)
    for i in range(8):
        c=(lambda f,a=ed[i],b=ed[i+1]:hp(f,a,4)*lp(f,b,4)) if i else (lambda f:hp(f,55,2)*lp(f,140,4)); w=[.75,.5,.25,0,0,0,0,0][i]; out+=eq(nn*np.sqrt(1-w*w)+mid*w,c)*(np.exp(-6.91*tl/(T60*rt[i]))*lv[i]).astype(np.float32)
    out*=(1-np.exp(-tl/on))*(t>=pre); e0=np.sqrt((out**2).sum()/2)
    # early reflections: image sources of a shoebox, heard by two ears a head apart in the near room and a metre apart in the big ones
    er=np.zeros((2,N),np.float32); W,H,Dp=11*sz,7*sz,16*sz; sx,sy,sz_=W*.42,1.4,Dp*.35; g0=None
    for x in range(-2,3):
        for y in range(-1,2):
            for z in range(-2,3):
                o=abs(x)+abs(y)+abs(z)
                if o==0 or o>3: continue
                px=x*W+(sx if x%2==0 else W-sx); py=y*H+(sy if y%2==0 else H-sy); pz=z*Dp+(sz_ if z%2==0 else Dp-sz_)
                for e,ox in enumerate((-.35,.35)):
                    d=np.sqrt((px-W*.5-ox*sz)**2+(py-1.6)**2+(pz-Dp*.75)**2); i=int((d-Dp*.4)/343*SR)
                    if 0<i<N-1: er[e,i]+=(.80**o)*4*sz/d*(1 if o%2==0 else -.9)
    er=eq(er,lambda f:lp(f,4800,1)*hp(f,120,1)); er*=e0*.55/np.sqrt((er**2).sum()/2); out+=er; out*=smooth((N/SR-t)/.35); return out/np.sqrt((out**2).sum()/2)
@functools.lru_cache(1)
def strings_open():
    """The other strings of the piano with the dampers up."""
    N=int(3.6*SR); n=np.arange(26,92); R=rng('sym'); f=np.concatenate([hz(n)*k*2**(R.normal(0,1.2,len(n))/1200) for k in (1,2,3)]); g=np.concatenate([np.full(len(n),1/k) for k in (1,2,3)])*R.uniform(.6,1.2,len(f))
    x=modes(N,f,g*R.uniform(.3,1,len(f)),g*R.uniform(.3,1,len(f)),R.uniform(0,6.28,len(f)),R.uniform(1.4,2.6,len(f))); x*=smooth(np.arange(N)/SR/.03); return (x/np.sqrt((x**2).sum()/2)).astype(np.float32)
def fconv(x,h):
    n=x.shape[1]; N=sfft.next_fast_len(n+h.shape[1],real=True); return sfft.irfft(sfft.rfft(x,N,axis=1)*sfft.rfft(h,N,axis=1),N,axis=1)[:,:n].astype(np.float32)
def tape(x,drive=1.):
    y=np.tanh(x*1.5*drive+.03)-np.tanh(.03); return eq((y/(1.5*drive)).astype(np.float32),lambda f:lp(f,14500,2)*hp(f,26,2)*(1+.10*bump(f,90,1,1)))
