"""Helpers for the effects of Ten Thousand Starlings: grains, bird voices, levels, files. Everything is computed; there is no recording anywhere."""
import os, sys, ctypes, subprocess, hashlib
from synth import *
import soundfile as sf
from scipy import signal
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(HERE,'..','unity','Assets','Resources','Audio'); TMP=os.path.join(HERE,'out'); os.makedirs(TMP,exist_ok=True)

def _kernel():
    src=os.path.join(HERE,'fx_kernel.c'); tag=hashlib.md5(open(src,'rb').read()).hexdigest()[:8]; lib=os.path.join(TMP,'fx_kernel_%s.so'%tag)
    if not os.path.exists(lib):
        t=lib+'.%d'%os.getpid(); subprocess.check_call(['cc','-O3','-ffast-math','-shared','-fPIC','-o',t,src]); os.replace(t,lib)
    k=ctypes.CDLL(lib); f=np.ctypeslib.ndpointer; k.scatter.argtypes=[f(np.float32),f(np.float32),ctypes.c_int64,f(np.float32),ctypes.c_int64,ctypes.c_int64,f(np.float64),f(np.int32),f(np.float32),f(np.float32),f(np.float32)]; return k
_K=None
def scatter(n,bank,t,which,g,pan,rate=None):
    """Drop grains bank[which] at t seconds with gain g and pan -1..1. Returns (2,n)."""
    global _K; _K=_K or _kernel(); m=len(t); a=(np.clip(pan,-1,1)+1)*np.pi/4; c=lambda x,ty:np.ascontiguousarray(np.broadcast_to(x,m).astype(ty)); L=np.zeros(n,np.float32); R=np.zeros(n,np.float32); b=np.ascontiguousarray(bank.astype(np.float32))
    _K.scatter(L,R,n,b,b.shape[1],m,c(np.asarray(t)*SR,np.float64),c(which,np.int32),c(g*np.cos(a)*1.414,np.float32),c(g*np.sin(a)*1.414,np.float32),c(1. if rate is None else rate,np.float32)); return np.stack([L,R])
def pad(xs,L=None):
    L=L or max(len(x) for x in xs)+4; o=np.zeros((len(xs),L),np.float32)
    for i,x in enumerate(xs): k=min(L,len(x)); o[i,:k]=x[:k]
    return o
def env(t,a,d,p=1.): return smooth(t/a)*np.exp(-np.maximum(t-a,0)/d)**p
def bell(t,c,w): return np.exp(-((t-c)/w)**2)
def st(x): return x if x.ndim==2 else np.stack([x,x])
def mono(x): return x if x.ndim==1 else x.mean(0)
def fadeio(x,i=.002,o=.01):
    x=np.array(x,np.float32); n=x.shape[-1]; a,b=int(i*SR),int(o*SR); x[...,:a]*=smooth(np.arange(a)/max(a,1)); x[...,n-b:]*=smooth(np.arange(b)[::-1]/max(b,1)); return x
def curve(n,pts,kind='smooth'):
    """Piecewise curve through (seconds, value) points."""
    t=np.arange(n)/SR; p=np.array(pts,float); i=np.clip(np.searchsorted(p[:,0],t,side='right')-1,0,len(p)-2); u=np.clip((t-p[i,0])/np.maximum(p[i+1,0]-p[i,0],1e-6),0,1); u=smooth(u) if kind=='smooth' else u; return p[i,1]*(1-u)+p[i+1,1]*u
def place(items,L=None,ch=2):
    """items: (x, at seconds, gain, pan) onto one canvas."""
    n=int((L or max(at+x.shape[-1]/SR for x,at,_,_ in items)+.05)*SR); o=np.zeros((2,n),np.float32)
    for x,at,g,p in items:
        i=max(0,int(at*SR)); y=st(x); a=(p+1)*np.pi/4; gl,gr=np.cos(a)*1.414*g,np.sin(a)*1.414*g; k=min(y.shape[1],n-i)
        if k>0: o[0,i:i+k]+=y[0,:k]*gl; o[1,i:i+k]+=y[1,:k]*gr
    return o if ch==2 else o.mean(0)
