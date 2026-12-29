#!/usr/bin/env python3
"""preview.py <Resources/Birds folder> <name> <out.png> [views...]  Software picture of the shipped .bytes, lit about like Bird.shader at dusk."""
import sys, os, struct
import numpy as np
from PIL import Image
D=sys.argv[1]; name=sys.argv[2]; out=sys.argv[3]; views=sys.argv[4:] or ['top','bottom','side','tq','tq2','front']
def read(n):
    d=open(f'{D}/{n}.bytes','rb').read(); nv,ni=struct.unpack_from('<II',d,4); v=np.frombuffer(d,'<f4',nv*12,12).reshape(nv,12).astype(float); t=np.frombuffer(d,'<i4',ni,12+nv*48).reshape(-1,3); return v,t
def tex(n,s,lin=False):
    p=f'{D}/{n}{s}.png'
    if not os.path.exists(p): return None
    a=np.asarray(Image.open(p).convert('RGB')).astype(np.float32)/255
    return a if lin else np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4)
v,t=read(name); P,N,U,part,C=v[:,:3],v[:,3:6],v[:,6:8],v[:,8],v[:,9:]
base=name
col=tex(base,'_col'); nrm=tex(base,'_nrm',True); orm=tex(base,'_orm',True); ext=tex(base,'_ext',True)
print(name,len(P),'verts',len(t),'tris',P.min(0).round(3),P.max(0).round(3))
def rot(ax,a):
    a=np.radians(a); c,s=np.cos(a),np.sin(a)
    return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
# camera looks along -Z of view space: x right, y up, z towards us
V={'top':rot('x',90),'bottom':rot('z',180)@rot('x',-90),'side':rot('y',90),'front':rot('x',10),'tq':rot('x',35)@rot('y',50),'tq2':rot('x',-28)@rot('y',130),'back':rot('x',25)@rot('y',160),'pside':rot('y',90),'pq':rot('x',8)@rot('y',45),'pf':rot('y',10),'pb':rot('x',10)@rot('y',150)}
S=int(os.environ.get('S','620')); Z=float(os.environ.get('Z','1')); light=os.environ.get('L','front')
def smp(T,uv):
    h,w=T.shape[:2]; x=np.clip(uv[:,0]*w-0.5,0,w-1.001); y=np.clip((1-uv[:,1])*h-0.5,0,h-1.001); i=x.astype(int); j=y.astype(int); fx=(x-i)[:,None]; fy=(y-j)[:,None]
    return (T[j,i]*(1-fx)+T[j,i+1]*fx)*(1-fy)+(T[j+1,i]*(1-fx)+T[j+1,i+1]*fx)*fy
