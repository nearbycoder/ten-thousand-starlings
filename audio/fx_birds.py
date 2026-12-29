"""Voices: the starlings (whistles, clicks, warbles, other people's sounds), the notes they join on, the falcon, and the birds of each shore."""
import sys
from fxlib import *

# ---------------------------------------------------------------- the notes of joining. A quick chirp that lands on its pitch and rings a moment.
def join(midi,k):
    """Three ways to say hello: tswee (up into the note), chi-wee (a blip above, then the note), trrl (three quick beads, then the note)."""
    r=rng('join',midi,k); f0=hz(midi); L=.5; n=int(L*SR); t=T(n); hi=(midi-79)/24.; it=[]
    def body(at,d,semi,am=1.,rel=.05,lev=1.):   # one syllable that ends on the pitch
        q=int((d+rel*5)*SR); s=T(q); v=voice(f0*2**(semi(s)/12),smooth(s/.005)*np.where(s<d,1,np.exp(-(s-d)/rel))*am*(1-.10*np.sin(2*np.pi*r.uniform(38,52)*s)),(1,.13-.05*hi,.05,.02),breath=.022,key=(midi,k,at)); it.append((v,at,lev,0))
    if k==0: a=r.uniform(.026,.034); body(0,.095,lambda s:-r.uniform(5,7)*np.exp(-s/(a*.5))+.9*np.exp(-((s-a*1.6)/.011)**2)+.12*np.sin(2*np.pi*29*s)*np.exp(-s/.06)); st_=a
    elif k==1:
        q=int(.030*SR); s=T(q); it.append((voice(f0*2**((7-9*s/.03)/12),np.sin(np.pi*s/.03)**1.3,(1,.2,.06),breath=.05,key=(midi,k)),0,.55,0)); body(.043,.085,lambda s:-3.2*np.exp(-s/.013)+.10*np.sin(2*np.pi*33*s)*np.exp(-s/.05)); st_=.055
    else:
        for i in range(3): q=int(.024*SR); s=T(q); it.append((voice(f0*2**((2.4-3.6*s/.024)/12),np.sin(np.pi*s/.024)**1.2,(1,.18,.05),breath=.04,key=(midi,k,i)),i*.031,.38+.14*i,0))
        body(.094,.08,lambda s:-2.*np.exp(-s/.010)); st_=.10
    b=place(it,L,1)[:n]
    # what makes it music: a small glass tone on the same pitch, under the bird
    u=np.maximum(t-st_,0); g=sum(q*np.sin(2*np.pi*f0*m*u+i)*np.exp(-u/d) for i,(m,q,d) in enumerate(((1,1,.17),(2.0,.16,.09),(.5,.30,.14)))) *smooth(u/.010)
    p=flap(('jf',midi,k),.8,.5)*.07; x=b*.85+g.astype(np.float32)*.24; x[:len(p)]+=p; x=st(x); return reverb(np.pad(x,((0,0),(0,int(.6*SR)))),'sky',.15)
JOIN=(79,83,87,91,95,99,103)
def joins():
    for m in JOIN: fx('join_%d'%m,[join(m,k) for k in range(3)],play=-24.5-(m-79)*.12,spread=5,gap=.03,rank=2)
def feeds():
    """A beak and a crumb: a tick with a pitch in it."""
    for m in (69,75,81,87,93):
        ys=[]
        for k in range(2):
            n=int(.26*SR); t=T(n); f=hz(m); r=rng('feed',m,k); tick=noise(n,('fd',m,k),lambda q:bump(q,r.uniform(2600,3600),1.2,1))*np.exp(-t/.004)*smooth(t/.0006); w=np.sin(2*np.pi*f*t)*np.exp(-t/.05)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.018); ys.append(reverb(np.pad(st((tick*.5/ .3+w*smooth(t/.0015)*.55).astype(np.float32)),((0,0),(0,int(.3*SR)))),'felt',.12))
        fx('feed_%d'%m,ys,play=-32,spread=8,gap=.04,rank=0,q=.35)

