"""Writing and mixing: note strings, phrases, parts, stems, cues."""
import re
import numpy as np
from score_inst import *
from score_inst import eq,lp,hp,bump
from synth import limit
TOK=re.compile(r'\[([^\]]+)\](?::([\d.]+))?([\'>cdgb]*)|(r|[A-G][#b]?\d)(?::([\d.]+))?([\'>cdgb]*)|(/)|(\|)')
BAR=[0]
def seq(s,at=0.):
    """'F#4:1 A4 [D4 F#4]:2 r:1 / ...' -> [(beat,dur,[midi],flags,phrase)]. / a new phrase, ' lift the bow after, > lean, c grow, d fade, g slide, b new bow."""
    out=[]; b=at; d=1.; ph=0; w=BAR[0]
    for g in TOK.finditer(s):
        if (g[7] or g[8]) and w and abs(b/w-round(b/w))*w>.03: print(f'   BAR LINE at {b:.2f} (bar {b/w+1:.2f}) in: ...{s[max(0,g.start()-60):g.start()+2]}')
        if g[7]: ph+=1; continue
        if g[8]: b=round(b/w)*w if w and abs(b/w-round(b/w))*w<.03 else b; continue
        ns=[m(x) for x in g[1].split()] if g[1] else ([] if g[4]=='r' else [m(g[4])]); q=g[2] or g[5]; d=float(q) if q else d; fl=g[3] or g[6] or ''
        if ns: out.append((b,d,ns,fl,ph))
        b+=d
    return out
