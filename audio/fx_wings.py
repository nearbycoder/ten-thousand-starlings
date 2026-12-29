"""Wings. One flap is made by hand (a push of air, the barbs of the feathers, a little weight); everything bigger is thousands of those flaps, each bird keeping its own time."""
import sys
from fxlib import *

def flap(key,size=1.,hard=.5,near=1.):
    """A single wing beat: the down stroke (push, then rustle) and a lighter, brighter up stroke."""
    r=rng('flap',key); n=int(.15*SR); t=T(n); f0=r.uniform(330,620)/size; dn=.012*r.uniform(.8,1.3)
    push=noise(n,('p',key),lambda f:bump(f,f0,1.1,1)+.45*bump(f,f0*2.3,1.2,1)); push*=env(t,dn,.020*size*r.uniform(.8,1.3))
    # barbs: hundreds of tiny clicks a second, thickest as the wing bites
    k=int(r.uniform(90,150)); at=np.sort(r.normal(.020,.013,k)).clip(.001,.09); im=np.zeros(n,np.float32); np.add.at(im,(at*SR).astype(int),r.normal(0,1,k).astype(np.float32))
    fb=r.uniform(2300,3900); barb=eq(im,lambda f:(bump(f,fb,1.0,1)+.5*bump(f,fb*1.7,1.3,1))*lp(f,8500,2)*hp(f,900,1))
    air=noise(n,('a',key),lambda f:hp(f,1300,1)*lp(f,6500,2))*env(t,.014,.022)
    up=noise(n,('u',key),lambda f:bump(f,1500*r.uniform(.8,1.3),.8,1)*lp(f,6000,1))*bell(t,.066*r.uniform(.9,1.15),.013)
    low=np.sin(2*np.pi*(95/size)*t*(1+.5*np.exp(-t*60)))*env(t,.008,.018)
    g=lambda x:x/(np.sqrt((x**2).max())+1e-9)
    x=g(push)*.62+g(barb)*(.10+.34*hard)+g(air)*(.08+.22*hard)+g(up)*(.10+.10*hard)+low*.30*near
    return (x*smooth(t/.0015)*smooth((.15-t)/.03)).astype(np.float32)

def bank(key,n,size,hard,dull=()):
    """n flaps at a few distances: near ones crisp, far ones only breath."""
    r=rng('bank',key); rows=[]
    for d in dull or (0,):
        fs=pad([flap((key,i),size*r.uniform(.85,1.2),np.clip(hard+r.uniform(-.2,.2),0,1),1-d) for i in range(n)])
        if d: fs=eq(fs,lambda f:lp(f,7800*(1-d)**1.7+850,1)*hp(f,90+90*d,1))
        rows.append(fs/np.sqrt((fs**2).sum(1).mean()))
    return np.concatenate(rows)