# ---------------------------------------------------------------- starling talk
def whistle(k):
    r=rng('wh',k); kind=k%4; 
    if kind==0: L=r.uniform(.5,.8); p=[(0,2300*r.uniform(.9,1.1)),(L*.25,3300),(L*.6,2400),(L,1500)]        # the long falling wheeee-oo
    elif kind==1: L=r.uniform(.35,.55); p=[(0,1500),(L*.5,2000),(L*.75,3500*r.uniform(.9,1.1)),(L,3300)]
    elif kind==2: L=.62; p=[(0,1700),(.16,2500),(.22,2500),(.30,2600),(.45,2000),(L,1400)]                    # the wolf whistle somebody once taught one
    else: L=r.uniform(.6,.9); p=[(0,3000),(L*.3,2700),(L*.7,2750),(L,2100)]
    n=int(L*SR); t=T(n); f=curve(n,p); a=smooth(t/.03)*smooth((L-t)/.09)*(.75+.25*slowrand(n,('wa',k),9)); 
    if kind==2: a*=1-.98*bell(t,.26,.03)
    return voice(f,a,(1,.07,.02),fm=.12 if kind==3 else .04,fmr=r.uniform(18,34),breath=.035,key=('w',k))
def click(k):
    r=rng('ck',k); m=r.integers(3,9); d=r.uniform(.045,.10); L=m*d+.08; n=int(L*SR); o=np.zeros(n,np.float32); fq=r.uniform(1900,4200)
    for i in range(m): q=int(.03*SR); t=T(q); c=(np.sin(2*np.pi*fq*r.uniform(.96,1.04)*t)*np.exp(-t/.0035)+.5*np.sin(2*np.pi*fq*2.3*t)*np.exp(-t/.0016)+.5*noise(q,('cn',k,i),lambda f:bump(f,fq*.55,1.5,1))*np.exp(-t/.003)).astype(np.float32); a=int(i*d*r.uniform(.96,1.04)*SR); o[a:a+q]+=c*r.uniform(.6,1)*(.6+.4*np.sin(np.pi*(i+.5)/m))
    return o
def warble(k,L=None):
    """The run-on mutter: little phrases, two throats at once, hardly the same twice."""
    r=rng('wb',k); L=L or r.uniform(.5,1.1); n=int(L*SR); t=T(n); o=np.zeros(n,np.float32); at=.0
    while at<L-.06:
        d=r.uniform(.035,.13); q=int(d*SR); s=T(q); f0=r.uniform(1500,4300); f1=f0*2**(r.uniform(-9,9)/12); f=np.linspace(f0,f1,q)*2**(r.uniform(0,2.5)*np.sin(2*np.pi*r.uniform(20,70)*s)/12); a=smooth(s/.008)*smooth((d-s)/.014)*r.uniform(.4,1)
        x=voice(f,a,(1,.18,.08),fm=r.choice([0,0,.8,1.8]),fmr=r.uniform(60,210),breath=.05,key=(k,at),rough=r.choice([0,0,.5])); 
        if r.random()<.35: x=x+.5*voice(f*r.uniform(.55,.8),a,(1,.1),breath=.02,key=(k,at,2))
        i=int(at*SR); e=min(q,n-i); o[i:i+e]+=x[:e]; at+=d*r.uniform(.7,1.25)
    return o
def rattle(k):
    r=rng('rt',k); L=r.uniform(.4,.8); n=int(L*SR); t=T(n); rate=r.uniform(26,42); pulse=np.maximum(0,np.sin(2*np.pi*rate*t))**6; f=curve(n,[(0,2600),(L*.5,3200),(L,2300)])*r.uniform(.85,1.2); return voice(f,pulse*smooth(t/.05)*smooth((L-t)/.12),(1,.4,.2,.1),fm=.6,fmr=rate*2,breath=.12,key=('r',k))
