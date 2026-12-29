"""What happens in the sky and on the page: the black wave, the falcon's dive, arches, warm air, lamps, bells, paper and pencil."""
import sys
from fxlib import *
from fx_wings import flock, flap, bank, tilt

def travel(n,a,b,p=1.): u=np.linspace(0,1,n)**p; return a+(b-a)*smooth(u)
def panned(x,p):
    a=(np.clip(p,-1,1)+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)]).astype(np.float32)*1.3
def hiss(n,key,lo,hi,o=1,ch=1): return noise(n,key,lambda f:hp(f,lo,o)*lp(f,hi,o),ch)

# ---------------------------------------------------------------- the black wave
def wave(side,k):
    """A deep soft whump, and then the hush of it going away through ten thousand wings."""
    L=2.7; n=int(L*SR); t=T(n); r=rng('wave',k); f=30+34*np.exp(-t/.09); ph=2*np.pi*np.cumsum(f)/SR; w=np.sin(ph)*smooth(t/.018)*np.exp(-t/.33)+.35*np.sin(ph*2.02+.4)*smooth(t/.012)*np.exp(-t/.16); w+=noise(n,('ww',k),lambda q:lp(q,190,2)*hp(q,35,1))*smooth(t/.02)*np.exp(-t/.17)*2.2
    puff=noise(n,('wp',k),lambda q:bump(q,420,.8,1)*lp(q,1500,1))*smooth(t/.03)*np.exp(-t/.13)*.8
    x,_=flock(L,900,('wv',k),.9,13,gl=.05,cl=3,sway=.1,dull=(.1,.4,.6)); x=x/np.sqrt((x**2).mean()); sh=smooth((t-.07)/.20)*np.exp(-np.maximum(t-.30,0)/.46); p=travel(n,-.85,.95,.7)*side; h=panned(mono(x)*1.4,p)*sh*.20; br=panned(hiss(n,('wb',k),500,3800),p)*sh*.10
    y=st((w*.62+puff*.35).astype(np.float32))+h+br; return reverb(np.pad(y,((0,0),(0,int(1.6*SR)))),'sky',.16)
def waves(): fx('wave_r',[wave(1,k) for k in range(2)],play=-14,spread=60,gap=.35,rank=4,stereo=True,out=.3); fx('wave_l',[wave(-1,k) for k in range(2)],play=-14,spread=60,gap=.35,rank=4,stereo=True,out=.3)

# ---------------------------------------------------------------- his dive
def breath():
    ys=[]
    for k in range(2):
        L=1.6; n=int(L*SR); t=T(n); u=t/L; x=sweepbp(noise(n,('br',k)),380+1500*u**2.2,1.6)*u**1.7*smooth((L-t)/.05); hum=np.sin(2*np.pi*np.cumsum(98+20*u**2)/SR)*u**1.5*smooth((L-t)/.06)*(.75+.25*np.sin(2*np.pi*np.cumsum(5+9*u)/SR)); edge=hiss(n,('be',k),3500,9000)*u**4*smooth((L-t)/.03); ys.append(reverb(np.pad(st((x*1.0+hum*.10*1.2+edge*.05).astype(np.float32)),((0,0),(0,int(.5*SR)))),'sky',.12))
    fx('breath',ys,play=-25,spread=20,gap=1,rank=3,stereo=True)
def stoop():
    ys=[]
    for k in range(3):
        L=1.25; n=int(L*SR); t=T(n); u=t/L; f=2600*np.exp(-((t-.30)/.55)**2*.4)*(1-.45*smooth((t-.45)/.5)); x=sweepbp(noise(n,('st',k)),f,1.1)+.5*sweepbp(noise(n,('st2',k)),f*.45,1.4); a=smooth(t/.42)**2*np.exp(-np.maximum(t-.5,0)/.20); flut=1-.45*(.5+.5*np.sin(2*np.pi*np.cumsum(46-18*u)/SR))**2; sing=np.sin(2*np.pi*np.cumsum(f*.52)/SR)*a**2*.05; ys.append(reverb(np.pad(st(((x*flut+sing)*a).astype(np.float32)),((0,0),(0,int(.6*SR)))),'sky',.12))
    fx('stoop',ys,play=-19,spread=60,gap=.6,rank=4,stereo=True)