def flock(L,birds,key,hard,rate,gl=.35,cl=8,sway=.5,size=1.,dull=(0,.35,.6,.8),grains=48,swell=(.10,.5),level=1.,spread=1.,one=False):
    """birds each fly their own bursts of beats, in `cl` companies that swell, turn and cross the sky together."""
    r=rng('flock',key); B=bank(key,grains,size,hard,dull); D=len(dull); n=int(L*SR); at=[];wh=[];ga=[];pa=[];ra=[]
    # each company: how hard it works and where it is, over time
    m=int(L*50)+100; tt=np.arange(m)/50.; wk=[]; ps=[]
    for c in range(cl):
        w=slowrand(int(m*SR/50),(key,c,'w'),swell[0]+(swell[1]-swell[0])*r.random())[::SR//50][:m]; wk.append((1-sway)+sway*1.7*w**1.6); p0=r.uniform(-1,1); v=r.uniform(-.12,.12); ps.append(np.clip(np.sin(p0*1.5+v*tt+.5*np.sin(tt*r.uniform(.1,.35)+r.uniform(0,6))),-1,1)*spread)
    for b in range(birds):
        c=r.integers(cl); hz_=rate*r.normal(1,.09); t=r.uniform(-1.2,.2); d=r.random()**.6 if D>1 else 0; lev=(1-.86*d)*r.uniform(.6,1.2); off=r.normal(0,.22); k0=[]
        # a pass: this bird comes near and goes again
        pc,pw=r.uniform(0,L),r.uniform(1.2,4.5) if one else 1e3; di=min(D-1,int(d*D)); gi=r.integers(grains)
        while t<L+.1:
            q=max(3,int(r.exponential(hz_*(.55+.5*hard)*1.1))) if r.random()>gl*.1 else 3; ts=t+np.arange(q)/hz_+r.normal(0,.0035,q); k0.append(ts); t=ts[-1]+1/hz_+(r.exponential(gl) if r.random()<.75 else .02)
        ts=np.concatenate(k0); ts=ts[(ts>-.1)&(ts<L)]; j=np.clip((ts*50).astype(int)+50,0,m-1); g=lev*wk[c][j]*(np.exp(-((ts-pc)/pw)**2) if one else 1)*r.uniform(.75,1.25,len(ts))
        at.append(ts); wh.append(di*grains+(gi+r.integers(0,5,len(ts)))%grains); ga.append(g); pa.append(np.clip(ps[c][j]+off,-1,1)); ra.append(r.normal(1,.03,len(ts))*r.uniform(.85,1.18))
    at,wh,ga,pa,ra=map(np.concatenate,(at,wh,ga,pa,ra)); x=scatter(n,B,at,wh,ga*level/np.sqrt(birds),pa,ra); return x,len(at)

def rips(key,m=64):
    """Feather barbs letting go of each other: only the tearing part of a beat."""
    r=rng(key); G=[]
    for i in range(m):
        n=int(.06*SR); t=T(n); k=int(r.uniform(40,120)); im=np.zeros(n,np.float32); np.add.at(im,(np.abs(r.normal(.016,.012,k)).clip(.001,.05)*SR).astype(int),r.normal(0,1,k).astype(np.float32)); fb=r.uniform(1700,4600)
        g=eq(im,lambda f:bump(f,fb,1.1,1)*lp(f,7500,2)*hp(f,700,1))+.25*noise(n,(key,i),lambda f:bump(f,fb*.6,.8,1))*env(t,.01,.014); g*=smooth(t/.002)*smooth((.06-t)/.02); G.append(g/np.sqrt((g**2).sum()))
    return pad(G)
def passes(L,count,key,rate=11.5,size=1.,w=(.16,.55),hard=.7):
    """Birds that come right over your head: a run of clear beats that swells, crosses and is gone."""
    r=rng('pass',key); B=bank(('pb',key),40,size,hard,(0,.22)); at=[];wh=[];g=[];p=[];ra=[]
    for b in range(count):
        c=r.uniform(-.6,L+.6); s=r.uniform(*w); hz_=rate*r.normal(1.,.1); t=np.arange(c-2.4*s,c+2.6*s,1/hz_); t=t+r.normal(0,.0025,len(t)); u=(t-c)/s; side=r.choice([-1,1]); a=r.uniform(.2,1); k0=r.integers(40)+40*(r.random()<.5)
        at.append(t); wh.append((k0//40)*40+(k0%40+r.integers(0,3,len(t)))%40); g.append(np.exp(-np.abs(u)**1.5)*np.exp(r.normal(0,.55))*r.uniform(.8,1.2,len(t))); p.append(np.clip(side*u*.45*a+r.normal(0,.35),-1,1)); ra.append((1.03-.05*np.tanh(u*1.4))*r.uniform(.9,1.15)*np.ones(len(t)))
    at,wh,g,p,ra=map(np.concatenate,(at,wh,g,p,ra)); return scatter(int(L*SR),B,at,wh,g,p,ra)
def tears(L,key,every=2.4,m=700,dur=(.35,.9)):
    """A company banks together: silk tearing from one side of the sky to the other."""
    r=rng('tear',key); R=rips(('rp',key)); B=bank(('tb',key),32,.9,1.,(0,.3)); t=r.uniform(0,every); x=np.zeros((2,int(L*SR)),np.float32)
    while t<L:
        d=r.uniform(*dur); k=int(m*r.uniform(.5,1.4)*d); u=r.gamma(2.1,.24,k); a=t+u*d*1.25; s=r.choice([-1,1]); p=np.clip(s*(-.8+1.5*np.clip(u/1.5,0,1))+r.normal(0,.22,k),-1,1); lev=r.uniform(.45,1)*np.exp(r.normal(0,.35))
        x+=scatter(x.shape[1],R,a,r.integers(0,64,k),r.exponential(1,k)*lev*.75,p,r.uniform(.85,1.25,k)); q=k//3; x+=scatter(x.shape[1],B,a[:q]+r.normal(0,.02,q),r.integers(0,64,q),r.exponential(1,q)*lev*.9,p[:q],r.uniform(.95,1.3,q)); t+=every*r.exponential(1)*.8+every*.25
    return x
def nrm(x): return x/np.sqrt((x**2).mean()+1e-12)
def blend(L,wash,near=0,tear=0,key=0,rate=11.5,size=1.,n1=0,every=2.4,m=700,wet=.14,w=(.16,.55),hard=.7):
    """wash: everybody else. near, tear: how far the close ones and the turns stand out, as amplitude against the wash."""
    x=nrm(wash)
    if near: x=x+nrm(passes(L,n1,key,rate,size,w,hard))*near
    if tear: x=x+nrm(tears(L,key,every,m))*tear
    return reverb(x,'sky',wet)
def grainy(x,lo=900,hi=6500):
    """Is it wings or is it hiss? Spread (dB) of the envelope at 12 ms and at 300 ms, and how strongly it beats between 8 and 14 a second."""
    y=eq(mono(x),lambda f:hp(f,lo,3)*lp(f,hi,3))[int(2.5*SR):-int(2.5*SR)]; k=int(.012*SR); e=np.sqrt((y[:len(y)//k*k].reshape(-1,k)**2).mean(1))+1e-9; d=20*np.log10(e); s=np.convolve(e**2,np.ones(25)/25,'valid'); E=np.abs(np.fft.rfft((e/e.mean()-1)*np.hanning(len(e))))**2; f=np.fft.rfftfreq(len(e),.012); b=lambda a,c:E[(f>=a)&(f<c)].mean(); return 'grain %.1f dB  swell %.1f dB  beat %.2f'%(d.std(),(10*np.log10(s)).std(),b(8,14)/b(18,36))

def tilt(x,lo=0,hi=0,fc=1000):
    return eq(x,lambda f:10**((lo*lp(f,fc,1)+hi*(1-lp(f,fc,1)))/20))

def singles():
    fx('flap',[tilt(flap(('one',i),1.,.35),2,-2,1500) for i in range(9)],play=-31,spread=70,gap=.02,rank=0)
    fx('flap_hard',[flap(('oneh',i),.95,.8) for i in range(9)],play=-28,spread=70,gap=.02,rank=0)
def flurry():
    ys=[]
    for i in range(4):
        x,_=flock(1.6,9,('fl',i),.7,12,gl=.05,cl=3,dull=(0,.3)); t=T(x.shape[1]); x=x*env(t,.14,.42); ys.append(reverb(x,'sky',.12))
    fx('flurry',ys,play=-25,spread=60,gap=.12,stereo=True)
    ys=[]
    for i in range(2):
        x,_=flock(3.0,26,('to',i),.85,12,gl=.03,cl=5,dull=(0,.3,.5)); t=T(x.shape[1]); x=x*smooth(t/.12)*np.exp(-np.maximum(t-.6,0)/.75); ys.append(reverb(x,'sky',.16))
    fx('takeoff',ys,play=-23,spread=40,gap=1,rank=2,stereo=True)
XF=2.5
def few_soft(): L=14+XF; x,_=flock(L,14,'few0',.25,9.0,gl=.8,cl=6,sway=.45,dull=(.15,.35,.55),one=True); loop('flock_few_soft',tilt(blend(L,x,.7,0,'f0',9.5,n1=13,w=(.35,.8),hard=.35,wet=.10),0,-1.5,1600),14,play=-33)
def few_hard(): L=14+XF; x,_=flock(L,20,'few1',.75,11.5,gl=.25,cl=6,sway=.5,dull=(.1,.3,.5),one=True); loop('flock_few_hard',tilt(blend(L,x,.9,.35,'f1',11.8,n1=20,w=(.2,.55),every=3.2,m=260,wet=.10),-1.5,0,900),14,play=-29)
def many_soft(): L=16+XF; x,_=flock(L,190,'many0',.3,8.5,gl=.7,cl=7,sway=.8,dull=(.2,.45,.65,.8)); loop('flock_many_soft',tilt(blend(L,x,.75,.3,'m0',9.3,n1=30,w=(.3,.8),every=4,m=420,wet=.18,hard=.4),0,-2,1500),16,play=-31)
def many_hard(): L=16+XF; x,_=flock(L,280,'many1',.8,11.5,gl=.2,cl=7,sway=.85,dull=(.1,.35,.55,.75)); loop('flock_many_hard',tilt(blend(L,x,.95,.85,'m1',11.8,n1=52,every=1.9,m=900,wet=.14),-2,.5,900),16,play=-26)
def sea_soft():
    L=20+XF; x,_=flock(L,2600,'sea0',.2,8.0,gl=.7,cl=11,sway=.95,size=1.5,dull=(.35,.55,.72,.86),swell=(.08,.3)); n=x.shape[1]; low=nrm(noise(n,'deep',lambda f:bump(f,85,.7,1)*lp(f,240,2),2)); a=.35+.65*slowrand(n,'dp',.3); y=blend(L,x,.45,.35,'s0',9,1.25,40,3.0,1300,.22,(.4,1.0),.35)
    loop('flock_sea_soft',tilt(y+low*a*.45,2,-4,900),20,play=-27)
def sea_hard(): L=20+XF; x,_=flock(L,3600,'sea1',.85,11.5,gl=.15,cl=10,sway=.95,dull=(.1,.35,.5,.7),swell=(.15,.55)); loop('flock_sea_hard',tilt(blend(L,x,.70,1.05,'s1',11.8,1.05,110,1.1,2600,.14,(.12,.45),.8),-3,.5,900),20,play=-23)
def turn():
    """Everyone banks at once: only the tearing of feathers, close and quick."""
    r=rng('turn'); G=rips('turn')
    L=12+XF; m=int(L*9000); at=r.uniform(-.05,L,m); s=[slowrand(int(L*SR),('ts',i),1.1) for i in range(5)]; which=r.integers(0,5,m); a=np.stack(s)[which,np.clip((at*SR).astype(int),0,int(L*SR)-1)]; p=np.linspace(-.9,.9,5)[which]+r.normal(0,.2,m)
    x=scatter(int(L*SR),G,at,r.integers(0,64,m),(.25+a**2)*r.exponential(1,m),p,r.uniform(.8,1.25,m)); y=blend(L,x,.35,.7,'t1',13,.9,60,1.0,1600,.12,(.10,.3),1.); loop('flock_turn',y,12,play=-25)
def air():
    n=int((11+XF)*SR); a=.55+.45*slowrand(n,'air',1.2); x=noise(n,'airn',lambda f:(bump(f,420,.5,1)+.35*bump(f,1500,.6,1))*lp(f,5000,1)*hp(f,120,1),2); w=noise(n,'airw',lambda f:bump(f,950,3,1),2)*slowrand(n,'aw',.7)**2; loop('flock_air',(x+w*.5)*a,11,play=-33,q=.25)
JOBS=dict(flap=singles,flurry=flurry,few_soft=few_soft,few_hard=few_hard,many_soft=many_soft,many_hard=many_hard,sea_soft=sea_soft,sea_hard=sea_hard,turn=turn,air=air)
if __name__=='__main__': run(JOBS,sys.argv[1:])