def chirrup(k):
    r=rng('cp',k); m=r.integers(2,4); o=[]; at=0
    for i in range(m): d=r.uniform(.05,.09); q=int(d*SR); s=T(q); f=r.uniform(2200,2900)*(1+.35*np.sin(np.pi*s/d)); o.append((voice(f,smooth(s/.007)*smooth((d-s)/.02),(1,.3,.12,.05),fm=.5,fmr=130,breath=.06,key=(k,i),rough=.3),at,1-.15*i,0)); at+=d*r.uniform(1.1,1.5)
    return place(o,ch=1)
def mimic(k):
    """Things a starling has heard and kept: the curlew, the ferry, a shop bell, the train, a telephone, Maud's kettle, a gate."""
    def tn(L,p,a=None,h=(1,.1,.03),**kw): n=int(L*SR); t=T(n); return voice(curve(n,p),smooth(t/.03)*smooth((L-t)/.06) if a is None else a(t),h,key=('mm',k),**kw)
    if k==0: return place([(tn(.34,[(0,1900),(.18,2050),(.34,3000)]),0,1,0),(tn(.34,[(0,1950),(.18,2150),(.34,3150)]),.44,1,0)],ch=1)
    if k==1: return tn(.95,[(0,980),(.1,1010),(.95,1000)],h=(1,.5,.3,.12,.05),fm=.05,fmr=31)
    if k==2: return place([(tn(.5,[(0,3120),(.5,3110)],lambda t:np.exp(-t/.13)*smooth(t/.004),(1,.0,.25)),0,1,0),(tn(.6,[(0,2480),(.6,2475)],lambda t:np.exp(-t/.16)*smooth(t/.004),(1,.0,.25)),.24,1,0)],ch=1)
    if k==3: return place([(tn(.2,[(0,2250),(.2,2250)],h=(1,.3)),0,.7,0),(tn(.2,[(0,2670),(.2,2670)],h=(1,.3)),.02,.7,0),(tn(.5,[(0,2250),(.5,2200)],h=(1,.3)),.3,.7,0),(tn(.5,[(0,2670),(.5,2610)],h=(1,.3)),.32,.7,0)],ch=1)
    if k==4: 
        n=int(.75*SR); t=T(n); g=(np.sin(2*np.pi*19*t)>-.2)*1.; g=np.convolve(g,np.hanning(200)/100,'same'); x=voice(np.full(n,2350.),g*smooth(t/.01)*smooth((.75-t)/.05),(1,.1),key=k)+.7*voice(np.full(n,2890.),g*smooth(t/.01)*smooth((.75-t)/.05),(1,.1),key=k+90); return place([(x,0,1,0),(x,1.05,.9,0)],ch=1)
    if k==5: return tn(1.3,[(0,1700),(.7,2750),(1.1,2950),(1.3,2500)],lambda t:smooth(t/.6)*smooth((1.3-t)/.12),(1,.1,.05),fm=.25,fmr=23,breath=.12)
    return place([(tn(.35,[(0,1350),(.2,1900),(.35,1700)],h=(1,.6,.4,.3,.2),rough=.7),0,1,0),(tn(.28,[(0,1500),(.28,1150)],h=(1,.6,.4,.3,.2),rough=.7),.42,.8,0)],ch=1)
def talk():
    o=lambda x,w=.10:reverb(np.pad(st(x),((0,0),(0,int(.6*SR)))),'sky',w)
    fx('whistle',[o(whistle(i),.2) for i in range(6)],play=-31,spread=90,gap=.3); fx('click',[o(click(i)) for i in range(5)],play=-34,spread=120,gap=.3); fx('chirrup',[o(chirrup(i)) for i in range(5)],play=-32,spread=100,gap=.2); fx('mimic',[o(mimic(i),.16) for i in range(7)],play=-31,spread=25,gap=2.5)
def phrases(m,key):
    r=rng('ph',key); o=[]
    for i in range(m): q=r.random(); x=whistle(i+50) if q<.17 else click(i+50) if q<.37 else warble(i+50) if q<.80 else rattle(i+50) if q<.92 else chirrup(i+50); o.append(x/np.sqrt((x**2).mean()+1e-9)*(.7 if q<.17 else 1))
    return o
