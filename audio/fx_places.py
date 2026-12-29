"""Where we are: the air of each act, the weather, and what goes on a long way off."""
import sys
from fxlib import *
from fx_wings import tilt
from fx_events import hiss, panned, travel
XF=3.
def rms(x): return x/np.sqrt((x**2).mean()+1e-12)
def windy(n,key,c=300,rate=.18,whist=.25,wide=True):
    """Air moving: a low body, a breathy middle that comes and goes, and a thin whistle in something."""
    o=np.zeros((2,n),np.float32)
    for ch in range(2):
        g=slowrand(n,(key,'g',ch//(1+(not wide))),rate); lo=rms(noise(n,(key,'l',ch),lambda f:bump(f,c*.55,.6,1)*lp(f,900,1)*hp(f,50,1))); mi=rms(noise(n,(key,'m',ch),lambda f:bump(f,c*2.4,.7,1)*lp(f,3500,1))); hi=rms(noise(n,(key,'h',ch),lambda f:bump(f,c*4.3,7,1))); o[ch]=lo*(.5+.5*g)+mi*(.12+.6*g**2)+hi*g**3*whist
    return o
def reeds(n,key,dens=900):
    """Dry reeds leaning on each other: many tiny papery ticks, thicker in the gusts."""
    L=n/SR; r=rng(key); m=int(L*dens); g=slowrand(n,(key,'g'),.22)**1.8; at=np.sort(r.uniform(0,L,m)); keep=r.random(m)<g[np.minimum((at*SR).astype(int),n-1)]*1.3; at=at[keep]; m=len(at)
    G=[]
    for i in range(40): k=int(.05*SR); t=T(k); f=r.uniform(1600,5200); x=noise(k,(key,i),lambda q:bump(q,f,1.8,1))*env(t,r.uniform(.001,.012),r.uniform(.004,.014)); G.append(x/np.sqrt((x**2).sum()))
    return scatter(n,pad(G),at,r.integers(0,40,m),r.exponential(1,m),r.uniform(-.95,.95,m),r.uniform(.7,1.4,m))
def laps(n,key,rate=.8,f0=520,size=1.):
    """Small water against wood and mud: short round gulps."""
    L=n/SR; r=rng(key); m=int(L*rate); G=[]
    for i in range(24): 
        k=int(.34*SR); t=T(k); f=r.uniform(.6,1.5)*f0*(1+.9*np.minimum(t/.12,1)**1.5); x=np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.01,r.uniform(.02,.05))+.8*noise(k,(key,i),lambda q:bump(q,f0*1.8,1,1))*env(t,.04,.07)*2.; G.append(x/np.sqrt((x**2).sum()))
    return scatter(n,pad(G),r.uniform(0,L,m),r.integers(0,24,m),r.exponential(1,m)*size,r.uniform(-.8,.8,m),r.uniform(.7,1.3,m))
def surf(n,key,per=8.5,lo=200,hi=3200,crash=1.):
    """Waves coming in: each one gathers, falls, and runs back through the shingle."""
    L=n/SR; r=rng(key); o=np.zeros((2,n),np.float32); t0=-6.
    while t0<L:
        D=9.5; k=int(D*SR); t=T(k); g=r.uniform(.5,1); a=smooth(t/2.6)**2*np.exp(-np.maximum(t-2.6,0)/1.5); b=smooth((t-2.3)/.35)*np.exp(-np.maximum(t-2.65,0)/.8); c=smooth((t-3.4)/1.4)*np.exp(-np.maximum(t-4.6,0)/1.6); K=(key,int(t0*100)); p=r.uniform(-.6,.6)
        x=rms(noise(k,(K,1),lambda f:bump(f,lo,.6,1)*lp(f,900,1)))*a*.8+rms(noise(k,(K,2),lambda f:hp(f,350,1)*lp(f,hi,1)))*b*.8*crash+rms(noise(k,(K,3),lambda f:bump(f,3300,.8,1)))*c*.16; y=panned(x*g,np.linspace(p,p*.2,k)); i=int(t0*SR); s=max(0,-i); e=min(k,n-i); 
        if e>s: o[:,i+s:i+e]+=y[:,s:e]
        t0+=per*r.uniform(.75,1.3)
    return o
def far_murmur(n,key,c=140,top=700): return rms(noise(n,key,lambda f:bump(f,c,.6,1)*lp(f,top,2)*hp(f,40,1),2))*(.7+.3*slowrand(n,(key,'s'),.12))
def insects(n,key,dens=26):
    """Midges over the mud: threads of sound that come close and go away."""
    r=rng(key); L=n/SR; o=np.zeros((2,n),np.float32)
    for i in range(int(L*dens/20)): 
        d=r.uniform(1.5,4); k=int(d*SR); t=T(k); f=r.uniform(420,640)*(1+.02*np.sin(2*np.pi*r.uniform(3,7)*t)+.05*(slowrand(k,(key,i),2)-.5)); x=osc(f,table(14,.9,.7,3))*np.sin(np.pi*t/d)**3; j=int(r.uniform(-1,L)*SR); s=max(0,-j); e=min(k,n-j); y=panned(eq(x,lambda q:bump(q,1900,1,1)*lp(q,5200,1)),travel(k,r.uniform(-.9,.9),r.uniform(-.9,.9)))
        if e>s: o[:,j+s:j+e]+=y[:,s:e]*r.uniform(.3,1)
    return o
N=lambda L:int((L+XF)*SR)
def marsh(): L=32; n=N(L); x=windy(n,'ma',230,.14,.05)*.40+rms(reeds(n,'re'))*.24+rms(laps(n,'la',1.1))*.12+insects(n,'mi')*.05+far_murmur(n,'sea',110,420)*.35; loop('marsh',reverb(x,'sky',.12),L,play=-37)
def town():
    L=32; n=N(L); r=rng('town'); x=far_murmur(n,'tw',170,900)*.5+windy(n,'tn',300,.12,.05)*.20+rms(laps(n,'cl',.7,430))*.10; it=[]
    for i in range(9):   # plates and voices behind a window, a door
        k=int(.5*SR); t=T(k); f=r.uniform(1800,4200); it.append((sum(np.sin(2*np.pi*f*m*t)*np.exp(-t/.05/m)*g for m,g in ((1,1),(1.52,.6),(2.31,.4))).astype(np.float32)*.05,r.uniform(0,L+1),r.uniform(.3,1),r.uniform(-.7,.7)))
    for i in range(26):
        k=int(r.uniform(.25,.7)*SR); t=T(k); f=r.uniform(105,210)*(1+.12*np.sin(2*np.pi*r.uniform(1,2.5)*t+r.uniform(0,6))); v=osc(f,table(24,1.1,1,4))*np.abs(np.sin(2*np.pi*r.uniform(1.8,3)*t))**.7*smooth(t/.05)*smooth((k/SR-t)/.08); v=eq(v,lambda q:(bump(q,r.uniform(400,700),2,1)+.5*bump(q,r.uniform(1100,1700),2,1))*lp(q,900,1)); it.append((v*.10,r.uniform(0,L+1),r.uniform(.3,1),r.uniform(-.4,.6)))
    y=place(it,L+XF)[:,:n]; hum=sum(np.sin(2*np.pi*50*m*T(n)+m)*g for m,g in ((2,1),(4,.4),(6,.25),(12,.06)))*.022; loop('town',reverb(x+eq(y,lambda f:lp(f,2600,1))*1.4+st(hum.astype(np.float32)),'sky',.25),L,play=-38)
def coast(): L=34; n=N(L); x=rms(surf(n,'co'))*.62+windy(n,'cw',420,.22,.35)*.34+far_murmur(n,'cs',70,260)*.35; loop('coast',reverb(x,'sky',.10),L,play=-33)
def city():
    L=32; n=N(L); r=rng('city'); t=T(n); x=far_murmur(n,'ct',95,520)*.75+rms(noise(n,'cth',lambda f:bump(f,620,.5,1)*lp(f,2400,1),2))*.20*(.6+.4*slowrand(n,'cta',.2)); o=np.zeros((2,n),np.float32)
    for i in range(9):   # cars over the wet bridge
        d=r.uniform(4,8); k=int(d*SR); s=T(k); a=np.exp(-((s-d*.5)/(d*.17))**2); y=panned((rms(noise(k,('car',i),lambda f:bump(f,900,.7,1)*lp(f,3800,1)))*a*.8+rms(noise(k,('cae',i),lambda f:bump(f,120,1,1)))*a*.5),travel(k,-.9,.9)*r.choice([-1,1])); j=int(r.uniform(-3,L)*SR); q=max(0,-j); e=min(k,n-j); o[:,j+q:j+e]+=y[:,q:e]*r.uniform(.3,1)
    hum=sum(np.sin(2*np.pi*hz(m)*t+m)*g*(.6+.4*slowrand(n,('ch',m),.15)) for m,g in ((38,.5),(45,.35),(50,.25),(57,.1)))*.05; loop('city',reverb(x+o*.30+st(hum.astype(np.float32))+rms(laps(n,'cl2',.8,380))*.08,'vast',.18),L,play=-36)
def crossing(): L=36; n=N(L); x=rms(surf(n,'cr',11.,150,1700,.35))*.55+windy(n,'crw',330,.15,.25)*.34+far_murmur(n,'crs',55,200)*.55+rms(laps(n,'crl',1.6,360))*.12; loop('crossing',reverb(x,'vast',.10),L,play=-34)
def wind(): L=24; n=N(L); loop('wind',windy(n,'wi',360,.3,.35),L,play=-33,q=.3)
def storm():
    L=26; n=N(L); r=rng('storm'); x=windy(n,'sto',300,.5,.9)*.6+far_murmur(n,'srm',60,220)*.8; g=slowrand(n,'sg',.35)**2; x+=rms(noise(n,'sn',lambda f:bump(f,1100,.6,1)*lp(f,5000,1),2))*g*.5; loop('storm',x,L,play=-26)
def rain():
    L=18; n=N(L); r=rng('rain'); m=int(L*1500); G=[]
    for i in range(48): k=int(.035*SR); t=T(k); f=r.uniform(1500,7000); x=np.sin(2*np.pi*f*t*(1+t*r.uniform(0,6)))*np.exp(-t/r.uniform(.001,.005))+noise(k,('rd',i),lambda q:bump(q,f,1,1))*np.exp(-t/.002)*2; G.append(x/np.sqrt((x**2).sum()))
    x=scatter(n,pad(G),r.uniform(0,L+XF,m),r.integers(0,48,m),r.pareto(2.2,m).clip(0,6),r.uniform(-.95,.95,m),r.uniform(.7,1.3,m)); bed=rms(noise(n,'rb',lambda f:hp(f,900,1)*lp(f,8000,1),2))*(.7+.3*slowrand(n,'rs',.4)); loop('rain',rms(x)*.6+bed*.5,L,play=-31)
def train():
    L=14; n=N(L); t=T(n); r=rng('train'); x=rms(noise(n,'tr',lambda f:bump(f,75,.8,1)*lp(f,500,1),2))*.9+rms(noise(n,'tr2',lambda f:bump(f,700,.7,1),2))*.18; it=[]
    def clack(k): q=int(.16*SR); s=T(q); return (np.sin(2*np.pi*190*s)*np.exp(-s/.02)+reso(noise(q,('ck',k))*np.exp(-s/.01),[640,1130,1900],[6,8,8],[1,.8,.5])*1.2).astype(np.float32)
    b=.0
    while b<L+XF:
        for d,g in ((0,1),(.105,.8),(.40,.55),(.505,.45)): it.append((clack(int(b*10)%7),b+d,g*r.uniform(.8,1.1),r.uniform(-.15,.15)))
        b+=1.0
    y=place(it,L+XF)[:,:n]; loop('train',reverb(x*.5+y*.8,'sky',.25),L,play=-26,bus='fx')

# ---------------------------------------------------------------- far-off things
def thunder():
    def th(k,near):
        r=rng('th',k,near); L=5.5 if near else 7.; n=int(L*SR); t=T(n); o=np.zeros((2,n),np.float32)
        if near: c=hiss(n,('tc',k),300,9000,1,2)*np.exp(-t/.07)*smooth(t/.002)*1.6; im=np.zeros(n,np.float32); q=r.uniform(0,.5,90); np.add.at(im,(q*SR).astype(int),r.exponential(1,90)*np.exp(-q/.16)*r.choice([-1,1],90)); o+=c+st(eq(im,lambda f:bump(f,900,.5,1)*lp(f,5000,1)))*5
        for i in range(7 if near else 9): t0=r.uniform(0,1.2 if near else 3.2)*(i>0); a=smooth((t-t0)/r.uniform(.03,.25))*np.exp(-np.maximum(t-t0,0)/r.uniform(.4,1.5)); fc=r.uniform(50,130) if near else r.uniform(38,80); o+=rms(noise(n,('tr',k,i),lambda f:bump(f,fc,.7,1)*lp(f,420 if near else 230,2),2))*a*r.uniform(.3,1)*(1 if i==0 else .6)*(.55+.45*slowrand(n,('ta',k,i),6))
        return reverb(np.pad(np.tanh(o*.5)*smooth((L-t)/2),((0,0),(0,int(2*SR)))),'vast',.35)
    fx('thunder_near',[th(k,True) for k in range(2)],play=-14,spread=80,gap=1,rank=4,stereo=True,out=1,q=.35); fx('thunder_far',[th(k,False) for k in range(3)],play=-22,spread=100,gap=1,rank=2,stereo=True,out=1.5,q=.3)
def horns():
    def horn(fs,L,key,at=.18): n=int(L*SR); t=T(n); o=sum(osc(np.full(n,f)*(1-.012*np.exp(-t/.12)),table(40,.9,1,i),i*.3)*g for i,(f,g) in enumerate(fs)); return eq(o*smooth(t/at)*smooth((L-t)/.35)*(1-.06*slowrand(n,key,5)),lambda f:lp(f,900,1)*(1+bump(f,330,1.5,1.2)))
    fx('horn_ship',[far(place([(horn(((73.4+k*6,1),(110.+k*9,.7),(147,.2)),3.0,('hs',k)),0,1,0)]),.35,.7,'vast') for k in range(2)],play=-23,spread=10,gap=8,rank=2,stereo=True,out=1.2,q=.35)
    fx('horn_far',[far(place([(horn(((f,1),(f*1.26,.9)),d,('hf',k),.02),0,1,0)]+([(horn(((f,1),(f*1.26,.9)),.2,('hf',k),.02),d+.12,1,0)] if k else [])),.8,.9,'vast') for k,(f,d) in enumerate(((370,.5),(415,.22),(330,.9)))],play=-38,spread=80,gap=6,rank=0,stereo=True,out=.8,q=.28)
    def siren(k): L=6.; n=int(L*SR); t=T(n); f=np.where((t/.62)%2<1,466,622.); f=signal.lfilter([.004],[1,-.996],f-466)+466; return osc(f*(1-.03*t/L),table(24,.8))*np.sin(np.pi*t/L)**1.5
    fx('siren_far',far(siren(0),.88,1.2,'vast'),play=-40,spread=30,gap=20,rank=0,stereo=True,out=1.5,q=.25)
def small(only=None):
    r=rng('small'); 
    def shutter(k):
        L=2.3; it=[]; t0=0; i=0
        while t0<1.7: q=int(.07*SR); s=T(q); it.append((reso(noise(q,('sh',k,i))*np.exp(-s/.006),[820,1350,2300,3600],[7,9,9,9],[1,.9,.6,.4]).astype(np.float32),t0,(.5+.5*rng('s',k,i).random())*(.6+.4*t0/1.7),0)); t0+=.052*(1-.35*t0/1.7)*rng('s2',k,i).uniform(.8,1.2); i+=1
        q=int(.4*SR); s=T(q); it.append((np.sin(2*np.pi*88*s).astype(np.float32)*np.exp(-s/.07)*2.5+reso(noise(q,('sb',k))*np.exp(-s/.02),[420,980,1700],[5,6,6],[1,.8,.5]).astype(np.float32)*2,t0+.03,1,0)); return place(it,ch=1)
    fx('shutter',[far(shutter(k),.66,.6) for k in range(2)],play=-36,spread=60,gap=8,rank=0,stereo=True,out=.4,q=.3)
    def bark(k,i): L=.20; n=int(L*SR); t=T(n); f=(330+190*np.sin(np.pi*(t/L)**.6))*(1+.04*rng('b',k,i).normal()); x=osc(f,table(40,.6,1,2))+noise(n,('bk',k,i),lambda q:bump(q,1200,1,1))*2.5; return eq(x*smooth(t/.012)*np.exp(-t/.06),lambda q:bump(q,650,2,1)+.8*bump(q,1300,2.5,1)+.3*bump(q,2600,2,1))
    fx('dog',[far(place([(bark(k,i),a,g,0) for i,(a,g) in enumerate(((0,1),(.34,.8),(1.15,1),(1.46,.7))[:2+k%3])],ch=1),.7,.8) for k in range(4)],play=-36,spread=70,gap=6,rank=0,stereo=True,out=.4,q=.3)
    def tf(k): L=8.; n=int(L*SR); t=T(n); a=np.sin(np.pi*t/L)**1.6; x=rms(noise(n,('tf',k),lambda f:bump(f,110,.7,1)*lp(f,600,1)))*a*.6; q=int(.1*SR); s=T(q); c=(reso(noise(q,'tfc')*np.exp(-s/.012),[420,760],[5,6],[1,.8])).astype(np.float32); it=[(c,b*.86+d,.22*np.sin(np.pi*min(1,(b*.86+d)/L))**1.5,0) for b in range(9) for d in (0,.13)]; h=np.zeros(n,np.float32); m=int(1.0*SR); u=T(m); hh=sum(osc(np.full(m,f)*(1-.004*u),table(20,1.1,1,i)) for i,f in enumerate((311,370,466)))*smooth(u/.06)*smooth((1.-u)/.2); h[int(1.2*SR):int(1.2*SR)+m]+=hh*.35; h[int(2.5*SR):int(2.5*SR)+m//2]+=hh[-(m//2):]*.3*smooth(u[:m//2]/.05); return x+place(it,L)[:, :n].mean(0)*1.5+h
    fx('train_far',[far(tf(k),.78,.9,'vast') for k in range(2)],play=-37,spread=40,gap=12,rank=0,stereo=True,out=1.5,q=.28)
    def steps(k): return place([(eq((np.sin(2*np.pi*150*T(3000))*np.exp(-T(3000)/.012)+noise(3000,('st',k,i),lambda f:bump(f,2100,1.2,1))*np.exp(-T(3000)/.007)*2.4).astype(np.float32),lambda f:lp(f,6000,1)),i*.52+rng('stt',k,i).uniform(-.015,.015),np.sin(np.pi*(i+1)/10)*(1 if i%2 else .85),0) for i in range(9)],ch=1)
    fx('steps',[far(steps(k),.55,.6) for k in range(2)],play=-42,spread=60,gap=10,rank=0,stereo=True,out=.4,q=.28)
    def creak(k): L=1.5; n=int(L*SR); t=T(n); f=curve(n,[(0,26),(.5,48),(1.0,31),(L,22)])*(1+.1*slowrand(n,('cr',k),7)); ph=np.cumsum(f)/SR; im=np.diff(np.floor(ph),prepend=0).astype(np.float32); return reso(im*(.5+.5*slowrand(n,('ci',k),11)),[310+30*k,620,1080,1750],[14,16,16,14],[1,.8,.6,.3]).astype(np.float32)*smooth(t/.1)*smooth((L-t)/.3)
    fx('creak',[far(creak(k),.45,.45) for k in range(3)],play=-39,spread=90,gap=8,rank=0,stereo=True,out=.4,q=.3)
    def plop(k): n=int(.3*SR); t=T(n); f=420*(1+.25*k)*(1+1.6*np.minimum(t/.07,1)**1.3); return place([((np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.004,.028)).astype(np.float32),0,1,0),(noise(n,('pl',k),lambda q:bump(q,1500,.9,1))*env(t,.004,.02)*1.2,0,1,0)],ch=1)
    fx('plop',[far(plop(k),.4,.6) for k in range(4)],play=-38,spread=150,gap=3,rank=0,stereo=True,out=.3,q=.3)
    def breaker(k): L=6.; n=int(L*SR); t=T(n); a=smooth(t/1.4)**2*np.exp(-np.maximum(t-1.4,0)/1.1); return panned(rms(noise(n,('bk2',k),lambda f:bump(f,210,.6,1)*lp(f,900,1)))*a+rms(noise(n,('bk3',k),lambda f:hp(f,350,1)*lp(f,4200,1)))*smooth((t-1.1)/.35)*np.exp(-np.maximum(t-1.45,0)/.9)*.7,travel(n,-.7,.6)*(-1)**k)
    fx('breaker',[breaker(k)*smooth((6-T(int(6*SR)))/1.5) for k in range(3)],play=-31,spread=120,gap=4,rank=0,stereo=True,out=1,q=.3)
JOBS=dict(marsh=marsh,town=town,coast=coast,city=city,crossing=crossing,wind=wind,storm=storm,rain=rain,train=train,thunder=thunder,horns=horns,small=small)
if __name__=='__main__': run(JOBS,sys.argv[1:])
