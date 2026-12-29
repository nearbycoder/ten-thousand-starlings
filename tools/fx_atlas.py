"""Paints the brush atlas used by every effect (Assets/Resources/Fx/brush.bytes, a PNG read as linear data).
R coverage, G/B relief slope x,y (0.5 = flat), A = order in which the paint breaks up as a mark fades (1 lasts longest).
Layout on a 2048 square, unit 128: rows 0-3 eight long strokes (8x1), rows 4-7 eight fat dabs (4x2), rows 8-15 32 small shapes (2x2)."""
import numpy as np, sys, os
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1, map_coordinates as MC
from PIL import Image
S=2048; U=128
rng=np.random.default_rng(1971)
C=np.zeros((S,S)); H=np.zeros((S,S)); O=np.ones((S,S))
def norm(a): a=a-a.min(); return a/max(a.max(),1e-9)
def eq(a):  # flatten the histogram so thresholds are even
    r=np.argsort(np.argsort(a,axis=None)).reshape(a.shape); return r/(a.size-1)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def noise(h,w,sy,sx): return eq(G(rng.random((h,w)),(sy,sx),mode='wrap'))
def put(x,y,c,h,o):
    hh,ww=c.shape; C[y:y+hh,x:x+ww]=c; H[y:y+hh,x:x+ww]=h; O[y:y+hh,x:x+ww]=o
def stroke(w,h,bend=0.0,dry=0.5,load=0.06,tip=0.16,edge=0.12,fine=1.6):
    """a loaded brush pulled left to right"""
    v,u=np.mgrid[0:h,0:w]; u=(u+.5)/w; v=(v+.5)/h
    wob=G1(rng.random(w)-.5,w*.09,mode='nearest'); wob=wob/np.abs(wob).max()*.05
    vv=v+wob[None,:]+bend*(4*(u-.5)**2-.5)
    b=G(rng.random((h*2,w)),(fine,w*.10),mode='nearest'); b=eq(b)
    b2=eq(G(rng.random((h*2,w)),(fine*2.6,w*.22),mode='nearest')); br=.6*b+.4*b2
    yy=np.clip(vv*h+h*.5,0,2*h-1); xx=np.broadcast_to(np.arange(w)[None,:],yy.shape).astype(float)
    br=MC(br,[yy,xx],order=1,mode='nearest')
    ends=G1(rng.random(h),fine*1.4); ends=norm(ends)
    d=np.abs(vv-.5)*2
    half=.80-.10*ss(.6,1,u)
    body=1-ss(half-edge,half+edge*.35,d+ (br-.5)*.22)
    a=body*ss(0,load+.02,u-load*ends[:,None]*.9)*(1-ss(1-tip*1.2,1-.01,u+tip*.9*(ends[:,None]-.35)))
    dryness=dry*ss(.35,1,u)+.10
    a*=ss(dryness-.16,dryness+.10,br+.18*(1-d))
    hgt=br*.75+.5*ss(half-.34,half-.06,d)*body+.35*np.exp(-((u-load*1.5)/.04)**2)
    o=np.clip(.62*br+.38*(1-u)+.10*(1-d),0,1)
    return np.clip(a,0,1),hgt*np.clip(a*2,0,1),eq(o)