NM=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
def tr(s,k):
    """The same music, k half steps away."""
    if isinstance(s,list): return [(tr(c[0],k),)+tuple(c[1:]) for c in s]
    f=lambda g:(lambda n:NM[n%12]+str(n//12-1))(m(g[0])+k); return re.sub(r'[A-G][#b]?\d',f,s)
def phrased(ev,v,arc=.22,lean=.012):
    """Dynamics of a singer: each phrase rises to its middle and falls, high notes are a little louder, long notes lean."""
    out=[]; ph={}
    for e in ev: ph.setdefault(e[4],[]).append(e)
    for es in ph.values():
        a=es[0][0]; z=es[-1][0]+es[-1][1]; mean=np.mean([e[2][-1] for e in es])
        for b,d,ns,fl,_ in es: x=(b+d*.4-a)/max(z-a,.01); out.append((b,d,ns,fl,v*(1-arc*.55+arc*np.sin(np.pi*min(1,x)**.85)+lean*(ns[-1]-mean))*(1.14 if '>' in fl else 1)))
    return sorted(out,key=lambda e:e[0])
class Part:
    """One player or desk with its own place in the room. lufs is where it sits in the mix."""
    def __init__(s,cue,stem,name,ins,lufs,room='hall',wet=.35,pan=0.,width=.6,players=1,body=None,trem=0.,lag=0.,hum=.008,vibx=1.,atk=1.,swl=.22,porta=1.,sym=0.,eq=None,lo=0,drive=0.):
        s.__dict__.update({k:v for k,v in locals().items() if k!='s'}); s.x=np.zeros((2,cue.n),np.float32); s.log=[]; s.lines=0; s.h=None; s.body=body or INS.get(ins,{}).get('body'); s.alt=np.zeros((2,cue.n),np.float32) if players>2 else None
    def hair(s,*pts): s.h=([p[0] for p in pts],[p[1] for p in pts]); return s
    def lev(s,b): return float(np.interp(b,*s.h)) if s.h else 1.
    def put(s,x,t,g=1.,pan=None,ch=None):
        c=s.x if ch is None else ch; i=int(round(t*SR)); o=0
        if i<0: o=-i; i=0
        e=min(x.shape[1]-o,c.shape[1]-i)
        if e>0:
            if pan is None: c[:,i:i+e]+=x[:,o:o+e]*g
            else: a=(np.clip(pan,-1,1)+1)*np.pi/4; c[0,i:i+e]+=x[0,o:o+e]*g*np.cos(a)*1.41; c[1,i:i+e]+=x[1,o:o+e]*g*np.sin(a)*1.41
    # -------- one voice in one line, by one player or a desk
    def sing(s,ev,v=.6,arc=.22,players=None,pan=None,width=None,ins=None,src=None,raw=False,gain=1.,tune=0.):
        C=s.cue; ev=ev if raw else phrased([(b*C.unit,d*C.unit,*q) for b,d,*q in seq(ev)] if isinstance(ev,str) else ev,v,arc); players=players or s.players; pan=s.pan if pan is None else pan; width=s.width if width is None else width; s.lines+=1; ins=ins or s.ins; notes=[]; rg=rng(C.name,s.name,s.lines)
        for i,(b,d,ns,fl,vel) in enumerate(ev):
            t0=C.t(b)+s.lag+(rg.normal(0,s.hum) if b>0 else 0); t1=C.t(b+d)+s.lag; gap=.0
            if "'" in fl: gap=min(.16,.22*(t1-t0))
            notes.append((max(0,t0),max(.06,t1-t0-gap),ns[-1]+tune,float(np.clip(vel,.05,1.)),fl+('b' if i and "'" in ev[i-1][3] else ''))); s.log.append((b,d,ns[-1],s.stem+'/'+s.name))
        end=min(C.n,int((max(a+b for a,b,*_ in notes)+1.6)*SR)); nc=int(np.ceil(end/HOP))+2; hair=None
        if s.h: bt=np.array(s.h[0],float); tm=np.array([C.t(x) for x in bt]); lv=np.array(s.h[1],float); hair=lambda tt:np.interp(tt-s.lag,tm,lv)
        for p in range(players):
            R=rng(C.name,s.name,s.lines,p); cur=perform(notes,ins,nc,R,players>1,hair,s.trem,s.vibx,s.atk,s.swl,s.porta); cur=cur if players>1 or INS[ins]['src']!='bow' else cur[:3]+(cur[3]*1.7,); x=voice(end,ins,cur,R.uniform(0,1) if players>1 else 0.,int(R.integers(1,2**31)),src); q=np.clip(pan+(0 if players==1 else (p/(players-1)*2-1)*width+R.normal(0,.05)),-1,1); a=(q+1)*np.pi/4; g=gain*.30/players**.6
            dl=int(max(0,q)*16)+(int(R.uniform(0,220)) if players>1 else 0); dr=int(max(0,-q)*16)+(int(R.uniform(0,220)) if players>1 else 0); c=s.alt if (s.alt is not None and p%2) else s.x; k=end-max(dl,dr); c[0,dl:dl+k]+=x[:k]*g*np.cos(a)*1.3; c[1,dr:dr+k]+=x[:k]*g*np.sin(a)*1.3
        return s
    def pad(s,ch,v=.5,tie=True,spread=.55,arc=.0,**kw):
        """ch: [(voicing,dur,flags?)]: each voice of the chord is its own line; repeated notes are held."""
        V=[c[0].split() for c in ch]; nv=max(map(len,V))
        for i in range(nv):
            ev=[]; b=0.
            for c,vs in zip(ch,V):
                fl=c[2] if len(c)>2 else ''; n=m(vs[i]) if i<len(vs) and vs[i]!='-' else None
                if n is not None:
                    if tie and ev and ev[-1][2][-1]==n and abs(ev[-1][0]+ev[-1][1]-b)<.01 and 'b' not in fl: ev[-1]=(ev[-1][0],ev[-1][1]+c[1],[n],ev[-1][3],ev[-1][4])
                    else: ev.append((b,c[1],[n],fl,v))
                b+=c[1]
            if ev: s.sing(ev,raw=True,pan=s.pan+(i/max(nv-1,1)*2-1)*spread,**kw)
        return s
    # -------- struck and plucked
    def hit(s,b,d,ns,v,roll=.012,pan=None,fn=None):
        C=s.cue; R=rng(C.name,s.name,round(b,3),tuple(ns)); v=v*s.lev(b); o=R.normal(0,s.hum)
        for i,n in enumerate(sorted(ns)):
            t=C.t(b)+s.lag+o+i*roll*(1+R.normal(0,.25))+R.normal(0,.002); dur=C.t(b+d)-C.t(b); vv=float(np.clip(v*R.normal(1,.05)*(1.06 if i==len(ns)-1 and len(ns)>1 else .92 if len(ns)>1 else 1),.06,1)); vv=round(vv*32)/32; dur=np.ceil(dur*5)/5
            k=s.ins if fn is None else fn; x=piano(n,vv,dur) if k=='piano' else pluck(n,vv,dur,k) if k in('harp','guitar','pizz','bpizz') else bar(n,vv,dur,k); s.put(x,t,1.,(s.pan if pan is None else pan)+(0 if k=='piano' else (n-66)/60*s.width)); s.log.append((b,min(d,2.),n,s.stem+'/'+s.name))
        return s
    def keys(s,ev,v=.5,arc=.2,ring=0.,roll=.012,**kw):
        for b,d,ns,fl,vel in phrased([(b*s.cue.unit,d*s.cue.unit,*q) for b,d,*q in seq(ev)] if isinstance(ev,str) else ev,v,arc): s.hit(b,d+ring,ns,vel,roll,**kw)
        return s
    def fig(s,ch,pats,v=.45,step=.5,acc=(1.,.8,.9,.78),hold=None,roll=.012,start=0.,**kw):
        """ch: [(voicing,dur)], pats: a string of steps for each chord: a digit picks a note of the voicing, (..) together, . rest. The pedal changes with the chord."""
        b=start
        for i,(vs,d,*_) in enumerate(ch):
            vs=[m(x) for x in vs.split()]; p=pats[i%len(pats)]; j=0
            for g in re.finditer(r'\((\w+)\)|(\w)|\.',p):
                q=g[1] or g[2]
                if q and j*step<d-1e-6:
                    ns=sorted({vs[int(c,16)%len(vs)] for c in q}); s.hit(b+j*step,hold or (d-j*step+.15),ns,v*acc[j%len(acc)]*(1+.10*np.sin(np.pi*j*step/d)),roll,**kw)
                j+=1
            b+=d
        return s
    def beat(s,kind,pat,bars,v=.4,step=.5,start=0.,n=38,acc=(1.,.8,.9,.78)):
        C=s.cue; bl=len(pat)*step
        for k in range(bars):
            for j,c in enumerate(pat):
                if c=='.': continue
                b=start+k*bl+j*step; R=rng(C.name,s.name,b); vv=round(float(np.clip(int(c,16)/9*v*s.lev(b)*acc[j%len(acc)]*R.normal(1,.07),.05,1))*24)/24
                x=drum(kind,vv,n) if kind in('timp','low','frame') else brush(kind,vv,int(R.integers(0,5))); s.put(x,C.t(b)+R.normal(0,s.hum)+s.lag,1.,s.pan)
        return s
    def drums(s,ev,kind='timp',v=.6,arc=.0):
        C=s.cue
        for b,d,ns,fl,vel in phrased([(b*C.unit,d*C.unit,*q) for b,d,*q in seq(ev)],v,arc):
            R=rng(C.name,s.name,b); s.put(drum(kind,round(float(np.clip(vel*s.lev(b)*R.normal(1,.05),.05,1))*24)/24,ns[0]),C.t(b)+R.normal(0,s.hum)+s.lag,1.,s.pan)
        return s
    def wash(s,b,d,v=.5,lo=1800,hi=9000):
        """A soft cymbal roll, or surf: noise that opens as it grows and dies away after beat b+d."""
        C=s.cue; t0,t1=C.t(b),C.t(b+d); up=t1-t0; N=int((up+2.6)*SR); t=np.arange(N)/SR; e=np.where(t<up,np.clip(t/up,0,1)**2.2,np.exp(-(t-up)*1.7))
        x=noise(N,(C.name,s.name,'w',b),lambda f:bump(f,lo,.5,1.)*lp(f,hi,2),2)*e; y=noise(N,(C.name,s.name,'x',b),lambda f:hp(f,lo*1.6,1)*lp(f,hi*1.3,2),2)*e**1.8*.7; s.put(((x+y)*.2*v*smooth((N/SR-t)/.4)).astype(np.float32),t0); return s
    def done(s):
        x=s.x
        if s.body:
            k=hash_(s.name)%5; h=body(s.body,k); h2=body(s.body,k+7); x=conv(x,np.stack((h,h*.8+h2*.2)) if s.players<3 else np.stack((h,h2)))
            if s.alt is not None: x+=conv(s.alt,np.stack((body(s.body,k+13),body(s.body,k+17))))
        if s.sym: x=x+fconv(x,strings_open())*s.sym
        if s.eq: x=eq(x,s.eq)
        if s.drive: r=x.std()*6+1e-9; x=np.tanh(x/r*s.drive)*r/s.drive
        l=lufs(x); g=db(s.lufs-l) if l>-90 else 0; return x*g
def hash_(x): return zlib_crc(x.encode())
from zlib import crc32 as zlib_crc
class Cue:
    def __init__(s,name,bpm,bpb,bars,key,tail=5.,rub=(0,),tempo=None,target=-18.,gain=0.):
        s.name,s.bpm,s.bpb,s.bars,s.key,s.target,s.gain=name,bpm,bpb,bars,key,target,gain; nb=bars*bpb; s.nb=nb; per=np.array([1+rub[int(i//bpb)%len(rub)]*(.6+.8*((i%bpb)/max(bpb-1,1))) for i in range(int(nb))]) if tempo is None else np.array(tempo,float)
        L=nb*60/bpm; per=per*(nb/per.sum()) if tempo is None else per; s.unit=1.; BAR[0]=bpb; s.grid=np.append(0,np.cumsum(per*60/bpm)); s.L=float(s.grid[-1]) if tempo is not None else L; s.L=round(s.L*SR)/SR; s.n=int(round((s.L+tail)*SR)); s.parts=[]; s.chords=[]
    def t(s,b):
        nb=s.nb; k=len(s.grid)-1
        if b<0: return b*60/s.bpm
        if b>=k: return float(s.grid[-1]+(b-k)*60/s.bpm)
        i=int(b); return float(s.grid[i]+(s.grid[i+1]-s.grid[i])*(b-i))
    def part(s,stem,name,ins,lufs,**k): p=Part(s,stem,name,ins,lufs,**k); s.parts.append(p); return p
    def harmony(s,ch):
        b=0.
        for vs,d,*_ in ch: s.chords.append((b,[m(x) for x in vs.split() if x!='-'])); b+=d
        return ch
    def render(s,want=None):
        """-> {stem:(2,n)}, all scaled together so that the sum sits at the target."""
        st={}; s.report=[]
        rooms={}
        for p in s.parts:
            if want and p.stem not in want: continue
            x=p.done(); st.setdefault(p.stem,np.zeros((2,s.n),np.float32)); st[p.stem]+=x; r=rooms.setdefault((p.stem,p.room),np.zeros((2,s.n),np.float32)); r+=x*p.wet; s.report.append((p.stem,p.name,p.lufs)); p.x=p.alt=None
        for (k,r),x in rooms.items(): st[k]+=fconv(x,room(r))
        f=np.ones(s.n,np.float32); q=int(.5*SR); f[-q:]=smooth(np.linspace(1,0,q))
        for k in st: st[k]=eq(tape(st[k],.9),lambda q:(1+.55*(q/4200)**2)/(1+(q/4200)**2)*hp(q,34,2))*f
        for k in st: a=(st[k][0]+st[k][1])*.5; b=eq((st[k][0]-st[k][1])*.5,lambda q:hp(q,170,1)*.92); st[k]=np.stack((a+b,a-b))
        g=db(s.target-lufs(sum(st.values()))); s.g=g
        for k in st: st[k]=st[k]*g
        return st