def miss():
    ys=[]
    for k in range(3):
        L=1.1; n=int(L*SR); t=T(n); s=(-1)**k; c=.16; a=np.exp(-np.abs(t-c)/np.where(t<c,.045,.13)); f=np.where(t<c,1900,1900-1050*smooth((t-c)/.22)); x=sweepbp(noise(n,('ms',k)),f,.9); G=bank(('mb',k),12,.9,1.,(0,)); r=rng('mg',k); m=70; tear=scatter(n,G,np.sort(r.normal(c+.05,.07,m).clip(.01,1)),r.integers(0,12,m),r.uniform(.4,1,m),np.zeros(m),r.uniform(1.1,1.8,m)); th=np.sin(2*np.pi*np.cumsum(46+60*np.exp(-t/.05))/SR)*smooth((t-c+.03)/.02)*np.exp(-np.maximum(t-c,0)/.14)
        y=panned(x*a*1.0,travel(n,-.9*s,.9*s,.6))+tear*.55*smooth(t/.05)+st((th*.42).astype(np.float32)); ys.append(reverb(np.pad(y,((0,0),(0,int(.9*SR)))),'sky',.18))
    fx('miss',ys,play=-16,spread=50,gap=.4,rank=4,stereo=True)
def perfect():
    """The whole sky lets its breath out."""
    L=2.6; n=int(L*SR); t=T(n); x=np.zeros((2,n),np.float32)
    for i in range(5): f=2000*2**(i*.31); w=hiss(n,('pf',i),f*.8,f*1.25,2,2); x+=w/np.sqrt((w**2).mean())*np.exp(-((t-.25-.16*i)/(.20+.05*i))**2)*(.09-.010*i)
    x+=hiss(n,'pfl',300,1800,1,2)*smooth(t/.25)*np.exp(-t/.6)*.35; fx('perfect',reverb(np.pad(x,((0,0),(0,int(1.6*SR)))),'sky',.4),play=-24,spread=10,gap=1,rank=3,stereo=True,out=.3)

# ---------------------------------------------------------------- tuned things. Recorded at a few notes; the game picks the nearest and bends it to the chord.
def glass():
    for m in (62,66,70,74,78,82,86,90,94,98):
        x=mallet(m,.62,'glass',L=3.4)[:,:]; c=mallet(m,.45,'celesta')*.55; y=x.copy(); k=min(c.shape[1],y.shape[1]); y[:,:k]+=c[:,:k]; y=y*smooth(T(y.shape[1])/.004); fx('glass_%d'%m,reverb(np.pad(y,((0,0),(0,int(.8*SR)))),'hall',.30),play=-27-(m-62)*.05,spread=3,gap=.02,rank=2,stereo=True,q=.35,out=.5)
def arch():
    """The arch answers: a bowed, breathy ring, like a finger on a glass the size of a bridge."""
    for m in (50,55,60,65,70,75):
        L=2.6; n=int(L*SR); t=T(n); f=hz(m); x=noise(n,('ar',m)); y=reso(x,[f,2*f*1.001,3*f*.999,4*f,5.02*f],[90,110,120,130,140],[1,.7,.42,.3,.2]); y/=np.sqrt((y**2).mean()); s=sum(g*np.sin(2*np.pi*f*k*t*(1+d)+k) for k,g,d in ((1,.8,0),(1,.8,.0011),(2,.35,.0004),(3,.16,-.0007),(4,.08,0))); y=(y*.35+s*.8)*smooth(t/.16)*np.exp(-np.maximum(t-.16,0)/.62); fx('arch_%d'%m,reverb(np.pad(st(y.astype(np.float32)),((0,0),(0,int(1.4*SR)))),'hall',.5),play=-26,spread=3,gap=.02,rank=2,stereo=True,q=.33,out=.4)
def thread():
    ys=[]
    for k in range(3):
        L=1.5; n=int(L*SR); t=T(n); s=(-1)**k; c=.34; a=np.exp(-np.abs(t-c)/np.where(t<c,.12,.26)); f=700+2300*np.exp(-((t-c)/.17)**2); x=sweepbp(noise(n,('th',k)),f,1.0)+.6*sweepbp(noise(n,('th2',k)),f*.4,1.3); w,_=flock(L,300,('thf',k),.95,13,gl=.03,cl=3,sway=.1,dull=(0,.3)); w/=np.sqrt((w**2).mean()); y=panned(x*a,travel(n,-.8*s,.8*s))*1.1+w*a*.22; ys.append(reverb(np.pad(y,((0,0),(0,int(1.*SR)))),'hall',.20))
    fx('thread',ys,play=-19,spread=60,gap=.4,rank=3,stereo=True)
