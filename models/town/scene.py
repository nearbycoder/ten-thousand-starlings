"""scene.py VH X OUT.png : a look at the finished act without Unity. VH is how many metres high the view is, X where it looks.
Ground, water and cards are laid strictly far to near (tools/cards.py's own scene lays the ground over everything), with the act's lamps."""
import sys,os,json,math,cv2,numpy as np; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../tools')); import cards
from cards import *
def run(act,vh,cx,W=960,H=540):
    look=LOOK[act]; d=json.load(open(os.path.join(ACTS,act+".json"))); dist=vh*1.866; ppu=H/vh; ey=vh*.5-min(2.2,vh*.12); _cache={}
    img=skyimg(W,H,look,H*.52); fogc=np.array(look[2],np.float32)*.92; wat=np.array(look[7],np.float32); inst=[]
    for l in d["layers"]:
        n=max(1,int(l.get("repeat",0) or 0)); st=l["w"]+l.get("gap",0); lo,hi=0,n
        if n>1 and l["z"]>90: hi=n+4; lo=-4
        for i in range(lo,hi): inst.append((l["z"],l["x"]+i*st,l,bool(l.get("flip"))^(i%2!=0)))
    inst.sort(key=lambda t:-t[0]); refl=img[::-1].copy()
    def draw(dst,z,x,l,fl,mirror):
        q=load(l["card"])
        if q is None or dist+z<.5: return
        c,n,e=q; s=ppu*dist/(dist+z); w=l["w"]*s; h=w*c.shape[0]/c.shape[1]; sx=W/2+(x-cx)*s-w/2
        if sx>W or sx+w<0 or w<2: return
        yb=H*.5-(l["y"]-ey)*s; iw,ih=max(1,round(w)),max(1,round(h)); key=(l["card"],iw,ih,fl,l.get("tint"))
        if iw>6000 or ih>6000: return
        if key not in _cache:
            it=cv2.INTER_AREA if iw<c.shape[1] else cv2.INTER_LINEAR; f=lambda m: cv2.resize(np.ascontiguousarray(m[:,::-1] if fl else m),(iw,ih),interpolation=it); C=f(c); L=light(C,f(n),f(e),look,fl,hexcol(l.get("tint")),l.get("glow",1))
            # the game's lamps on the picture
            X=(np.arange(iw)+.5)/iw*l["w"]+x-l["w"]/2; Y=l["y"]+(1-(np.arange(ih)+.5)/ih)*l["w"]*c.shape[0]/c.shape[1]; al=linear(C[...,:3])
            ps=sorted(d.get("lamps",[]),key=lambda p: max(0,math.hypot(p["x"]-x,p["y"]-l["y"]-h/s/2)-max(w,h)/s/2)+abs(p["z"]-z)*.8)[:4]
            for p in ps:
                dz=z-p["z"]; r2=((X[None]-p["x"])**2+(Y[:,None]-p["y"])**2+dz*dz)/p["r"]**2; k=np.clip(1-r2,0,1)**2*(1. if dz>-.3 else .15); L=L+al*np.array((1.5,.72,.26),np.float32)*(k*1.6).astype(np.float32)[...,None]
            _cache[key]=(L,C[...,3:])
        L,a=_cache[key]; f=min(1-math.exp(-max(0,z+dist*.25)*float(look[8])),.93); L=L*(1-f)+fogc*f; dark=.74 if z<-.5 else 1; L=L*dark
        if mirror: L,a=L[::-1],a[::-1]; yt=H*.5+(l["y"]+ey)*s
        else: yt=yb-ih
        x0,y0=int(round(sx)),int(round(yt)); xa,ya=max(0,-x0),max(0,-y0); xb,y2=min(iw,W-x0),min(ih,H-y0)
        if xb<=xa or y2<=ya: return
        S=dst[y0+ya:y0+y2,x0+xa:x0+xb]; A=a[ya:y2,xa:xb]; S[:]=S*(1-A)+L[ya:y2,xa:xb]*A
    for z,x,l,fl in inst:
        if z>=-1: draw(refl,z,x,l,fl,True)
    rng=np.random.default_rng(3); jit=rng.normal(0,1,H)
    zof=lambda y,lev: ppu*dist*(ey-lev)/max(y-H*.5,1e-3)-dist
    G=[g for g in d.get("grounds",[])]; T={}
    for g in G:
        b=os.path.join(CARDS,g["tex"]+"_col.png")
        if os.path.exists(b): T[g["tex"]]=(linear(cv2.cvtColor(cv2.imread(b,-1),cv2.COLOR_BGRA2RGBA).astype(np.float32)[...,:3]/255),cv2.cvtColor(cv2.imread(b.replace("_col","_nrm"),-1),cv2.COLOR_BGRA2RGBA).astype(np.float32)/255)
    def planes(far,near):
        for y in range(H//2+1,H):
            z=zof(y+.5,0)
            if near<z<=far:
                u=(y-H/2)/(H/2); row=np.roll(refl[y],int(jit[y]*(1+5*u)),0); fr=.82-.45*u; img[y]=row*fr*.9+wat*(1-fr)
        for g in G:
            if g["tex"] not in T: continue
            t,n=T[g["tex"]]; N=t.shape[0]
            for y in range(H//2+1,H):
                z=zof(y+.5,g["y"])
                if not (near<z<=far and g["z0"]<=z<=g["z1"]): continue
                s=ppu*dist/(dist+z); wx=cx+(np.arange(W)-W/2)/s; e=np.minimum(np.minimum(wx-g["x0"],g["x1"]-wx),min(z-g["z0"],g["z1"]-z))/max(g.get("edge",1),1e-3); iu,iv=((wx/g["tile"])%1*N).astype(int)%N,int((z/g["tile"])%1*N)%N
                a=np.clip(e+n[iv,iu,3]-.5,0,1)[:,None]; c=t[iv,iu]; ny=n[iv,iu,1]*2-1; L=c*np.array(look[4])*1.3+c*np.array(look[1])*np.clip(.35+ny*.9,0,1)[:,None]*.5; wet=g.get("wet",0)*np.clip(1.4-n[iv,iu,3]*1.1,0,1)[:,None]
                yr=int(H/2+(y-H/2)); m=refl[min(H-1,max(0,yr+int((g["y"])*s)))]; L=L*(1-wet*.7)+m*.6*wet
                for p in d["lamps"]:
                    r2=((wx-p["x"])**2+(z-p["z"])**2+(g["y"]-p["y"])**2)/(p["r"]*1.25)**2; L=L+c*np.array((1.5,.72,.26))*(np.clip(1-r2,0,1)**2)[:,None]*1.6
                img[y]=img[y]*(1-a)+L*a
    last=1e9
    for z,x,l,fl in inst:
        if z<last: planes(last,z); last=z
        draw(img,z,x,l,fl,False)
    planes(last,-dist+.5)
    for p in d.get("lamps",[]):
        s=ppu*dist/(dist+p["z"]); X,Y=W/2+(p["x"]-cx)*s,H*.5-(p["y"]-ey)*s; R=p.get("r",4)*s
        if X<-R or X>W+R: continue
        yy,xx=np.ogrid[0:H,0:W]; r2=((xx-X)**2+(yy-Y)**2)/(R*R+1); img+=np.array((1.5,.72,.26),np.float32)*(np.exp(-r2*5)*.10)[...,None].astype(np.float32)
    g=blur(np.maximum(img-1.0,0),12); return tone(img+g*.6)
vh,x,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]; im=run("town",vh,x); cv2.imwrite(out,(np.clip(im[...,::-1],0,1)*255).astype(np.uint8))
