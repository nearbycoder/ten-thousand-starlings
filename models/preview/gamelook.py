"""gamelook.py out.png act t cellw cols name[@width_m[@z]] ... : cards lit by a numpy port of Shaders/Painted.hlsl (PaintedLightEx) + ACES."""
import sys, os, re, cv2, numpy as np, math
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../unity/Assets/'); C=os.environ.get('CARDS',R+'Resources/Cards/')
def lin(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4).astype(np.float32)
def srgb(x): x=np.clip(x,0,1); return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055).astype(np.float32)
def keys(act):
    s=open(R+'Game/World/ColorScript.cs').read(); b=s[s.index(f'static Light0[] {act}()'):]; b=b[:b.index('return new[]')]
    K=[];cur={}
    for st in re.split(r'var ([a-d]) = ',b)[1:]:
        if len(st)==1: continue
        if not st.startswith('new'): cur=dict(cur)
        for m in re.finditer(r'(?:\b[a-d]\.)?(\w+) = (C\("(\w+)"(?:, ([\d.]+)f)?\)|(-?[\d.]+)f?)',st):
            k=m.group(1)
            if m.group(3): v=int(m.group(3),16); cur[k]=lin(np.array([(v>>16&255)/255,(v>>8&255)/255,(v&255)/255],np.float32))*float(m.group(4) or 1)
            else: cur[k]=float(m.group(5))
        K.append(dict(cur))
    return K
def at(act,t):
    K=keys(act); T=[k.get('T',0) for k in K]; i=max(0,min(len(K)-2,np.searchsorted(T,t,'right')-1)); u=min(max((t-T[i])/(T[i+1]-T[i]),0),1); u=u*u*(3-2*u)
    o={k:K[i][k]*(1-u)+K[i+1].get(k,K[i][k])*u for k in K[i]}
    if K[i].get('Moon',0)!=K[i+1].get('Moon',0): o={**o,**{k:K[0 if u<.42 else i+1][k] for k in('SunEl','SunAz')}}
    return o
def load(n):
    b=C+n; c=cv2.cvtColor(cv2.imread(b+'_col.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32)/255
    m=cv2.cvtColor(cv2.imread(b+'_nrm.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32)/255; e=cv2.cvtColor(cv2.imread(b+'_ext.png',-1),cv2.COLOR_BGR2RGB).astype(np.float32)/255
    return c,m,cv2.resize(e,(c.shape[1],c.shape[0]))
def pre(x,a,w,h): return cv2.resize(x*a[...,None],(w,h),interpolation=cv2.INTER_AREA)
def sun(L):
    az,el=math.radians(L.get('SunAz',0)),math.radians(L['SunEl']); q=np.array([math.tan(az),math.tan(el)/math.cos(az),1.]); return (q/np.linalg.norm(q)).astype(np.float32)
def shade(c,m,e,L,z=20.,flip=False,fog=True,tint=None,dist=40.):
    alb=lin(c[...,:3])*(1 if tint is None else tint); nx=m[...,0]*2-1; ny=m[...,1]*2-1; nz=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1))+.05
    if flip: nx=-nx
    N=np.dstack([nx,ny,-np.maximum(nz,.05)]); N/=np.linalg.norm(N,axis=2,keepdims=True); r=m[...,2]; ao=m[...,3]; tr=e[...,1]; em=e[...,0]
    V=np.array([0,0,-1.],np.float32); S=sun(L); sat=lambda x:np.clip(x,0,1); sc=L['Sun']; hor=L['Hor']
    nl=N@S; dif=sat(nl*.78+.22)**2; sky=(L['AmbBot']+(L['AmbTop']-L['AmbBot'])*(N[...,1:2]*.5+.5))*ao[...,None]
    G=np.array([S[0]*1.6+1e-4,S[1]*.6+.55,-.45]); G/=np.linalg.norm(G); rake=sat(N@G.astype(np.float32))**2
    out=alb*(sky+sc*((dif*ao+rake*.20*ao)[...,None])); back=sat(-(V@S)*.5+.5)**2
    out+=(alb*.75+alb*alb*1.2)*sc*(tr*(.16+.5*back*back))[...,None]
    Hh=S+V; Hh/=max(np.linalg.norm(Hh),1e-5); a=np.maximum(r*r,.02); nh=sat(N@Hh); dn=nh*nh*(a*a-1)+1; D=a*a/(dn*dn*3.14159); nv=sat(N@V); fre=(1-nv)**4
    out+=sc*(np.minimum(D,12)*(.04+.5*fre)*sat(nl))[...,None]+hor*((1-r)**2*(.04+.6*fre)*ao)[...,None]
    rim=(1-nv)**3*sat(.45+nl*.8); out+=(sc*.42+hor*.28)*rim[...,None]*(.22+alb)*(.4+.6*ao)[...,None]
    out+=(em*L.get('Lamps',1)*3.2)[...,None]*np.array([1.05,.7,.36])*(alb/np.maximum(alb.max(2,keepdims=True),.12)*.75+.25)
    if fog: f=min(1-math.exp(-max(0,z-L['FogStart'])*L['FogDens']*.9),L['FogMax']); out=out*(1-f)+L['Fog']*f
    return out.astype(np.float32)
def aces(x,ex=1.):
    x=np.maximum(x,0)*ex*.8; a=np.array([[.59719,.35458,.04823],[.076,.90834,.01566],[.0284,.13383,.83777]],np.float32); b=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]],np.float32)
    v=x@a.T; v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081); return srgb(v@b.T)
def skybg(w,h,L,hy):
    y=np.arange(h,dtype=np.float32); t=np.clip((hy-y)/max(hy,1),0,1)[:,None]; g=np.where(t<.4,L['Hor']*(1-t/.4)+L['Mid']*t/.4,L['Mid']*(1-(t-.4)/.6)+L['Zen']*(t-.4)/.6); return g[:,None,:].repeat(w,1).astype(np.float32)
if __name__=='__main__':
    out,act,t,cw,cols=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); L=at(act,t); cells=[]
    for s in sys.argv[6:]:
        q=s.split('@'); n=q[0]; z=float(q[1]) if len(q)>1 else 20.
        c,m,e=load(n); h,w=c.shape[:2]; k=min(cw/w,cw*.66/h,1.); W,H=max(4,int(w*k)),max(4,int(h*k)); a=cv2.resize(c[...,3],(W,H),interpolation=cv2.INTER_AREA); A=np.maximum(a,1e-3)[...,None]
        # as the sampler does: straight-alpha mips of each map
        rs=lambda x:cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA); L0=shade(np.dstack([rs(c[...,:3]),a]),rs(m),rs(e),L,z)
        ch=int(cw*.66)+20; bg=skybg(cw,ch,L,ch*.9); x=(cw-W)//2; y=ch-10-H; hard=np.clip((a-.42)/.5+.5,0,1)[...,None]; bg[y:y+H,x:x+W]=bg[y:y+H,x:x+W]*(1-hard)+L0*hard
        im=(aces(bg,L['Exposure'])[...,::-1]*255).astype(np.uint8).copy(); cv2.putText(im,n,(4,14),cv2.FONT_HERSHEY_SIMPLEX,.42,(255,255,255),1,cv2.LINE_AA); cells.append(im)
    rows=[cells[i:i+cols] for i in range(0,len(cells),cols)]; cv2.imwrite(out,np.concatenate([np.concatenate(r+[np.zeros_like(cells[0])]*(cols-len(r)),1) for r in rows],0)); print(out)