def lift():
    L=2.4; n=int(L*SR); t=T(n); u=t/L; x=sweepbp(noise(n,'li'),280+1500*u**1.5,1.3)*np.sin(np.pi*u**.8)**1.4; w,_=flock(L,260,'lif',.8,12,gl=.05,cl=4,sway=.2,dull=(.1,.4)); w/=np.sqrt((w**2).mean()); y=st(x.astype(np.float32))+w*.18*smooth(t/.6)*smooth((L-t)/1.2); fx('lift',reverb(np.pad(y,((0,0),(0,int(1.2*SR)))),'sky',.25),play=-22,spread=30,gap=1,rank=3,stereo=True,out=.3)
def spiral():
    """Warm air going round. The game raises it as it charges."""
    L=8.; X=2.; n=int((L+X)*SR); t=T(n); o=np.zeros((2,n),np.float32)
    for i,(m,g) in enumerate(((50,.5),(57,.8),(62,.6),(69,.35),(74,.18))): a=.5+.5*np.sin(2*np.pi*(.5*t+i/5.)); x=osc(np.full(n,hz(m))*(1+.0015*np.sin(2*np.pi*.7*t+i)),table(12,1.8,.5,i),i*.2)*(.35+.65*a**1.5)*g; o+=panned(x,.8*np.sin(2*np.pi*(.25*t+i/5.)))
    w=hiss(n,'spw',350,2600); w/=np.sqrt((w**2).mean()); o=o*.22+panned(w*(.45+.55*np.sin(2*np.pi*.5*t)**2),.8*np.sin(2*np.pi*.25*t))*.26; loop('spiral',reverb(o,'sky',.3),L,play=-31,bus='fx')
def shape():
    ys=[]
    for k in range(4):
        L=1.1; n=int(L*SR); t=T(n); w,_=flock(L,140,('sh',k),.8,13,gl=.03,cl=2,sway=.1,dull=(0,.3)); w/=np.sqrt((w**2).mean()); x=sweepbp(noise(n,('shn',k)),600+900*np.sin(np.pi*t/L)**2,1.2); a=np.sin(np.pi*(t/L)**.6)**2; ys.append(reverb(np.pad((w*.3+st(x))*a,((0,0),(0,int(.6*SR)))),'sky',.15))
    fx('shape',ys,play=-25,spread=70,gap=.5,rank=1,stereo=True)
def gust():
    ys=[]
    for k in range(2): L=2.4; n=int(L*SR); t=T(n); x=sweepbp(noise(n,('gu',k)),380+700*np.sin(np.pi*(t/L)**.7)**2,1.0)+.4*sweepbp(noise(n,('gu2',k)),900+900*np.sin(np.pi*(t/L)**.7)**2,3.); ys.append(panned(x*np.sin(np.pi*(t/L)**.7)**2,travel(n,-.7,.7)*(-1)**k))
    fx('gust',ys,play=-22,spread=80,gap=.8,rank=1,stereo=True)
def murmur():
    """A little beauty, put in the pocket."""
    ys=[]
    for k in range(4): L=.9; n=int(L*SR); t=T(n); w=hiss(n,('mu',k),2500,7000)*np.exp(-((t-.13)/.09)**2)*.10; r=rng('mu',k); s=sum(np.sin(2*np.pi*hz(m)*t+m)*np.exp(-t/.16)*smooth((t-.03*i)/.01)*.10 for i,m in enumerate((86,93))); ys.append(reverb(np.pad(st((w*3+s).astype(np.float32)),((0,0),(0,int(.8*SR)))),'hall',.35))
    fx('murmur',ys,play=-37,spread=40,gap=.35,rank=0,stereo=True)
def lamp():
    """A switch, and the light sighing out of the wire."""
    ys=[]
    for k in range(3):
        L=1.0; n=int(L*SR); t=T(n); r=rng('lm',k); ck=np.zeros(n,np.float32)
        for at,g in ((.004,1),(.032,.55)): i=int(at*SR); q=n-i; s=T(q); ck[i:]+=g*(np.sin(2*np.pi*r.uniform(1900,2400)*s)*np.exp(-s/.004)+.8*np.sin(2*np.pi*r.uniform(700,900)*s)*np.exp(-s/.009)+noise(q,('lk',k,at),lambda f:bump(f,3200,1,1))*np.exp(-s/.002)*2)
        f=900*np.exp(-t/.5)+220; sg=sweepbp(noise(n,('ls',k)),f,1.6)*smooth((t-.03)/.09)*np.exp(-t/.26); hum=sum(np.sin(2*np.pi*100*m*(1-.25*smooth(t/.6))*t)*g for m,g in ((1,1),(2,.5),(3,.35),(5,.15)))*np.exp(-t/.13)*.18; ys.append(reverb(np.pad(st((ck*.30+sg*1.1+hum).astype(np.float32)),((0,0),(0,int(.6*SR)))),'sky',.13))
    fx('lamp',ys,play=-22,spread=50,gap=.12,rank=2,stereo=True)