def render(R):
    p=P@R.T; n=N@R.T; lo,hi=p.min(0),p.max(0); k=0.92*S/max(hi[0]-lo[0],hi[1]-lo[1])*Z; c=(lo+hi)/2
    if os.environ.get('CX'): c=c+np.array([float(os.environ['CX']),float(os.environ.get('CY','0')),0])
    SS=2; W=S*SS; q=np.stack([(p[:,0]-c[0])*k*SS+W/2,W/2-(p[:,1]-c[1])*k*SS,p[:,2]],1)
    zb=np.full((W,W),-1e9); idb=np.full((W,W),-1); bb=np.zeros((W,W,3))
    a,b,d=q[t[:,0]],q[t[:,1]],q[t[:,2]]; ar=(b[:,0]-a[:,0])*(d[:,1]-a[:,1])-(b[:,1]-a[:,1])*(d[:,0]-a[:,0])
    for i in np.argsort(-np.abs(ar)):
        A=ar[i]
        if abs(A)<1e-9: continue
        # glTF counter clockwise faces us; y was flipped so front is negative
        if A>0: continue
        x0=max(int(min(a[i,0],b[i,0],d[i,0])),0); x1=min(int(max(a[i,0],b[i,0],d[i,0]))+2,W); y0=max(int(min(a[i,1],b[i,1],d[i,1])),0); y1=min(int(max(a[i,1],b[i,1],d[i,1]))+2,W)
        if x0>=x1 or y0>=y1: continue
        X=np.arange(x0,x1)+0.5; Y=np.arange(y0,y1)[:,None]+0.5
        w1=((X-a[i,0])*(d[i,1]-a[i,1])-(Y-a[i,1])*(d[i,0]-a[i,0]))/A; w2=((b[i,0]-a[i,0])*(Y-a[i,1])-(b[i,1]-a[i,1])*(X-a[i,0]))/A; w0=1-w1-w2
        m=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6); z=w0*a[i,2]+w1*b[i,2]+w2*d[i,2]; s=zb[y0:y1,x0:x1]; m&=z>s
        if not m.any(): continue
        s[m]=z[m]; idb[y0:y1,x0:x1][m]=i; bb[y0:y1,x0:x1][m]=np.stack([w0,w1,w2],-1)[m]
    M=idb>=0; ti=t[idb[M]]; w=bb[M][:,:,None]; I=lambda A:(A[ti]*w).sum(1)
    n=I(n); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; uv=I(U); pt=part[ti[:,0]]; o=I(P)
    alb=smp(col,uv) if col is not None else (I(C) if C[0,0]>=0 else np.full((len(uv),3),0.03))
    ao=np.ones(len(uv)); ro=np.full(len(uv),0.5); tr=np.zeros(len(uv)); gl=np.zeros(len(uv))
    if orm is not None: r=smp(orm,uv); ao=r[:,0]; ro=r[:,1]
    if ext is not None: e=smp(ext,uv); tr=e[:,1]; gl=e[:,2]
    if nrm is not None:   # tangent from the mesh
        e1=P[t[:,1]]-P[t[:,0]]; e2=P[t[:,2]]-P[t[:,0]]; d1=U[t[:,1]]-U[t[:,0]]; d2=U[t[:,2]]-U[t[:,0]]; de=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; de=np.where(np.abs(de)<1e-14,1e-14,de)[:,None]
        T=((e1*d2[:,1:]-e2*d1[:,1:])/de)@R.T; B=((e2*d1[:,:1]-e1*d2[:,:1])/de)@R.T; T=T[idb[M]]; B=B[idb[M]]
        T-=n*(T*n).sum(1,keepdims=True); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12; B-=n*(B*n).sum(1,keepdims=True); B/=np.linalg.norm(B,axis=1,keepdims=True)+1e-12
        m=smp(nrm,uv)*2-1; n=T*m[:,:1]+B*m[:,1:2]+n*np.maximum(m[:,2:],0.2); n/=np.linalg.norm(n,axis=1,keepdims=True)
    nv=np.clip(n[:,2],0,1); 
    Ls=np.array([-0.55,0.45,0.75]) if light=='front' else np.array([0.5,0.35,-0.8]); Ls=Ls/np.linalg.norm(Ls)
    sun=np.array([1.55,1.02,0.62])*2.0; zen=np.array([0.30,0.36,0.52]); hor=np.array([0.95,0.62,0.45]); bot=np.array([0.16,0.14,0.16])
    nl=n@Ls; sky=bot+(zen-bot)*(n[:,1:2]*0.5+0.5)
    c=alb*ao[:,None]*(sky*1.1+sun*(np.clip(nl,0,1)[:,None]*0.9))
    H=Ls+np.array([0,0,1]); H/=np.linalg.norm(H); hl=np.clip(n@H,0,1)**(26*(1-ro)+6*ro)
    r=2*n[:,2:]*n-np.array([0,0,1]); env=bot+(hor-bot)*np.clip(r[:,1:2]*1.5+0.6,0,1); env=env+(zen-env)*np.clip(r[:,1:2],0,1)
    fr=0.04+0.96*(1-nv)**5; c+=env*(fr*(1-ro)*0.9)[:,None]*ao[:,None]+sun*(hl*0.05*(1-ro))[:,None]*ao[:,None]*(nl>0)[:,None]
    if os.environ.get('SHEEN','1')=='1' and name.startswith('starling'):
        def sheen(h):
            h=(h%1)*4; k=np.array([[.42,.12,.80],[.05,.48,.55],[.12,.62,.26],[.80,.44,.12],[.42,.12,.80]]); i=np.minimum(h.astype(int),3); f=(h-i)[:,None]; return k[i]*(1-f)+k[i+1]*f
        wing=(pt==1)|(pt==5); tail=pt==2; al=o[:,2] if not name.endswith('perch') else -0.30+0.56*np.clip(o[:,1]*0.75+o[:,2]*0.35+0.12,0,1); head=np.clip((al-0.115)/0.045,0,1); head=head*head*(3-2*head)*(~wing&~tail)
        sh=sheen(head*0.74+wing*0.46+tail*0.52+(1-head)*(~wing&~tail)*0.10+nv*0.30+al*0.25)*(1-0.68*wing)[:,None]*(1-0.5*tail)[:,None]*((pt<2.5)|(pt==5))[:,None]
        gz=0.16+0.84*(1-nv)**1.6; c+=sh*(env*(gz*0.40)[:,None]+(sun*0.15+env*0.25)*hl[:,None])*ao[:,None]*(0.55+0.45*(1-ro))[:,None]
    if light!='front':
        b=np.clip(-Ls[2],0,1)**4; c+=np.array([0.040,0.018,0.0075])*sun*4*(tr*(0.1+1.5*b))[:,None] if name.startswith(('starling','jackdaw','swift','rose')) else (alb*0.30+[0.02,0.009,0.004])*sun*2*(tr*(0.1+1.5*b))[:,None]
        c+=(sun*0.5+hor*0.3)*((1-nv)**3.2*np.clip(0.55+nl*0.7,0,1)*ao)[:,None]
    im=np.zeros((W,W,3)); yy=np.linspace(0,1,W)[:,None,None]; im[:]=(np.array([0.42,0.40,0.46])*(1-yy)+np.array([0.80,0.58,0.42])*yy) if light!='front' else np.array([0.30,0.31,0.33])
    im[M]=c; a=2.51;b_=0.03;c_=2.43;d_=0.59;e_=0.14; im=np.clip((im*(a*im+b_))/(im*(c_*im+d_)+e_),0,1); im=np.where(im<=0.0031308,im*12.92,1.055*im**(1/2.4)-0.055)
    im=im.reshape(S,SS,S,SS,3).mean((1,3)); return (im*255).astype(np.uint8)
ims=[render(V[x]) for x in views]; nc=min(3,len(ims)); rows=[np.concatenate(ims[i:i+nc]+[np.zeros_like(ims[0])]*(nc-len(ims[i:i+nc])),1) for i in range(0,len(ims),nc)]
Image.fromarray(np.concatenate(rows,0)).save(out)
