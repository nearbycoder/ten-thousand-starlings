"""A marsh evening in two minutes, mixed the way AudioView mixes it, to judge the balance of music, wings and effects without starting the game.
python audio/fx_mix.py [marsh|city]  ->  audio/out/mix_<name>.wav, and one line of loudness per group."""
import sys
from fxlib import *
CUR=lambda v:v**1.3
M=CUR(.9); MUS,SFX,AMB=M*CUR(.8),M*CUR(.9),M*CUR(.8)
def load(p,gain=1):
    x,sr=sf.read(p,always_2d=True); x=x.T.astype(np.float32); x=x if x.shape[0]==2 else np.repeat(x,2,0); return (x if sr==SR else signal.resample_poly(x,SR//np.gcd(SR,sr),sr//np.gcd(SR,sr),axis=1).astype(np.float32))*gain
def table_(kind):
    o={}
    for l in open(os.path.join(OUT,kind,kind+'.txt')): p=l.split(); (o.__setitem__(p[0],p[1:]) if p and p[0][0]!='#' else None)
    return o
S01=lambda a,b,v:smooth((v-a)/(b-a))
class Mix:
    def __init__(s,L): s.L=L; s.n=int(L*SR); s.g={}; s.fx=table_('fx'); s.amb=table_('amb'); s.duck=np.ones(s.n,np.float32); s.c={}
    def bus(s,k): return s.g.setdefault(k,np.zeros((2,s.n),np.float32))
    def play(s,name,at,vol=1,pan=0,pitch=1,group='fx',bus=SFX):
        r=s.fx.get(name)
        if r is None: print('missing',name); return
        k=s.c.get(name,0); s.c[name]=k+1; d=os.path.join(OUT,'fx'); fs=sorted(f for f in os.listdir(d) if f==name+'.ogg' or re.match(re.escape(name)+r'_[0-9]{1,2}\.ogg$',f) and int(f[len(name)+1:-4])<30); x=load(os.path.join(d,fs[k%len(fs)]),db(float(r[0]))*vol*bus)
        if pitch!=1: m=int(x.shape[1]/pitch); i=np.arange(m)*pitch; x=np.stack([np.interp(i,np.arange(x.shape[1]),c) for c in x]).astype(np.float32)
        a=(pan*.85+1)*np.pi/4; x=x*np.array([[np.cos(a)],[np.sin(a)]])*1.414; i=int(at*SR); e=min(x.shape[1],s.n-i); s.bus(group)[:,i:i+e]+=x[:,:e] if e>0 else 0
    def note(s,fam,midi,at,vol,pan=0):
        ks=[int(k[len(fam)+1:]) for k in s.fx if k.startswith(fam+'_') and k[len(fam)+1:].isdigit()]; b=min(ks,key=lambda k:abs(k-midi)); s.play('%s_%d'%(fam,b),at,vol,pan,2**((midi-b)/12),group=fam)
    def hum(s,name,lev,group,bus,at=.3):
        r=s.amb.get(name)
        if r is None: print('missing',name); return
        x=load(os.path.join(OUT,'amb',name+'.ogg')); L=float(r[0]); o=np.zeros((2,s.n),np.float32); t=-at*L
        while t<s.L:
            i=int(t*SR); a=max(0,-i); e=min(x.shape[1],s.n-i)
            if e>a: o[:,i+a:i+e]+=x[:,a:e]
            t+=L
        s.bus(group)[:]+=o*np.asarray(lev,np.float32)*db(float(r[1]))*bus
def score(mx,act,want):
    p=os.path.join(OUT,'music','music.txt'); cue=None; ch=[]
    if not os.path.exists(p): return None,[]
    for l in open(p):
        w=l.split()
        if w and w[0]==act: cue=w
        elif w and w[0]=='chord' and w[1]==act: ch.append((float(w[2]),[int(v) for v in w[3].split(',')]))
    if cue is None: return None,[]
    L=float(cue[1])
    for k,st_ in enumerate(('bed','harmony','melody','pulse','shimmer')):
        f=os.path.join(OUT,'music','%s_%s.ogg'%(act,st_))
        if not os.path.exists(f): continue
        x=load(f,db(float(cue[5]) if len(cue)>5 else 0)*MUS); t=0
        while t<mx.L: i=int(t*SR); e=min(x.shape[1],mx.n-i); mx.bus('music')[:,i:i+e]+=x[:,:e]*want[k][i:i+e]*mx.duck[i:i+e]; t+=L
    return cue,ch
def flockhum(m,cnt,e,turn,rush):
    lg=np.log10(cnt); hard=S01(.12,.85,e); soft=np.sqrt(1-.85*hard**2); few=S01(.45,1.05,lg)*(1-.8*S01(1.7,2.6,lg)); many=S01(1.45,2.3,lg)*(1-.45*S01(3,3.8,lg)); sea=S01(2.35,3.7,lg); push=.3+.7*np.clip(.25+e,0,1)
    for n,l in (('few_soft',few*soft*push),('few_hard',few*hard*push),('many_soft',many*soft*push),('many_hard',many*hard*push),('sea_soft',sea*(.55+.45*soft)*(.45+.55*push)),('sea_hard',sea*hard*push),('turn',S01(1.3,3.2,lg)*np.clip(.9*turn**2+.8*rush,0,1)),('air',(1-.7*S01(.8,2.4,lg))*e**2)): m.hum('flock_'+n,l,'flock',SFX)
def evening(act='marsh'):
    L=120; m=Mix(L); t=T(m.n); r=rng('evening',act); big=act!='marsh'
    cnt=np.exp(np.interp(t,[0,10,25,45,70,95,120],np.log([2200,2400,2800,3500,5000,6500,8000] if big else [1,3,8,22,60,110,185]))); e=np.clip(.35+.35*np.sin(t*.55)+.25*np.sin(t*1.31+1),0,1); tense=np.interp(t,[0,56,60,66,69,74,120],[0,0,.4,1,1,.1,0]); turn=np.clip(.2+.5*np.sin(t*.55+1.2)**4,0,1); wav=[(67.6,1.),(91.,.5)]; rush=sum(np.where(t>=a,np.maximum(0,k-(t-a)*.75),0) for a,k in wav); e=np.clip(e+.6*rush,0,1)
    for a,k in wav: m.duck*=(1-(1-np.interp(k,[0,1],[.8,.42]))*smooth((t-a)/.12)*np.clip(1-(t-a-.8)/1.8,0,1)).astype(np.float32)
    fill=np.clip((np.log10(cnt)-(3.34 if big else 0))/(3.91-3.34 if big else 2.28),0,1); g=np.clip(fill*.75+t/125*.45,0,1); glow=np.clip(.2+.3*np.sin(t*.2)**2,0,1)
    want=[np.ones(m.n),.22+.78*S01(.04,.42,g),S01(.16,.5,g)*(1-.45*tense)*(.72+.28*glow),np.clip(.1*S01(.1,.5,g)+.4*S01(.25,.8,g)*(.35+.65*e)+.95*S01(.25,.8,tense),0,1),np.clip(.25*S01(.3,.9,t/120)+.75*glow*(.5+.5*g)+.25*S01(.55,1,g),0,1)]
    cue,ch=score(m,act,want); bpm=float(cue[2]) if cue else 72; Lm=float(cue[1]) if cue else 1e9; flockhum(m,cnt,e,turn,rush)
    m.hum(act,np.ones(m.n)*(1-.35*tense),'place',AMB); m.hum('wind',.22+.4*np.clip(.3+.3*np.sin(t*.11),0,1),'place',AMB)
    def chord(at): b=(at%Lm)*bpm/60; c=[x for x in ch if x[0]<=b+.02]; return c[-1][1] if c else [62,65,69,72,76]
    # its own wings
    if not big:
        for i in range(4):
            a=0. if i==0 else (8,14,20)[i-1]
            while a<40: m.play('flap_hard' if e[int(a*SR)]>.55 else 'flap',a,(.45+.45*e[int(a*SR)])/(1+.28*i)*(1-S01(.75,1.35,np.log10(cnt[int(a*SR)]))),0,.93+.16*e[int(a*SR)],group='flap'); a+=1/(5.6+.3*i)*r.uniform(.95,1.05)
    st16=60/bpm/4; step=0
    for a,b in ((6,1),(9,1),(12,1),(17,2),(20,3),(24,4),(30,5),(34,3),(40,8),(48,6),(53,12),(80,12),(84,14),(95,20),(104,30),(108,40)):
        k=1 if b<2 else 2 if b<5 else 3 if b<20 else 4; at=np.ceil(a/st16*2)*st16/2
        for i in range(k): c=chord(at); tones=[q for q in range(79,104) if any((q-n)%12==0 for n in c)]; m.note('join',tones[min(step%(2*len(tones)-2),2*len(tones)-2-step%(2*len(tones)-2))],at,.82/k**.35,r.uniform(-.5,.5)); step+=1; at+=st16
        if b>=4: m.play('flurry',a,.5,r.uniform(-.5,.5))
    for a in np.arange(26,29,.31): m.note('feed',r.choice([q for q in range(69,94) if any((q-n)%12==0 for n in chord(a))]),a,.7,.2)
    for nm,a,v,p in (('takeoff',0,.5,0),('curlew',14,.7,-.6),('thread',42,.9,.1),('bittern',50,.75,.5),('falcon',56,.8,.5),('breath',62,1,.5),('falcon',62,1,.5),('stoop',64.6,1,.3),('miss',67.4,1,.1),('wave_r',67.6,1,0),('perfect',67.7,.9,0),('falcon_far',74,.8,-.5),('lift',86,1,-.2),('wave_l',91,.6,0),('curlew',99,.6,.5),('homeward',108,.7,0)): m.play(nm,a,v,p)
    for k,q in enumerate((69,74,78,81,86)): m.note('glass',q,67.8+k*.2,.85,-.4+.2*k)
    return m
def report(m,name):
    tot=sum(m.g.values()); 
    for k,x in sorted(m.g.items()): print('%-8s lufs %6.1f  loudest %6.1f  peak %5.1f'%(k,lufs(x),mom(x,.4),20*np.log10(np.abs(x).max()+1e-9)))
    print('%-8s lufs %6.1f  loudest %6.1f  true peak %5.1f'%('all',lufs(tot),mom(tot,.4),tpeak(tot))); w=10*SR
    print('every 10 s, music / flock / all: '+'  '.join('%.0f/%.0f/%.0f'%tuple(-.691+10*np.log10((kfilter(x[:,i:i+w])**2).sum(0).mean()+1e-12) for x in (m.g.get('music',tot*0),m.g['flock'],tot)) for i in range(0,m.n-w+1,w)))
    sf.write(os.path.join(TMP,'mix_%s.wav'%name),tot.T,SR,subtype='PCM_16'); picture(tot[:, ::2] if False else tot[:, :m.n],os.path.join(TMP,'mix_%s.png'%name),name) if '-p' in sys.argv else None
if __name__=='__main__':
    for a in [x for x in sys.argv[1:] if x[0]!='-'] or ['marsh']: print('==',a); report(evening(a),a)