for i in range(8):
    c,h,o=stroke(8*U-8,U-8,bend=[0,.06,-.06,.03][i%4],dry=[.25,.45,.62,.36,.5,.3,.7,.4][i],fine=[1.6,2.2,1.4,1.9][i%4])
    put((i%2)*8*U+4,(i//2)*U+4,c,h,o)
for i in range(8):
    c,h,o=stroke(4*U-8,2*U-8,bend=[.10,-.12,.04,-.05,.16,-.16,.0,.08][i],dry=[.3,.42,.55,.25,.4,.5,.2,.6][i],tip=.2,fine=[2.4,3.0,2.0,2.6][i%4])
    put((i%4)*4*U+4,(4+(i//4)*2)*U+4,c,h,o)
N=2*U; g=np.mgrid[0:N,0:N]; Y=1-(g[0]+.5)/N*2; X=(g[1]+.5)/N*2-1; R=np.hypot(X,Y); A=np.arctan2(Y,X)
def cell(i,c,h=None,o=None):
    x=(i%8)*N; y=(8+(i//8)*2)*U
    m=np.zeros((N,N)); m[4:-4,4:-4]=1; m=G(m,1.2)
    c=np.clip(c,0,1)*m
    if h is None: h=norm(noise(N,N,2,9)*.5+G(c,4))*np.clip(c*2,0,1)
    if o is None: o=np.clip(noise(N,N,5,9)*.7+.3*(1-R),0,1)
    put(x,y,c,h,o)
def seg(ax,ay,bx,by,w0,w1=None):
    w1=w0 if w1 is None else w1
    dx,dy=bx-ax,by-ay; t=np.clip(((X-ax)*dx+(Y-ay)*dy)/(dx*dx+dy*dy+1e-9),0,1)
    d=np.hypot(X-ax-t*dx,Y-ay-t*dy); w=w0+(w1-w0)*t
    return 1-ss(w-.018,w+.018,d)
def ell(cx,cy,rx,ry,a=0,e=.06,wob=0):
    c,s=np.cos(a),np.sin(a); x=(X-cx)*c+(Y-cy)*s; y=-(X-cx)*s+(Y-cy)*c
    r=np.hypot(x/rx,y/ry)
    if wob: r=r+wob*(noise(N,N,14,14)-.5)
    return 1-ss(1-e,1+e,r)
# 0-5 round brush touches: a loaded brush pressed once
for i in range(6):
    a=rng.uniform(-.5,.5); n=noise(N,N,2.2,26); c,s=np.cos(a),np.sin(a)
    n=MC(n,[np.clip((-(-X*s+Y*c)*.5+.5)*N,0,N-1),np.clip(((X*c+Y*s)*.5+.5)*N,0,N-1)],order=1)
    x=X*c+Y*s; y=-X*s+Y*c; r=np.hypot(x/.86,y/(.62+.05*i%.15))+.34*(noise(N,N,20,20)-.5)+.20*(n-.5)*(1+x)
    k=1-ss(.80,.98,r); k*=ss(.02,.3,n+.75-.5*ss(.2,.9,x))
    cell(i,k,(n*.7+.6*ss(.45,.85,r)*k)*np.clip(k*2,0,1),eq(.7*n+.3*(1-r)))
# 6,7 midge: a tiny body with two lit wings, two beats
cell(6,np.maximum.reduce([ell(0,-.05,.13,.40,0,.2),.75*ell(-.42,.28,.42,.17,2.5,.15),.75*ell(.42,.28,.42,.17,-2.5+3.1416,.15)]))
cell(7,np.maximum.reduce([ell(0,-.05,.13,.40,0,.2),.65*ell(-.40,-.12,.42,.15,.35,.15),.65*ell(.40,-.12,.42,.15,-.35,.15)]))
# 8-10 leaves
def leaf(w,lob,curl):
    y=X+curl*(1-Y*0)*(Y**2-.4); t=np.clip((Y+.86)/1.72,0,1)
    wd=w*np.sin(np.pi*t**.8)**.85*(1+lob*np.sin(t*26))
    k=1-ss(-.02,.03,np.abs(y)-wd); k*=(t>0)*(t<1)
    stem=seg(curl*.35,-.95,0,-.6,.03); rib=1-.35*np.exp(-(y/.03)**2)-.18*np.exp(-(((np.abs(y)*1.6-Y*1.0)%.22-.11)/.025)**2)
    return np.maximum(k,stem),(rib*.8+.4*noise(N,N,8,3))*np.clip(k,0,1)
for i,(w,l,cu) in enumerate([(.42,.02,.18),(.30,.10,-.22),(.55,.05,.08)]):
    k,h=leaf(w,l,cu); cell(8+i,k,h)
# 11,12 thistledown: seed, stalk, a wheel of silk
for i,(n0,sp) in enumerate([(26,2.5),(19,3.4)]):
    k=np.maximum(ell(0,-.78,.055,.15,0,.12),seg(0,-.66,0,-.02,.012))
    for j in range(n0):
        a=np.pi/2+sp*((j+.5)/n0-.5)*1.25; l=.74*(1+.14*np.sin(j*2.4)); bx,by=l*np.cos(a),l*np.sin(a)*.9-.02
        k=np.maximum(k,seg(0,-.02,bx,by,.011,.006)*.72)
        for q in (-.35,.35):
            for f in (.55,.8): k=np.maximum(k,seg(bx*f,by*f-.02*(1-f),bx*f+.13*np.cos(a+q),by*f+.13*np.sin(a+q),.007,.003)*.5)
    k=np.maximum(k,.16*ell(0,.18,.72,.6,0,.5)); cell(11+i,k)
# 13,14 berries
k=np.zeros((N,N)); h=np.zeros((N,N)); 
for (x,y,r) in [(-.40,-.30,.27),(.05,-.42,.28),(.44,-.24,.26),(-.18,.06,.27),(.27,.12,.27),(.02,.44,.25)]:
    q=np.hypot(X-x,Y-y)/r; m=1-ss(.92,1.02,q); hh=np.sqrt(np.clip(1-q*q,0,1)); h=np.where(m>.5,hh,h); k=np.maximum(k,m)
k=np.maximum(k,seg(.02,.6,.12,.95,.03)); cell(13,k,h*3.2,eq(1-R+.2*noise(N,N,6,6)))
q=R/.62; k=1-ss(.94,1.02,q+.06*(noise(N,N,16,16)-.5)); cell(14,np.maximum(k,seg(.0,.6,.1,.92,.035)),np.sqrt(np.clip(1-q*q,0,1))*4.5)
# 15,16 hand-painted star glints: four and six pulls of a rigger brush
def glint(n,inner,w,rot=0):
    k=np.zeros((N,N))
    for j in range(n):
        a=rot+j*2*np.pi/n; l=(.93 if j%2==0 else inner)*(1+.04*np.sin(j*5.1)); k=np.maximum(k,seg(.03*np.cos(a),.03*np.sin(a),l*np.cos(a),l*np.sin(a),w,.004))
    return np.maximum(k,ell(0,0,.15,.15,0,.3,.3))
cell(15,glint(4,.93,.075),None,np.clip(1-R,0,1)); cell(16,glint(8,.46,.06,.1),None,np.clip(1-R,0,1))
# 17,18 moth of light, wings open and half closed
for i,sq in enumerate([1.0,.55]):
    k=ell(0,0,.06,.34,0,.15)
    for s in (-1,1):
        k=np.maximum(k,.92*ell(s*.42*sq,.24,.44*sq,.27,s*.45,.1,.15)); k=np.maximum(k,.8*ell(s*.30*sq,-.26,.30*sq,.25,-s*.5,.12,.15)); k=np.maximum(k,seg(0,.3,s*.14,.62,.014,.006))
    cell(17+i,k)
# 19 light pool: a glow built from scumbled paint, not a blur
n=noise(N,N,5,16)*.5+noise(N,N,12,12)*.5; gl=np.clip(np.exp(-R*R*4.2)-.015,0,1)*(1-ss(.8,.98,R)); cell(19,gl*(.72+.56*(n-.5)),n*gl*.6,np.clip(.5*n+.5*(1-R),0,1))
# 20 feather
y=X-.12*np.sin(Y*2.2); t=np.clip((Y+.62)/1.5,0,1); wd=.26*np.sin(np.pi*t**.7)**.6; barb=noise(N,N,2,2)
k=(1-ss(-.015,.03,np.abs(y)-wd*(.86+.3*np.sin((Y*1.0-np.abs(y)*1.4)*60)*.16)))*(t>0)*(t<1); k=np.maximum(k,seg(-.05,-.95,-.12*0,.6,.022,.008)); cell(20,k,.5+.5*np.sin((Y-np.abs(y)*1.4)*70)*k)
# 21,22 scumbled mist
for i in range(2):
    n=noise(N,N,10,34)*.6+noise(N,N,3,18)*.4; cell(21+i,(1-ss(.35,.97,np.hypot(X/.98,Y/.62)+.6*(n-.5)))*(.35+.65*n),n*.7,n)
# 23,24 distant bird marks: one flick of the brush each side
def bird(up):
    k=np.zeros((N,N))
    for s in (-1,1):
        pts=[(0,0),(s*.30,.24*up),(s*.62,.20*up),(s*.92,-.10*up)]
        for (a,b),w in zip(zip(pts,pts[1:]),[(.13,.11),(.11,.07),(.07,.012)]): k=np.maximum(k,seg(a[0],a[1],b[0],b[1],w[0],w[1]))
    return np.maximum(k,ell(0,-.02,.12,.18,0,.2))
cell(23,bird(1.6)); cell(24,bird(-1.1))
# 25 lantern flame, 26 spark dash, 27 foam/ink splatter, 28 star with soft paint, 29 snow of light, 30 chirp, 31 solid
cell(25,1-ss(.7,1,np.hypot(X/(.34*np.clip(1.15-Y*.62,.05,2)),(Y+.12)/.82)+.12*(noise(N,N,8,8)-.5)))
cell(26,seg(-.9,0,.55,0,.004,.085),None,np.clip(.5+.5*X,0,1))
k=np.zeros((N,N))
for j in range(26):
    a=rng.uniform(0,6.28); r=rng.random()**.6*.82; k=np.maximum(k,ell(r*np.cos(a),r*np.sin(a),*(rng.uniform(.03,.15,2)*(1.1-r)),rng.uniform(0,3),.12,.3))
cell(27,k)
cell(28,np.maximum(ell(0,0,.34,.34,0,.2,.5),.5*glint(8,.6,.05,.2)),None,np.clip(1-R,0,1))
cell(29,ell(0,0,.7,.5,.3,.25,.7)*(.6+.4*noise(N,N,4,14)))
k=np.zeros((N,N))
for j,r in enumerate((.32,.60,.88)): k=np.maximum(k,(1-ss(.045,.075,np.abs(R-r)*(1.0+.5*np.abs(A)/.8)))*(1-ss(.55,.80,np.abs(A)))*(1-.15*j))
cell(30,k); cell(31,np.ones((N,N)))
hx=np.gradient(G(H,.8),axis=1); hy=-np.gradient(G(H,.8),axis=0)
# bleed colour outwards is not needed: this is data. Pack.
img=np.stack([C,np.clip(.5+hx*5,0,1),np.clip(.5+hy*5,0,1),O],-1)
out='unity/Assets/Resources/Fx/brush.bytes'
Image.fromarray((img*255+.5).astype(np.uint8),'RGBA').save(out,'PNG',optimize=True)
print(os.path.getsize(out)//1024,'kB')
if len(sys.argv)>1:
    n=np.stack([(.5-G(H,.8)*0)+hx*5,.5+hy*5],-1); L=np.clip(.75+(-(n[...,0]-.5)*.9+(n[...,1]-.5)*1.1),0,1.6)
    p=np.stack([C*L*.95+(1-C)*.18,C*L*.72+(1-C)*.2,C*L*.42+(1-C)*.28],-1); Image.fromarray((np.clip(p,0,1)*255).astype(np.uint8)).resize((1400,1400),Image.LANCZOS).save(sys.argv[1])