def crowd(L,birds,key,busy,wet,dull,m=90,soft=0.):
    r=rng('crowd',key); P=pad(phrases(m,'a')); B=np.concatenate([P,eq(P,lambda f:lp(f,3600,1)*hp(f,300,1))*.6]); at=[];ps=[];g=[];w=[]
    for b in range(birds):
        t=r.uniform(-1,2.5); p=np.clip(r.normal(0,.5),-1,1); d=r.random()<dull; lev=r.uniform(.35,1)*(.5 if d else 1); mood=slowrand(int((L+4)*20*2205),(key,b),.35)[::2205] if birds<40 else None
        while t<L: 
            at.append(t); ps.append(p); g.append(lev*r.uniform(.5,1)*(1 if mood is None else .25+mood[min(len(mood)-1,int(max(t,0)*20))])); w.append(r.integers(m)+m*d); t+=r.exponential(busy)+.25
    x=scatter(int(L*SR),B,np.array(at),np.array(w),np.array(g)/np.sqrt(birds),np.array(ps),r.uniform(.82,1.15,len(at))); return reverb(x,'sky',wet)
XF=2.5
def chat_few(): loop('chatter_few',crowd(22+XF,5,'c0',1.6,.12,.2),22,play=-36,bus='fx')
def chat_many(): loop('chatter_many',crowd(20+XF,110,'c1',.9,.2,.5,140),20,play=-33,bus='fx')
def chat_host():
    x=crowd(20+XF,2600,'c2',.5,.25,.6,180); n=x.shape[1]; a=1+.35*(slowrand(n,'ch',.5)-.5)*2; loop('chatter_host',eq(x*a,lambda f:lp(f,6500,1)*hp(f,700,1)),20,play=-30,bus='fx')

# ---------------------------------------------------------------- him
def kak(k,m,d=.165,key=0):
    o=[]; r=rng('kak',k,key); at=0
    for i in range(m):
        L=r.uniform(.085,.105); n=int(L*SR); t=T(n); u=t/L; f=(1250+620*np.sin(np.pi*u**.8)-160*u)*(1+.05*np.sin(np.pi*(i+.5)/m))*r.uniform(.97,1.03); a=smooth(t/.008)*smooth((L-t)/.022); x=voice(f,a,(.55,1,.75,.5,.3,.2,.1),fm=.35,fmr=r.uniform(120,170),breath=.16,key=(k,i),rough=.55); x=eq(x,lambda q:(.35+bump(q,2700,1.6,1.1)+.5*bump(q,4300,2,1))*lp(q,8500,2)*hp(q,700,2)); o.append((x,at,.55+.45*np.sin(np.pi*min(1,(i+1)/m*1.1)),0)); at+=d*r.uniform(.94,1.06)*(1+.25*(i/m)**2)
    return place(o,ch=1)
def falcon():
    fx('falcon',[far(kak(i,m),.22,.3) for i,m in enumerate((7,5,9))],play=-23,spread=35,gap=1.2,rank=3,stereo=True); fx('falcon_far',[far(kak(i+5,m),.78,.8) for i,m in enumerate((6,8,5))],play=-33,spread=50,gap=2,stereo=True)

# ---------------------------------------------------------------- others along the shore
def curlew(k):
    r=rng('cur',k); o=[]; at=0
    for i in range(2+k%2):   # cour-li, cour-li
        L=.62; n=int(L*SR); t=T(n); f=curve(n,[(0,1180),(.10,1330),(.28,1420),(.40,1950+60*i),(.50,2350+80*i),(L,2050)]); a=smooth(t/.06)*smooth((L-t)/.12)*(.55+.45*smooth((t-.2)/.2)); o.append((voice(f,a,(1,.10,.04),breath=.03,key=('cu',k,i)),at,.8+.1*i,0)); at+=.86-.06*i
    if k>0:                  # and then it bubbles
        m=11; d=.17
        for i in range(m): L=.16; n=int(L*SR); t=T(n); f=(1500+45*i-60*max(0,i-7))*(1+.42*np.sin(np.pi*np.clip(t/L,0,1))**2); o.append((voice(f,smooth(t/.02)*smooth((L-t)/.05),(1,.12,.03),breath=.03,key=('cb',k,i)),at,.35+.65*np.sin(np.pi*(i+1)/(m+1)),0)); at+=d*(1-.035*i if i<7 else .78+.05*(i-7))
    return place(o,ch=1)
