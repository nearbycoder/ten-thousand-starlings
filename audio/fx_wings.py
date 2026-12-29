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
def few_soft(): x,_=flock(14+XF,14,'few0',.25,9.0,gl=.8,cl=6,sway=.45,dull=(0,.25,.5),one=True); loop('flock_few_soft',tilt(reverb(x,'sky',.10),1,-1.5,1600),14,play=-33)
def few_hard(): x,_=flock(14+XF,20,'few1',.75,11.5,gl=.25,cl=6,sway=.5,dull=(0,.25,.5),one=True); loop('flock_few_hard',reverb(x,'sky',.10),14,play=-29)
def many_soft(): x,_=flock(16+XF,190,'many0',.3,8.5,gl=.7,cl=9,sway=.6,dull=(.1,.4,.6,.8)); loop('flock_many_soft',tilt(reverb(x,'sky',.18),1.5,-2.5,1500),16,play=-31)
def many_hard(): x,_=flock(16+XF,280,'many1',.8,11.5,gl=.2,cl=9,sway=.65,dull=(0,.3,.55,.75)); loop('flock_many_hard',reverb(x,'sky',.14),16,play=-26)
def sea_soft():
    x,_=flock(20+XF,2600,'sea0',.2,8.0,gl=.7,cl=16,sway=.75,size=1.5,dull=(.35,.55,.72,.86),swell=(.08,.3)); n=x.shape[1]; low=noise(n,'deep',lambda f:bump(f,85,.7,1)*lp(f,240,2),2); low/=np.sqrt((low**2).mean()); a=.45+.55*slowrand(n,'dp',.25); x/=np.sqrt((x**2).mean())
    loop('flock_sea_soft',tilt(reverb(x+low*a*.42,'sky',.25),3,-5,900),20,play=-27)
def sea_hard(): x,_=flock(20+XF,3600,'sea1',.85,11.5,gl=.15,cl=18,sway=.8,dull=(.05,.3,.5,.7),swell=(.12,.5)); loop('flock_sea_hard',tilt(reverb(x,'sky',.14),-1,-.5,1800),20,play=-23)
def turn():
    """Everyone banks at once: only the tearing of feathers, close and quick."""
    r=rng('turn'); G=[]
    for i in range(64):
        n=int(.06*SR); t=T(n); k=int(r.uniform(40,120)); im=np.zeros(n,np.float32); np.add.at(im,(np.abs(r.normal(.016,.012,k)).clip(.001,.05)*SR).astype(int),r.normal(0,1,k).astype(np.float32)); fb=r.uniform(1700,4600)
        g=eq(im,lambda f:bump(f,fb,1.1,1)*lp(f,7500,2)*hp(f,700,1))+.25*noise(n,('tn',i),lambda f:bump(f,fb*.6,.8,1))*env(t,.01,.014); g*=smooth(t/.002)*smooth((.06-t)/.02); G.append(g/np.sqrt((g**2).sum()))
    L=12+XF; m=int(L*9000); at=r.uniform(-.05,L,m); s=[slowrand(int(L*SR),('ts',i),1.1) for i in range(5)]; which=r.integers(0,5,m); a=np.stack(s)[which,np.clip((at*SR).astype(int),0,int(L*SR)-1)]; p=np.linspace(-.9,.9,5)[which]+r.normal(0,.2,m)
    x=scatter(int(L*SR),pad(G),at,r.integers(0,64,m),(.25+a**2)*r.exponential(1,m),p,r.uniform(.8,1.25,m)); loop('flock_turn',reverb(x,'sky',.12),12,play=-25)
def air():
    n=int((11+XF)*SR); a=.55+.45*slowrand(n,'air',1.2); x=noise(n,'airn',lambda f:(bump(f,420,.5,1)+.35*bump(f,1500,.6,1))*lp(f,5000,1)*hp(f,120,1),2); w=noise(n,'airw',lambda f:bump(f,950,3,1),2)*slowrand(n,'aw',.7)**2; loop('flock_air',(x+w*.5)*a,11,play=-33,q=.25)
JOBS=dict(flap=singles,flurry=flurry,few_soft=few_soft,few_hard=few_hard,many_soft=many_soft,many_hard=many_hard,sea_soft=sea_soft,sea_hard=sea_hard,turn=turn,air=air)
if __name__=='__main__': run(JOBS,sys.argv[1:])
