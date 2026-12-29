"""Instruments, rooms and mastering for Ten Thousand Starlings. Everything is computed: no samples, no recordings."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(k,"1")
import re, zlib, functools
import numpy as np
from scipy import signal, fft as sfft
SR=44100
NOTE={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def m(n):
    if isinstance(n,(int,float)): return n
    g=re.match(r'([A-G])(#|b)?(-?\d)$',n); return NOTE[g[1]]+{'#':1,'b':-1,None:0}[g[2]]+12*(int(g[3])+1)
def hz(n): return 440.0*2**((n-69)/12)
def rng(*k): return np.random.default_rng(zlib.crc32(repr(k).encode()))
def T(n): return np.arange(n,dtype=np.float32)/SR
def smooth(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def db(x): return 10**(x/20)

# ---------------------------------------------------------------- filters (FFT, zero phase, smooth)
def eq(x,curve):
    """curve(f)->gain. x mono or (2,n). Padded so nothing wraps."""
    x=np.atleast_2d(x); n=x.shape[1]; N=sfft.next_fast_len(n+8192)
    X=sfft.rfft(x,N,axis=1); f=np.maximum(np.arange(X.shape[1])*SR/N,1.0)
    y=sfft.irfft(X*curve(f).astype(np.float32),N,axis=1)[:,:n].astype(np.float32); return y if y.shape[0]>1 else y[0]
def lp(f,fc,o=2): return 1/np.sqrt(1+(f/fc)**(2*o))
def hp(f,fc,o=2): return 1/np.sqrt(1+(fc/f)**(2*o))
def bump(f,fc,q,g): return g/np.sqrt(1+(q*(f/fc-fc/f))**2)
def shelf(f,fc,g): return (1+g*(f/fc)**2)/(1+(f/fc)**2)
def noise(n,key,curve=None,ch=1):
    r=rng('n',key,n,ch); x=r.standard_normal((ch,n)).astype(np.float32); x=x if ch>1 else x[0]
    return eq(x,curve) if curve else x
def loopnoise(n,key,curve,ch=1):
    """Noise that is perfectly periodic in n samples."""
    r=rng('ln',key,n,ch); X=np.fft.rfft(r.standard_normal((ch,n)),axis=1); f=np.maximum(np.arange(X.shape[1])*SR/n,1.0)
    y=np.fft.irfft(X*curve(f),n,axis=1).astype(np.float32); y/=np.sqrt((y**2).mean()); return y if ch>1 else y[0]
def slowrand(n,key,rate,lo=0.,hi=1.):
    """Smooth wandering between lo and hi at about `rate` moves per second."""
    k=max(4,int(n/SR*rate)+4); p=rng('s',key,n).uniform(lo,hi,k); x=np.linspace(0,k-1.001,n); i=x.astype(int); fr=smooth(x-i); i2=np.minimum(i+1,k-1); return (p[i]*(1-fr)+p[i2]*fr).astype(np.float32)

# ---------------------------------------------------------------- wavetable oscillator (band limited, source then filter)
TN=4096
@functools.lru_cache(4096)
def table(K,slope,odd=1.0,key=0):
    k=np.arange(1,K+1); a=k**(-slope)*np.where(k%2==0,odd,1.0); ph=rng('t',key).uniform(-.5,.5,K)*(k>1)
    x=np.arange(TN)/TN; w=(a[:,None]*np.sin(2*np.pi*(k[:,None]*x)+ph[:,None])).sum(0); w/=np.sqrt((w**2).mean()); return np.append(w,w[0]).astype(np.float32)
def osc(freq,tab,ph0=0.0):
    p=np.cumsum(freq,dtype=np.float64)/SR+ph0; p=(p-np.floor(p))*TN; i=p.astype(np.int32); fr=(p-i).astype(np.float32); return tab[i]*(1-fr)+tab[i+1]*fr
def pan2(x,p,out=None,at=0,g=1.0):
    """p -1..1, equal power, with a hair of time difference."""
    a=(p+1)*np.pi/4; l,r=np.cos(a)*g*1.2,np.sin(a)*g*1.2; d=int(abs(p)*14); n=len(x)
    if out is None: out=np.zeros((2,n+16),np.float32); at=0
    e=min(n,out.shape[1]-at-d)
    if e<=0: return out
    dl,dr=(d,0) if p>0 else (0,d); out[0,at+dl:at+dl+e]+=x[:e]*l; out[1,at+dr:at+dr+e]+=x[:e]*r; return out
def swell(n,a,r,dur,peak=.45,depth=.25):
    """Bow or breath envelope: a rise, a slow swell to `peak` of the note, a fall."""
    t=T(n); e=smooth(t/max(a,1e-3))*smooth((dur+r-t)/max(r,1e-3)); x=np.clip(t/max(dur,1e-3),0,1)
    return e*(1-depth+depth*np.sin(np.pi*np.clip(x**(np.log(.5)/np.log(peak)),0,1)))

# ---------------------------------------------------------------- instruments. Each returns (2,n) dry audio around rms 0.1 at vel 1
@functools.lru_cache(2048)
def piano(n,vel,dur,felt=1.0,pan=0.0):
    f0=hz(n); L=min(dur+.7,7.5 if n<60 else 5.5); N=int(L*SR); t=T(N); r=rng('p',n,round(vel,2)); K=int(np.clip(9500/f0,5,30)); k=np.arange(1,K+1)
    B=2.6e-4*2**((n-60)/9.); fk=f0*k*np.sqrt(1+B*k*k); fc=(520+2100*vel**1.4)*(1+.35*(n-60)/24)/felt**.6
    a=np.abs(np.sin(np.pi*k*.118))/k**.95*np.exp(-fk/fc)*r.uniform(.8,1.2,K); a[0]*=1.15
    rf=(.75+.42*k)*2**((n-60)/15.); out=np.zeros((2,N),np.float32)
    for s,(c,p) in enumerate(((-.55,-.25),(.5,.3),(.06,0.))):
        for i in range(K):
            f=fk[i]*2**(c*r.uniform(.6,1.4)/1200); w=np.sin(2*np.pi*np.fmod(f*t,1.0)+r.uniform(0,.6)).astype(np.float32)
            e=.72*np.exp(-t*rf[i])+.28*np.exp(-t*rf[i]*.2); q=np.clip(pan+p*.6,-1,1); x=w*e*a[i]*.33; out[0]+=x*(1-q*.5); out[1]+=x*(1+q*.5)
    at=.004+.007*(1-vel)*felt; out*=smooth(t/at)
    th=noise(N,('th',n),lambda f:lp(f,260,2)*hp(f,50,1))*np.exp(-t*34)*.55*(.35+vel); fz=noise(N,('fz',n),lambda f:bump(f,1500,1.,1))*np.exp(-t*60)*.10*vel
    out+=(th+fz)*smooth(t/.002)*.16; out*=np.where(t<dur,1,np.exp(-(t-dur)*(9 if n>50 else 6))); out*=smooth((L-t)/.12)
    return out*vel**1.15*.85
@functools.lru_cache(2048)
def pluck(n,vel,dur,bright=1.0,damp=1.0,pos=.23,pan=0.):
    """Harp, or a pizzicato bass when damp is high."""
    f0=hz(n); L=min(dur+.5,4.5); N=int(L*SR); t=T(N); r=rng('h',n); K=int(np.clip(8500/f0,4,26)); out=np.zeros(N,np.float32)
    for k in range(1,K+1):
        f=f0*k*np.sqrt(1+1.2e-4*k*k); a=abs(np.sin(np.pi*k*pos))/k**1.35*np.exp(-f/(2600*bright)); out+=a*np.sin(2*np.pi*np.fmod(f*t,1.)+r.uniform(0,.4)).astype(np.float32)*np.exp(-t*damp*(.9+.55*k)*2**((n-60)/16))
    out*=smooth(t/.0025); out+=noise(N,('pl',n),lambda f:bump(f,900*bright,1,1))*np.exp(-t*90)*.05
    out*=np.where(t<dur,1,np.exp(-(t-dur)*7))*smooth((L-t)/.1); return pan2(out*vel*.75,pan)
MODES={'marimba':((1,3.93,9.4),(1,.22,.05),(3.2,9,22)),'vibe':((1,3.99,10.1),(1,.16,.03),(.85,2.2,7)),'celesta':((1,2.02,4.1,6.2),(1,.22,.16,.05),(1.7,3.2,5,8)),
       'glass':((1,2.32,4.25,6.63),(1,.3,.12,.05),(.75,1.5,2.7,5)),'kalimba':((1,2.9,6.1),(1,.12,.08),(3.,9,18)),'bell':((.5,1,1.19,1.5,2,2.52,3.01,4.1,5.4),(.45,.8,.6,.28,.7,.25,.2,.13,.07),(.25,.45,.6,.7,.9,1.3,1.6,2.4,3.4))}
@functools.lru_cache(2048)
def mallet(n,vel,kind='marimba',L=None,pan=0.):
    fr,am,de=MODES[kind]; f0=hz(n); L=L or {'marimba':1.8,'vibe':4.,'celesta':2.6,'glass':4.5,'kalimba':1.8,'bell':8.}[kind]; N=int(L*SR); t=T(N); out=np.zeros(N,np.float32); r=rng('m',n,kind)
    for a,b,d in zip(fr,am,de):
        f=f0*a
        if f>15000: continue
        for c in (-.7,.8): out+=.5*b*(vel**(.4*(a>1.1)))*np.sin(2*np.pi*np.fmod(f*2**(c/1200)*t,1.)+r.uniform(0,6)*(a>1)).astype(np.float32)*np.exp(-t*d*2**((n-72)/20))
    if kind=='vibe': out*=1-.16*(.5+.5*np.sin(2*np.pi*4.3*t))
    out*=smooth(t/(.004 if kind!='glass' else .02)); out+=noise(N,('mk',n,kind),lambda f:bump(f,f0*1.6,.8,1))*np.exp(-t*110)*.06*smooth(t/.001)
    return pan2(out*vel*.6*smooth((L-t)/.25),pan)
def body_curve(kind):
    P={'violin':((290,3,1.),(480,3,1.1),(850,2,.7),(1250,2,.6),(2700,1.5,.55)),'cello':((110,3,.9),(220,3,1.2),(400,2.5,.9),(700,2,.55),(1500,1.3,.28)),'bass':((70,2,1.2),(140,2.5,1.),(300,2,.5),(700,1.5,.2)),
       'oo':((310,4,1.),(780,5,.42),(2500,6,.05)),'oh':((430,4,1.),(860,5,.6),(2600,6,.08)),'ah':((690,4,1.),(1120,5,.75),(2750,6,.2),(3600,6,.1)),'mm':((250,2.5,1.),(1100,4,.06)),
       'reed':((330,1.2,.8),(900,1.2,.6),(2100,1.5,.25)),'clar':((420,1.3,1.),(1400,1.5,.35)),'horn':((260,1.6,1.),(520,1.6,.7),(1100,1.6,.2))}[kind]
    cut={'violin':6500,'cello':3400,'bass':1500,'oo':3000,'oh':3400,'ah':6000,'mm':1800,'reed':4200,'clar':3600,'horn':2200}[kind]
    return lambda f:(.16+sum(bump(f,c,q,g) for c,q,g in P))*lp(f,cut,2)*hp(f,38,2)
@functools.lru_cache(1024)
def section(n,vel,dur,kind='violin',players=6,a=.35,r=.6,peak=.5,depth=.3,slope=1.0,vib=11,width=.7,trem=0.,air=.05,odd=1.0,seed=0,bright=1.0,center=0.):
    """A desk of players (or singers): each a little out, each with their own hand."""
    f0=hz(n); L=dur+r; N=int(L*SR); t=T(N); out=np.zeros((2,N+16),np.float32); K=int(np.clip(13000/f0,3,70)); R=rng('sec',n,kind,seed,round(dur,2))
    soft=table(K,slope+.75,odd,1); hard=table(K,slope,odd,1); lp0=(.25+.6*vel)*bright
    for p in range(players):
        dt=R.uniform(0,.045)*min(1,a*4); cents=R.normal(0,5.5)+R.uniform(4,9)*np.exp(-t*7)*-1*(kind in('violin','cello','bass'))
        vr=R.uniform(4.7,5.9); vd=vib*R.uniform(.7,1.25)*smooth((t-.25)/.9); f=f0*2**((cents+vd*np.sin(2*np.pi*vr*t+R.uniform(0,6))+4*(slowrand(N,(n,p,seed,'w'),1.6)-.5))/1200)
        e=swell(N,a*R.uniform(.85,1.25),r*R.uniform(.8,1.),dur,peak,depth); ph=R.uniform(0,1); b=np.clip(lp0*e,0,1); x=osc(f,soft,ph)*(1-b)+osc(f,hard,ph)*b
        if trem: x*=1-trem*(.5+.5*np.sin(2*np.pi*(R.uniform(9.5,12.5))*t+R.uniform(0,6)+2*slowrand(N,(p,n,'tr'),4)))
        x*=e*(1-.08*slowrand(N,(p,n,'am'),3)); q=center+(0 if players==1 else (p/(players-1)*2-1)*width); pan2(x,np.clip(q,-1,1),out,int(dt*SR),1/players**.62)
    if air: out[:,:N]+=noise(N,('air',n,kind),lambda f:hp(f,700,1)*lp(f,5200,1),2)*swell(N,a,r,dur,peak,depth)*air
    return out*vel*.13
def solo(notes,kind='violin',slope=1.05,vib=16,odd=1.,air=.06,glide=.075,a=.13,r=.35,pan=0.,seed=0,L=None):
    """A single player, legato: notes [(t,dur,midi,vel)], pitch slides between touching notes, vibrato blooms late."""
    end=max(x[0]+x[1] for x in notes)+r+.1; N=int((L or end)*SR); f=np.full(N,hz(notes[0][2]),np.float64); amp=np.zeros(N,np.float32); vb=np.zeros(N,np.float32); prev=None
    for t0,d,n,v in notes:
        i0=int(t0*SR); i1=min(N,int((t0+d+r)*SR)); 
        if i0>=N: continue
        k=i1-i0; tt=T(k); leg=prev is not None and t0-prev[0]<.06; base=np.full(k,float(n)); 
        if leg: g=glide*(1+.04*abs(n-prev[1])); base=prev[1]+(n-prev[1])*smooth(tt/g)
        f[i0:]=hz(n); f[i0:i1]=440*2**((base-69)/12); aa=a*(.55 if leg else 1.); e=smooth(tt/aa)*smooth((d+r-tt)/r)*(.8+.2*np.sin(np.pi*np.clip(tt/max(d,.1),0,1)))*v
        amp[i0:i1]=np.maximum(amp[i0:i1]*smooth(1-tt/.09) if leg else amp[i0:i1],e); vb[i0:i1]=smooth((tt-.22)/.7)*min(1,d/.9); prev=(t0+d,n)
    amp=signal.filtfilt(*signal.butter(1,18/(SR/2)),amp).astype(np.float32); t=T(N); K=int(np.clip(12000/hz(max(x[2] for x in notes)),3,60)); vv=vib*vb*np.sin(2*np.pi*np.cumsum(5.3+.7*(slowrand(N,('vr',seed),1.5)-.5))/SR)
    f=f*2**((vv+5*(slowrand(N,('dr',seed),2)-.5))/1200); b=np.clip(amp*.75,0,1); x=osc(f,table(K,slope+.8,odd,2))*(1-b)+osc(f,table(K,slope,odd,2))*b; x=x*amp*(1-.06*slowrand(N,('sa',seed),4))+noise(N,('sair',seed),lambda q:hp(q,900,1)*lp(q,5000,1))*amp*air
    return pan2(x*.17,pan)
@functools.lru_cache(1024)
def harmonium(n,vel,dur,a=.16,r=.28,ranks=(0,0,12),pan=0.):
    f0=hz(n); L=dur+r; N=int(L*SR); t=T(N); R=rng('hm',n); out=np.zeros((2,N+16),np.float32); e=smooth(t/a)*smooth((dur+r-t)/r); bel=1-.13*slowrand(N,('b',int(dur*10)),.9)-.02*np.sin(2*np.pi*5.1*t)*slowrand(N,('b2',n),.5)
    for i,o in enumerate(ranks):
        f=f0*2**(o/12)*2**((R.normal(0,1.6)+(3.4 if i==1 else 0)-3*np.exp(-t*9)*1+1.5*(bel-1))/1200); K=int(np.clip(9000/(f0*2**(o/12)),3,45)); pan2(osc(f,table(K,1.18,.75,3+i),R.uniform(0,1))*e*bel*(.5 if o==0 else .16),pan+(-.35,.35,0)[i%3],out)
    out[:,:N]+=noise(N,('hb',n),lambda f:bump(f,1800,.7,1),2)*e*.012; ck=noise(N,('ck',n),lambda f:bump(f,420,.8,1))*np.exp(-t*70)*.05*smooth(t/.002); out[:,:N]+=ck; return out*vel*.2
def flute(notes,seed=0,pan=0.,breath=.22,L=None,a=.07,r=.22):
    end=max(x[0]+x[1] for x in notes)+r+.1; N=int((L or end)*SR); out=np.zeros((2,N+32),np.float32); prev=None
    for j,(t0,d,n,v) in enumerate(notes):
        k=int((d+r)*SR); t=T(k); leg=prev is not None and t0-prev[0]<.06; base=float(n)*np.ones(k)
        if leg: base=n+(prev[1]-n)*np.exp(-t/.022)
        else: base=n-.35*np.exp(-t/.03)
        vb=smooth((t-.3)/.8); w=np.sin(2*np.pi*5.05*t+j); f=440*2**((base-69+.11*vb*w)/12); ph=2*np.pi*np.cumsum(f)/SR; e=smooth(t/a)*smooth((d+r-t)/r)*(1+.14*vb*w)*(.86+.14*np.sin(np.pi*np.clip(t/max(d,.1),0,1)))
        x=(np.sin(ph)+.24*v*np.sin(2*ph+.4)+.10*v*np.sin(3*ph)+.03*np.sin(4*ph)).astype(np.float32); f0=hz(n); b=noise(k,('fb',seed,j),lambda q:bump(q,f0,6,1.)+bump(q,2*f0,5,.5)+.10*hp(q,1500,1)*lp(q,6000,1)); b/=b.std()+1e-6
        chf=np.exp(-t*30)*.6*(not leg); pan2((x*.75+b*(breath+chf*.5))*e*v*.26,pan,out,max(0,int(t0*SR))); prev=(t0+d,n)
    return out
@functools.lru_cache(256)
def drum(kind,vel,n=38):
    f0=hz(n); L={'timp':3.2,'heart':1.1,'taiko':2.2,'brush':.5,'shaker':.16,'roll':1}[kind]; N=int(L*SR); t=T(N); out=np.zeros(N,np.float32)
    if kind in('timp',):
        for a,b,d in ((1,1,1.5),(1.504,.6,1.9),(1.742,.25,3),(2.0,.42,2.6),(2.44,.2,3.4),(2.9,.1,5)): out+=b*np.sin(2*np.pi*f0*a*t*(1+.006*np.exp(-t*20))+a).astype(np.float32)*np.exp(-t*d)
        out+=noise(N,'tp',lambda f:lp(f,320,2))*np.exp(-t*28)*1.2*vel; out*=smooth(t/(.006+.01*(1-vel)))*.4
    elif kind in('heart','taiko'):
        d=5.5 if kind=='heart' else 3.; ph=2*np.pi*np.cumsum(f0*(1+.9*np.exp(-t*26)))/SR; out=np.sin(ph).astype(np.float32)*np.exp(-t*d)*.8+np.sin(ph*1.59)*np.exp(-t*d*2)*.22+noise(N,kind,lambda f:lp(f,500 if kind=='taiko' else 220,2))*np.exp(-t*24)*.9; out*=smooth(t/.008)*.55
    elif kind=='brush': out=noise(N,'br',lambda f:hp(f,1800,1)*lp(f,7000,1))*np.exp(-t*13)*smooth(t/.03)*.5
    elif kind=='shaker': out=noise(N,'sh',lambda f:hp(f,4200,2)*lp(f,9500,1))*np.exp(-((t-.05)/.028)**2)*.4
    return pan2(out*vel*smooth((L-t)/.1),0)

# ---------------------------------------------------------------- rooms
@functools.lru_cache(16)
def ir(name):
    T60,pre,bright,size={'felt':(1.0,.008,1.0,.6),'hall':(3.0,.022,.85,1.),'vast':(5.2,.035,.75,1.5),'sky':(4.0,.05,1.05,1.3)}[name]; N=int((T60*1.05+pre)*SR); t=T(N); out=np.zeros((2,N),np.float32)
    for i,(lo,hi,k) in enumerate(((0,220,1.05),(220,700,1.1),(700,2000,1.),(2000,5000,.62*bright),(5000,14000,.3*bright))):
        nn=noise(N,('ir',name,i),lambda f:hp(f,max(lo,60),3)*lp(f,hi,3),2); out+=nn*np.exp(-6.91*t/(T60*k))*(1.,1.,.9,.7*bright,.45*bright)[i]*(.75 if i==0 else 1)
    out*=1-np.exp(-t/(.012*size)); out=np.pad(out,((0,0),(int(pre*SR),0)))[:,:N]; R=rng('er',name)
    for j in range(10):
        d=int((pre*.4+R.uniform(.004,.055)*size)*SR); out[j%2,d]+=R.uniform(.3,1.)*4*np.exp(-d/SR*18)*(1 if j%3 else -1)
    out*=smooth((T(N)[::-1])/.3); return out/np.sqrt((out**2).sum()/2)
def reverb(x,name,wet,dry=1.):
    h=ir(name); n=x.shape[1]; N=sfft.next_fast_len(n+h.shape[1]); w=sfft.irfft(sfft.rfft(x,N,axis=1)*sfft.rfft(h,N,axis=1),N,axis=1)[:,:n].astype(np.float32); return x*dry+w*wet
def tape(x,drive=1.):
    """Soft magnetic saturation plus the top end rolling off."""
    y=np.tanh(x*1.6*drive)/(1.6*drive); return eq(y,lambda f:lp(f,13500,2)*hp(f,28,2)*(1+.12*bump(f,95,1,1)))
class Stem:
    """A stereo canvas in seconds, with send groups for rooms and bodies."""
    def __init__(s,L): s.L=L; s.n=int(round(L*SR)); s.g={}
    def bus(s,k):
        if k not in s.g: s.g[k]=np.zeros((2,s.n),np.float32)
        return s.g[k]
    def add(s,x,t,g=1.,bus='main'):
        b=s.bus(bus); i=int(round(t*SR)); o=0
        if i<0: o=-i; i=0
        e=min(x.shape[1]-o,s.n-i)
        if e>0: b[:,i:i+e]+=x[:,o:o+e]*g
    def mix(s,rooms):
        """rooms: bus -> (body or None, room, wet, gain)"""
        out=np.zeros((2,s.n),np.float32)
        for k,x in s.g.items():
            body,room,wet,g=rooms[k]
            if body: x=eq(x,body_curve(body))
            out+=reverb(x,room,wet)*g if room else x*g
        return out

# ---------------------------------------------------------------- measuring and mastering
def kfilter(x):
    b1,a1=[1.53512485958697,-2.69169618940638,1.19839281085285],[1.,-1.69065929318241,.73248077421585]; b2,a2=[1.,-2.,1.],[1.,-1.99004745483398,.99007225036621]
    return signal.lfilter(b2,a2,signal.lfilter(b1,a1,x,axis=-1),axis=-1)
def lufs(x):
    x=np.atleast_2d(x); y=kfilter(x.astype(np.float64)); w=int(.4*SR); h=w//4; c=np.cumsum(np.pad((y**2).sum(0) if x.shape[0]>1 else 2*(y[0]**2),(1,0))); 
    if len(c)-1<=w: return -0.691+10*np.log10(c[-1]/(len(c)-1)+1e-12)
    i=np.arange(0,len(c)-1-w,h); p=(c[i+w]-c[i])/w; q=p[p>10**((-70+.691)/10)]
    if not len(q): return -99.
    g=10*np.log10(q.mean())-10; q=q[10*np.log10(q)>g]; return float(-0.691+10*np.log10(q.mean()))
def tpeak(x): x=np.atleast_2d(x); return float(20*np.log10(max(np.abs(signal.resample_poly(x,4,1,axis=1)).max(),1e-9)))
def limit(x,ceil=-1.3):
    """Look-ahead limiter on the true peak envelope."""
    x=np.atleast_2d(x); c=db(ceil); up=np.abs(signal.resample_poly(x,4,1,axis=1)).max(0); pk=up[:x.shape[1]*4].reshape(-1,4).max(1); need=np.maximum(1,pk/c)
    if need.max()<=1.0001: return x
    from scipy.ndimage import maximum_filter1d
    w=int(.006*SR)|1; e=maximum_filter1d(need,w*2+1); win=np.hanning(w+2); win/=win.sum(); e=np.convolve(np.pad(e,w,mode='edge'),win,'same')[w:-w]; b=signal.lfilter([1-np.exp(-1/(.12*SR))],[1,-np.exp(-1/(.12*SR))],e-1)+1; return (x/np.maximum(e,b)).astype(np.float32)