def sweepbp(x,fc,q=1.2,block=512):
    """Band-pass whose centre moves (fc: array, Hz). State variable filter, sample by sample in small blocks."""
    y=np.zeros_like(x,dtype=np.float32); zi=None; n=len(x); 
    for i in range(0,n,block):
        f=float(fc[min(i+block//2,n-1)]); b,a=signal.iirpeak(np.clip(f,30,SR*.45),q,SR); zi=np.zeros(2) if zi is None else zi; y[i:i+block],zi=signal.lfilter(b,a,x[i:i+block],zi=zi)
    return y
def reso(x,freqs,q,g):
    o=np.zeros(x.shape,np.float32)
    for f,qq,gg in zip(freqs,np.broadcast_to(q,len(freqs)),np.broadcast_to(g,len(freqs))): b,a=signal.iirpeak(f,qq,SR); o+=signal.lfilter(b,a,x,axis=-1).astype(np.float32)*gg
    return o
def far(x,d,wet=None,room='sky'):
    """How it sounds from a distance d 0..1: duller, and more air than bird."""
    y=eq(st(x) if x.ndim==1 else x,lambda f:lp(f,9500*(1-d)**1.6+900,1)*hp(f,60+160*d,1)); n=y.shape[1]; y=np.pad(y,((0,0),(0,int((.8+2.2*d)*SR)))); w=.12+.75*d if wet is None else wet; return reverb(y,room,w,1-.45*d)

# ---------------------------------------------------------------- a bird's voice: one or two whistles, each a frequency drawn by hand
def voice(f,a,harm=(1,.12,.05),fm=0,fmr=90,breath=.03,key=0,rough=0):
    """f, a: arrays (Hz, 0..1). fm: depth in semitones of a fast flutter at fmr Hz."""
    n=len(f); t=T(n); f=np.asarray(f,float)*2**(fm*np.sin(2*np.pi*fmr*t)/12.); ph=2*np.pi*np.cumsum(f)/SR; o=np.zeros(n,np.float32); top=np.max(f)
    for k,h in enumerate(harm,1):
        if h and top*k<17000: o+=h*np.sin(ph*k+.3*k).astype(np.float32)
    if rough: o*=1-rough*(.5+.5*np.sin(ph*.5))*(.6+.4*noise(n,('vr',key),lambda q:lp(q,300,1))/.1).clip(0,1.6).astype(np.float32)
    if breath: b=noise(n,('vb',key),lambda q:hp(q,1200,1)*lp(q,9000,1)); o+=b*breath*3
    return (o*np.asarray(a)).astype(np.float32)

# ---------------------------------------------------------------- levels and files
def mom(x,w=.12):
    """Loudest short moment, K weighted, dB."""
    y=kfilter(st(x).astype(np.float64)); p=(y**2).sum(0); k=min(int(w*SR),len(p)); c=np.cumsum(np.pad(p,(1,0))); return float(-.691+10*np.log10(max((c[k:]-c[:-k]).max()/k,1e-12)))
def ogg(path,x,q=.45):
    os.makedirs(os.path.dirname(path),exist_ok=True); t=path+'.tmp%d'%os.getpid(); x=np.atleast_2d(x); y=x.T.astype(np.float32)
    with sf.SoundFile(t,'w',SR,x.shape[0],format='OGG',subtype='VORBIS',compression_level=1-q) as f:
        for i in range(0,len(y),8192): f.write(y[i:i+8192])
    os.replace(t,path)
_rows={}
def _note(kind,name,row):
    d=os.path.join(TMP,'rows'); os.makedirs(d,exist_ok=True); open(os.path.join(d,kind+'~'+name),'w').write(row)
def trim(x,db_=-52):
    y=np.abs(st(x)).max(0); k=y.max()*10**(db_/20); w=np.nonzero(y>k)[0]; a=max(0,w[0]-int(.001*SR)); b=min(len(y),w[-1]+int(.01*SR)); return x[...,a:b]
WIDE={'wave_r','wave_l','miss','thread','perfect','wonder','migrate','takeoff','thunder_near','lift'}   # everything else is mono, and the game puts it where it belongs
def fx(name,takes,play=-26,spread=25,gap=.05,rank=1,stereo=False,q=.3,cut=True,out=.012,start=.0008):
    """Write variants and the level row. play: how loud it should be in the game (loudest 120 ms, K weighted dB)."""
    takes=takes if isinstance(takes,(list,tuple)) else [takes]; ys=[]; stereo=name in WIDE
    for x in takes:
        x=x if stereo else mono(x)[None]; x=eq(np.atleast_2d(x),lambda f:hp(f,24,2)); x=np.atleast_2d(x); x=trim(x) if cut else x; x=fadeio(x,start,max(min(out,x.shape[1]/SR*.35),x.shape[1]/SR*.12)); ys.append(x)
    ref=[mom(y) for y in ys]; m=np.mean(ref); ys=[y*db(m-r) for y,r in zip(ys,ref)]; pk=max(tpeak(y) for y in ys); g=-1.6-pk; ys=[y*db(g) for y in ys]; lev=m+g
    if lev<play:   # too spiky to be as loud as asked: hold the peaks
        need=play-lev; ys=[limit(y*db(need),-1.5) for y in ys]; lev=play
    for f in os.listdir(os.path.join(OUT,'fx')) if os.path.isdir(os.path.join(OUT,'fx')) else []:
        if re.match(re.escape(name)+r'(_[0-9]{1,2})?\.ogg$',f) and not re.match(re.escape(name)+r'_[3-9][0-9]\.ogg$',f): os.remove(os.path.join(OUT,'fx',f))
    for i,y in enumerate(ys): ogg(os.path.join(OUT,'fx',name+('_%d'%(i+1) if len(ys)>1 else '')+'.ogg'),y,q)
    _note('fx',name,'%s %.1f %d %.3f %d'%(name,play-lev,spread,gap,rank)); print('fx  %-16s %d take(s) %5.2fs  play %.0f gain %.1f'%(name,len(ys),ys[0].shape[1]/SR,play,play-lev),flush=True)
def loop(name,x,L,play=-34,bus='',X=None,q=.2,cross=True,stereo=True):
    """x: (2, L+X) of texture. The first X seconds fade in and the last X fade out with equal power, so a pass begun L after the last joins it unheard."""
    n=int(L*SR); x=np.atleast_2d(x); X=(x.shape[1]-n)/SR if X is None else X; k=int(X*SR); x=x[:,:n+k].copy(); x=eq(x,lambda f:hp(f,24,2)); x=np.atleast_2d(x)
    if cross: u=np.arange(k)/k*np.pi/2; x[:,:k]*=np.sin(u); x[:,n:n+k]*=np.cos(u)
    x=x if stereo else x.mean(0)[None]; lev=lufs(x if stereo else np.repeat(x,2,0)); g=min(-1.8-tpeak(x),-13-lev); x=x*db(g); x=limit(x,-1.5); lev+=g
    ogg(os.path.join(OUT,'amb',name+'.ogg'),x,q); _note('amb',name,('%s %.3f %.1f %s'%(name,L,play-lev,bus)).strip()); print('amb %-16s L %.1f + %.1f  play %.0f gain %.1f'%(name,L,X,play,play-lev)+('   '+__import__('fx_wings').grainy(x) if name.startswith('flock') else ''),flush=True)
# The last word on balance, in dB, by the start of the name. Change it and run  python audio/fxlib.py  : nothing is made again, only the tables are written.
TRIM={'join_':4,'feed_':3,'flap':2,'flurry':1,'flock_few':4,'flock_many':3.5,'flock_sea':1,'flock_turn':2,'marsh':4,'town':4,'coast':3,'city':3,'crossing':3,'wind':2,'chatter':2,'glass_':1.5,'curlew':2,'bittern':2}
def _trim(row):
    p=row.split(); i=1 if p[0] in _FX else 2; d=max([(len(k),v) for k,v in TRIM.items() if p[0].startswith(k)],default=(0,0))[1]; p[i]='%.1f'%min(0,float(p[i])+d); return ' '.join(p)
_FX=set()
def tables():
    d=os.path.join(TMP,'rows'); _FX.clear(); _FX.update(f[3:] for f in os.listdir(d) if f.startswith('fx~'))
    for kind,head in (('fx','# name gainDb pitchSpreadCents minGapSeconds rank   (made by audio/fx_all.py)'),('amb','# name L gainDb [fx]   (made by audio/fx_all.py)')):
        rows=[_trim(open(os.path.join(d,f)).read()) for f in sorted(os.listdir(d)) if f.startswith(kind+'~')]; p=os.path.join(OUT,kind,kind+'.txt'); os.makedirs(os.path.dirname(p),exist_ok=True); open(p+'.tmp','w').write('\n'.join([head]+rows)+'\n'); os.replace(p+'.tmp',p)
def picture(x,path,title='',fmax=16000):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    x=mono(x); f,t,S=signal.spectrogram(x,SR,nperseg=1024,noverlap=768); fig,a=plt.subplots(2,1,figsize=(12,6),height_ratios=[1,3]); a[0].plot(np.arange(len(x))/SR,x,lw=.4); a[0].set_xlim(0,len(x)/SR); a[0].set_title(title); a[1].pcolormesh(t,f,10*np.log10(S+1e-12),vmin=-100,vmax=-30,cmap='magma'); a[1].set_ylim(0,fmax); fig.tight_layout(); fig.savefig(path,dpi=70); plt.close(fig)
def run(jobs,argv):
    """python fx_x.py [name ...]: only those (or all)."""
    import time
    for n,f in jobs.items():
        if argv and not any(n==a or n.startswith(a+'_') or (a.endswith('*') and n.startswith(a[:-1])) for a in argv): continue
        t=time.time(); f(); print('    %.1fs'%(time.time()-t),flush=True)
    tables()
if __name__=='__main__': tables(); print('tables written')