def bells():
    def ring(m,L,part=((.5,.5,1),(1,.85,.8),(1.19,.6,.65),(1.5,.3,.5),(2,.75,.42),(2.51,.25,.3),(3.0,.2,.25),(4.1,.14,.16),(5.3,.08,.1)),T0=3.2,strike=1.,key=0):
        n=int(L*SR); t=T(n); o=np.zeros(n,np.float32); r=rng('bell',m,key)
        for f,g,d in part:
            for c in (-1,1): o+=(.5*g*np.sin(2*np.pi*hz(m)*f*(1+c*r.uniform(.0002,.0011))*t+r.uniform(0,6))*np.exp(-t/(T0*d))).astype(np.float32)
        o+=noise(n,('bs',m,key),lambda q:bump(q,hz(m)*6,1,1)*lp(q,7000,1))*np.exp(-t/.02)*strike; return o*smooth(t/.0015)*smooth((L-t)/.4)
    fx('bell_town',[far(place([(ring(55,6.5,key=k),0,1,0),(ring(55,6,key=k+5),1.9,.55,0)],ch=1),.12,.35,'vast') for k in range(2)],play=-19,spread=4,gap=2,rank=3,stereo=True,out=.8,q=.35)
    hb=((1,1,1),(2.02,.5,.6),(2.9,.4,.4),(4.3,.25,.25),(5.9,.12,.15)); fx('bell_marsh',[far(place([(ring(69+k,3.4,hb,1.1,.6,k),0,1,-.1),(ring(69+k,3.,hb,1.1,.5,k+3),.52,.5,.1)]),.15,.3) for k in range(2)],play=-22,spread=10,gap=2,rank=2,stereo=True,out=.5,q=.35)
    fx('bell_coast',[far(place([(ring(62,4.2,hb,1.5,.9,k),0,1,0),(ring(62,4.2,hb,1.5,.7,k+1),1.35,.7,.1),(ring(62,4.2,hb,1.5,.7,k+2),1.72,.4,-.1)]),.2,.4,'vast') for k in range(2)],play=-22,spread=10,gap=2,rank=2,stereo=True,out=.5,q=.35)
    fx('bell_city',far(place([(ring(m,5,key=9),i*.62,.9,(-.3,.3,0,.2)[i]) for i,m in enumerate((67,63,65,58))]),.18,.4,'vast'),play=-21,spread=4,gap=3,rank=3,stereo=True,out=.8,q=.35)
    fx('bell_ship',[far(place([(ring(74,3.6,hb,1.3,1.,k),0,1,0),(ring(74,3.6,hb,1.3,1.,k+4),.30,.85,0)]),.1,.3) for k in range(2)],play=-21,spread=8,gap=2,rank=3,stereo=True,out=.5,q=.35)
    fx('bell_far',[far(place([(ring(60,6,key=20+i),i*2.3,.9,0) for i in range(3+k)],ch=1),.82,1.1,'vast') for k in range(2)],play=-36,spread=4,gap=10,rank=0,stereo=True,out=1,q=.25)
    fx('buoy',[far(place([(ring(58,3.6,hb,1.2,.5,k),0,.9,0),(ring(58,3.6,hb,1.2,.5,k+1),.95+.2*k,.5,0),(ring(58,3.6,hb,1.2,.5,k+2),2.6-.2*k,.75,0)],ch=1),.72,.8) for k in range(3)],play=-37,spread=25,gap=6,rank=0,stereo=True,out=.8,q=.25)
def harp(ns,step,L=4.,vel=.6,bus='hall',wet=.35,rev=False):
    n=int(L*SR); o=np.zeros((2,n),np.float32)
    for i,m in enumerate(ns): x=pluck(m,vel*(.8+.2*i/len(ns)),2.5,1.1,.8,pan=-.4+.8*i/max(1,len(ns)-1)); a=int(i*step*SR); k=min(x.shape[1],n-a); o[:,a:a+k]+=x[:,:k]
    return reverb(o,bus,wet)
