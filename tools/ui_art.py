# Paints the flat paper and brush pictures the interface uses (torn notebook corner, notebook page, brush stroke). No photographs, no fonts.
#   ~/venv/bin/python tools/ui_art.py
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1, distance_transform_edt as DT
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','unity/Assets/Resources/UI'); rng=np.random.default_rng(1971)
def noise(h,w,s,o=5,a=1.0):
    z=np.zeros((h,w))
    for i in range(o):
        sc=s/2**i
        if sc<.6: break
        n=G(rng.standard_normal((h,w)),(sc,sc*a),mode='wrap'); z+=n/n.std()*.55**i
    return z/z.std()
def line(n,s,o=6):
    z=np.zeros(n)
    for i in range(o):
        q=G1(rng.standard_normal(n),max(.6,s/2.2**i),mode='wrap'); z+=q/q.std()*.52**i
    return z/z.std()
def paper(h,w,rule=0,margin=0,top=0):
    base=np.array([.905,.862,.758]); warm=np.array([.80,.70,.52]); c=np.ones((h,w,3))*base
    fib=noise(h,w,2.2,2,4)*.5+noise(h,w,2.2,2,.25)*.5; big=noise(h,w,h/5,4)
    c+=(fib*.010)[...,None]+(big*.016)[...,None]
    fox=np.clip(noise(h,w,h/9,5)-1.35,0,1); c=c*(1-fox[...,None]*.22)+warm*fox[...,None]*.22
    specks=(G((rng.random((h,w))>.99985).astype(float),1.0)*7).clip(0,1); c-=specks[...,None]*np.array([.16,.20,.24])
    if rule:
        for y in range(top,h,rule):
            wob=line(w,300,3)*.7
            yy=np.arange(h)[:,None]; d=np.abs(yy-(y+wob)); ink=np.exp(-(d/1.15)**2)*(.75+.25*np.clip(noise(1,w,14,2)+.6,0,1)); c-=ink[...,None]*np.array([.23,.15,.045])*.95
    if margin:
        xx=np.arange(w)[None]; wob=line(h,300,3)[:,None]*.7
        for off in (0,7):
            ink=np.exp(-((xx-(margin+off+wob))/1.1)**2); c-=ink[...,None]*np.array([.06,.27,.24])*.7
    return c
def finish(c,m,core,name,sh=(10,14),soft=16,relief=1.0):
    # m: coverage. core: the white torn fibre edge
    h,w=m.shape; c=c*(1-core[...,None]*.75)+np.array([.975,.955,.905])*core[...,None]*.75
    hgt=G(m,2.2)+core*-.25+G(rng.standard_normal((h,w)),1.0)*.03; gy,gx=np.gradient(hgt); lit=np.clip(-gx*.7-gy*1.0,-.5,.5); c=c*(1-lit[...,None]*.55*relief)
    s=np.roll(np.roll(G(m,soft),sh[1],0),sh[0],1); s[:sh[1]]=s[sh[1]] if m[0].mean()>.4 else 0; s[:,:sh[0]]=s[:,sh[0]:sh[0]+1] if m[:,0].mean()>.4 else 0
    a=m+(1-m)*s*.62; col=c*m[...,None]+np.array([.07,.045,.07])*(1-m[...,None]); a_=np.maximum(a,1e-4)[...,None]
    rgb=(c*m[...,None]+np.array([.07,.045,.07])*((1-m)*s*.62)[...,None])/a_
    im=np.dstack([np.clip(rgb,0,1),np.clip(a,0,1)]); Image.fromarray((im*255+.5).astype(np.uint8)).save(os.path.join(OUT,name),optimize=True); print(name,w,h)
def torn(h,w,l,t,r,b,rough=(8,8,8,8),bite=7):
    # signed insides, each edge has its own wander. returns mask and white core
    yy,xx=np.mgrid[0:h,0:w].astype(float); fuzz=noise(h,w,3.0,3)*1.6
    L=xx-(l+line(h,60)[:,None]*rough[0]); T=yy-(t+line(w,60)[None]*rough[1]); R=(w-r+line(h,60)[:,None]*rough[2])-xx; B=(h-b+line(w,60)[None]*rough[3])-yy
    return L,T,R,B,fuzz