def bittern(k):
    o=[]; at=0
    for i in range(3): 
        gi=int(.12*SR); t=T(gi); o.append((noise(gi,('bg',k,i),lambda f:bump(f,260,2,1))*bell(t,.06,.03)*.25,at,1,0)); at+=.32; L=.95; n=int(L*SR); t=T(n); f=curve(n,[(0,148),(.12,163),(.7,160),(L,150)]); x=voice(f,smooth(t/.09)*np.exp(-np.maximum(t-.35,0)/.28),(1,.22,.09,.02),breath=0,key=k); x+=noise(n,('bb',k,i),lambda q:bump(q,165,5,1))*smooth(t/.1)*np.exp(-t/.4)*.5; o.append((x,at,.7+.15*i,0)); at+=1.75
    return place(o,ch=1)
def owl(k):
    o=[]; at=0
    def hoo(L,p,trem): n=int(L*SR); t=T(n); return voice(curve(n,p),smooth(t/.05)*smooth((L-t)/.12)*(1-trem*(.5+.5*np.sin(2*np.pi*13*t))),(1,.05,.06),breath=.03,key=(k,L))
    o=[(hoo(.7,[(0,760),(.2,830),(.7,780)],0),0,.8,0),(hoo(.10,[(0,760),(.1,780)],0),2.5,.4,0),(hoo(1.5,[(0,800),(.4,850),(1.5,770)],.75),2.85,1,0)]; return place(o if k else o[1:],ch=1)
def duck(k):
    r=rng('dk',k); o=[]; at=0
    for i in range(r.integers(4,7)): L=.15; n=int(L*SR); t=T(n); x=osc(np.full(n,0)+curve(n,[(0,300),(.05,340),(L,250)])*(1+.03*np.sin(400*t)),table(40,.7)); x=eq(x*smooth(t/.012)*smooth((L-t)/.05),lambda f:bump(f,1150,2.5,1)+.6*bump(f,2300,3,1)+.1*bump(f,500,2,1)); o.append((x,at,1-.12*i,0)); at+=.23+.02*i
    return place(o,ch=1)
def gull(k):
    r=rng('gl',k); o=[]; at=0
    for i in range((3,1,5)[k%3]): L=(.42,1.1,.24)[k%3]*r.uniform(.9,1.1); n=int(L*SR); t=T(n); f=curve(n,[(0,850),(L*.22,1420+60*i),(L*.6,1250),(L,820)]); x=voice(f,smooth(t/.03)*smooth((L-t)/.1),(.8,1,.6,.4,.22,.12,.06),fm=.15,fmr=47,breath=.05,key=('g',k,i),rough=.3); o.append((eq(x,lambda q:.3+bump(q,1500,1.5,1)+.6*bump(q,3100,2,1)),at,1-.1*i,0)); at+=L*1.25
    return place(o,ch=1)
def shore():
    fx('curlew',[far(curlew(i),.62,.7) for i in range(3)],play=-33,spread=40,gap=6,stereo=True); fx('bittern',[far(bittern(i),.35,.45) for i in range(2)],play=-31,spread=40,gap=8,stereo=True); fx('owl',[far(owl(i),.55,.8) for i in range(2)],play=-35,spread=40,gap=8,stereo=True)
    fx('duck',[far(duck(i),.66,.6) for i in range(3)],play=-37,spread=60,gap=6,stereo=True); fx('gull',[far(gull(i),.52,.55) for i in range(5)],play=-34,spread=90,gap=3,stereo=True)
from fx_wings import flap
JOBS=dict(join=joins,feed=feeds,talk=talk,chat_few=chat_few,chat_many=chat_many,chat_host=chat_host,falcon=falcon,shore=shore)
if __name__=='__main__': run(JOBS,sys.argv[1:])