def big():
    """Untuned parts of the big moments: the game adds the notes of the chord on top."""
    L=4.5; n=int(L*SR); t=T(n); w,_=flock(L,1500,'won',.9,12,gl=.05,cl=8,sway=.4,dull=(.1,.4,.6)); w/=np.sqrt((w**2).mean()); a=smooth(t/1.1)*np.exp(-np.maximum(t-1.3,0)/1.1); sub=np.sin(2*np.pi*np.cumsum(41+22*np.exp(-np.maximum(t-1.05,0)/.12)*(t>1.05))/SR)*smooth((t-1.05)/.03)*np.exp(-np.maximum(t-1.05,0)/.8); air=hiss(n,'wona',1500,8000,1,2)*np.exp(-((t-1.25)/.5)**2)*.35
    fx('wonder',reverb(np.pad(w*a*.22+st((sub*.40).astype(np.float32))+air,((0,0),(0,int(2*SR)))),'vast',.35),play=-16,spread=0,gap=3,rank=5,stereo=True,out=.8)
    L=1.6; n=int(L*SR); t=T(n); w,_=flock(L,160,'mil',.8,12,gl=.05,cl=4,sway=.2,dull=(0,.3)); w/=np.sqrt((w**2).mean()); s=sum(place([(pencil_(k,.14,.8),.12*k,.8,-.1+.05*k) for k in range(5)],L)[:,:n]*g for g in (1,)); fx('milestone',reverb(np.pad(w*.14*env(t,.25,.4)+s*.30,((0,0),(0,int(.8*SR)))),'felt',.15),play=-25,spread=0,gap=1,rank=4,stereo=True)
    fx('homeward',[reverb(np.pad(place([(mallet(m,.6,'bell',L=4.)*.5,i*.42,1,(-.2,.2,0)[i])for i,m in enumerate((69,74,66+k*0))]),((0,0),(0,SR))),'vast',.5) for k in range(1)],play=-29,spread=0,gap=3,rank=2,stereo=True,out=.8,q=.35)
    L=6.; n=int(L*SR); t=T(n); w,_=flock(L,2200,'mig',.8,11,gl=.1,cl=10,sway=.6,dull=(.05,.35,.6,.8)); w/=np.sqrt((w**2).mean()); p=travel(n,-.7,.9); y=np.stack([w[0]*np.cos((p+1)*np.pi/4),w[1]*np.sin((p+1)*np.pi/4)])*1.3*smooth(t/1.2)*smooth((L-t)/3.2); y+=hiss(n,'migw',200,1200,1,2)*np.sin(np.pi*t/L)**2*.35; fx('migrate',reverb(np.pad(y*.3,((0,0),(0,int(1.5*SR)))),'sky',.3),play=-20,spread=0,gap=3,rank=4,stereo=True,out=.8,q=.35)

# ---------------------------------------------------------------- the notebook
def pencil_(k,L=.12,hard=.6,back=False):
    """Graphite on toothy paper: noise that sticks and slips."""
    r=rng('pc',k,L); n=int(L*SR); t=T(n); u=t/L; v=np.sin(np.pi*u**.75)**.7; x=noise(n,('pn',k),lambda f:bump(f,3300,.8,1)+.5*bump(f,1500,1,1)+.35*bump(f,6800,1,1)); grain=np.clip(noise(n,('pg',k),lambda f:lp(f,420,1)*hp(f,60,1))*9,-1,1)*.5+.6; body=noise(n,('pb',k),lambda f:bump(f,310,2,1))*.8; o=(x*grain*(.4+.6*hard)+body*.4)*v; o[:int(.006*SR)]+=np.sin(2*np.pi*240*t[:int(.006*SR)])*np.exp(-t[:int(.006*SR)]/.002)*.12; return o.astype(np.float32)
def paper(k,L,lo=700,hi=6000,crk=60):
    r=rng('pa',k); n=int(L*SR); t=T(n); u=t/L; x=noise(n,('pp',k),lambda f:hp(f,lo,1)*lp(f,hi,1)*(1+.8*bump(f,2100,2,1))); a=np.sin(np.pi*u**.7)**1.5*(.5+.5*slowrand(n,('ps',k),22)); im=np.zeros(n,np.float32); m=crk; np.add.at(im,(np.clip(r.beta(2,2.6,m),0,.98)*n).astype(int),r.exponential(1,m)*r.choice([-1,1],m)); c=eq(im,lambda f:bump(f,2600,.9,1)+.6*bump(f,900,1.4,1))*2.2; return (x*a*1.2+c*np.sin(np.pi*u)**.6*.5).astype(np.float32)