# ---- corner: glued to the top left of the screen, torn on the right and along the bottom
h,w=600,1100; L,T,R,B,fz=torn(h,w,-60,-60,74,84,(0,0,13,11)); yy,xx=np.mgrid[0:h,0:w].astype(float)
R=R+(yy/h)**2*-46; B=B-(xx/w)**3*70; d=np.minimum(R,B)-np.exp(-((R-B)/60)**2)*24; m=np.clip((d+fz)/1.6,0,1)
core=np.clip(1-(d+fz*2.4-2)/np.maximum(5,9+2*noise(h,w,24,3)),0,1)*m
c=paper(h,w,rule=92,margin=0,top=112); curl=np.clip(1-d/150,0,1)**2*np.clip((xx/w+yy/h)-.9,0,1); c=c*(1-curl[...,None]*.30)+curl[...,None]*.05
finish(c,m,core,'corner.png',(9,13),17)
# ---- page: a nine-slice sheet, ripped out along the top where the wire was
h=w=1024; L,T,R,B,fz=torn(h,w,40,58,42,48,(1.5,9,1.8,2.2)); yy,xx=np.mgrid[0:h,0:w].astype(float)
d=np.minimum(np.minimum(L,R),np.minimum(T,B)); m=np.clip((d+fz*.7)/1.6,0,1)
for i in range(12):
    x=40+(w-82)*(i+.5)/12+rng.normal(0,1.2); y=96+rng.normal(0,.8); e=np.hypot(xx-x,(yy-y)*1.0); hole=np.clip((e-12.5+fz*.4)/1.5,0,1); slit=np.clip((np.abs(xx-x-(yy-y)*.12)-1.6-fz*.8)/1.4,0,1) if i%3 else np.ones_like(m); slit=np.where(yy<y,slit,1); m=m*hole*slit
core=np.clip(1-(T+fz*2.4-1)/np.maximum(5,9+2*noise(h,w,24,3)),0,1)*m
finish(paper(h,w),m,core,'page.png',(7,13),20,.8)
# ---- slip: a small label torn all round (hints, prices, postcards' captions)
h,w=240,640; L,T,R,B,fz=torn(h,w,26,24,28,34,(5,5,6,6)); d=np.minimum(np.minimum(L,R),np.minimum(T,B)); m=np.clip((d+fz)/1.6,0,1); core=np.clip(1-(d+fz*2-1)/7,0,1)*m
finish(paper(h,w),m,core,'slip.png',(5,8),10)
# ---- stroke: one loaded brush stroke, neutral so code can tint it
h,w=300,1200; yy,xx=np.mgrid[0:h,0:w].astype(float); v=(yy-h/2)/(h*.36)+G1(line(w,260,3),8)[None]*.05
str_=G1(rng.standard_normal((h,1)),1.6,axis=0); str_/=str_.std(); lng=G1(G1(rng.standard_normal((h,w)),130,axis=1),1.3,axis=0); lng/=lng.std(); br=str_*.45+lng*.75; ends0=64+np.abs(noise(h,1,7,3))*22+v**2*46; ends1=w-(50+np.abs(noise(h,1,4,4))*70+v**2*60)
m=np.clip((1-np.abs(v)+br*.035)*16,0,1)*np.clip((xx-ends0)/7,0,1)*np.clip((ends1-xx)/30,0,1); dry=np.clip((xx-w*.52)/(w*.44),0,1)**1.4; m*=np.clip(1-(dry*1.9-.75-br*.42)*2.2,0,1)
hg=G(br*.55+noise(h,w,3,3,18)*.35,.8)+G(m,5)*2.2; gy,gx=np.gradient(hg); lit=np.clip(.90-gy*.42-gx*.2+br*.015,.66,1.0); a=m
im=np.dstack([lit,lit,lit,a]); s=np.roll(G(m,8),7,0)*.4; al=a+(1-a)*s; rgb=np.where(a[...,None]>.001,(im[...,:3]*a[...,None]+.05*((1-a)*s)[...,None])/np.maximum(al,1e-4)[...,None],.05)
Image.fromarray((np.dstack([np.clip(rgb,0,1),np.clip(al,0,1)])*255+.5).astype(np.uint8)).save(os.path.join(OUT,'stroke.png'),optimize=True); print('stroke.png')