def ui():
    o=lambda x,w=.06:reverb(np.pad(st(x),((0,0),(0,int(.35*SR)))),'felt',w)
    def tap(k): n=int(.09*SR); t=T(n); r=rng('tp',k); return (np.sin(2*np.pi*r.uniform(900,1100)*t)*np.exp(-t/.006)*.5+np.sin(2*np.pi*r.uniform(230,280)*t)*np.exp(-t/.016)+noise(n,('tpn',k),lambda f:bump(f,2800,1,1))*np.exp(-t/.004)*1.2).astype(np.float32)*smooth(t/.0006)
    fx('tap',[o(tap(k)) for k in range(4)],play=-31,spread=50,gap=.04,rank=3); fx('nudge',[o(tap(k+9)[:int(.05*SR)]*.6) for k in range(3)],play=-37,spread=60,gap=.03,rank=2)
    def no(k): n=int(.26*SR); t=T(n); f=lambda a:np.sin(2*np.pi*(150-26*smooth(t/.12))*t)*np.exp(-t/.05); y=place([(f(0).astype(np.float32),0,1,0),(f(0).astype(np.float32)*.7,.11,1,0),(paper(k+70,.2,500,2600,12)*.4,.0,1,0)],ch=1); return y
    fx('no',[o(no(k)) for k in range(2)],play=-28,spread=30,gap=.12,rank=3)
    fx('pencil',[o(place([(pencil_(k*9+i,rng('pq',k,i).uniform(.05,.13),.5),i*.105+rng('pq2',k,i).uniform(0,.03),rng('pq3',k,i).uniform(.5,1),0) for i in range(5+k%3)],ch=1)) for k in range(4)],play=-35,spread=60,gap=.4,rank=1)
    fx('stroke',[o(pencil_(k+100,.13,.8)) for k in range(5)],play=-32,spread=70,gap=.1,rank=1); fx('stroke_across',[o(pencil_(k+200,.27,1.)) for k in range(2)],play=-31,spread=50,gap=.1,rank=1)
    fx('page_open',[o(paper(k,.42,600,7000,70)) for k in range(2)],play=-29,spread=40,gap=.1,rank=3); fx('page_close',[o(place([(paper(k+4,.26,500,4500,40),0,1,0),(tap(30+k)*.5,.2,1,0)],ch=1)) for k in range(2)],play=-30,spread=40,gap=.1,rank=3)
    fx('page_turn',[o(place([(paper(k+8,.75,450,7500,140),0,1,0),(paper(k+18,.25,300,2500,20),.62,.8,0)],ch=1)) for k in range(2)],play=-27,spread=30,gap=.3,rank=3)
    def perch(k):   # wings brake, feet find the twig, the twig dips, leaves
        r=rng('pe',k); it=[(flap(('pe',k,i),1.1,.6),.0+i*.075-.004*i*i*.2,.5+.12*i,0) for i in range(5)]; n=int(.5*SR); t=T(n); tw=(np.sin(2*np.pi*(190+30*np.exp(-t/.03)+7*np.sin(2*np.pi*9*t))*t)*np.exp(-t/.05)*.8+noise(n,('tw',k),lambda f:bump(f,1300,1.6,1))*np.exp(-t/.007)*1.5).astype(np.float32); it+=[(tw*.55,.36,1,0),(paper(k+40,.5,1500,8000,60)*.30,.40,1,0)]; return place(it,ch=1)
    fx('perch',[o(perch(k),.12) for k in range(3)],play=-23,spread=50,gap=.1,rank=3)
    fx('refund',[o(place([(paper(k+60,.3,1200,7000,40)*.35,0,1,0)]+[(flap(('rf',k,i),1.,.7),.05+i*.082,1-.12*i,0) for i in range(6)],ch=1),.14) for k in range(2)],play=-26,spread=40,gap=.2,rank=3)
JOBS=dict(wave=waves,breath=breath,stoop=stoop,miss=miss,perfect=perfect,glass=glass,arch=arch,thread=thread,lift=lift,spiral=spiral,shape=shape,gust=gust,murmur=murmur,lamp=lamp,bells=bells,big=big,ui=ui)
if __name__=='__main__': run(JOBS,sys.argv[1:])
