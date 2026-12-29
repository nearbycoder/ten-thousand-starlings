# Paints the five postcards of the Roost from the game's own card pictures (Resources/Cards/<act>), a sky, some water and a flock.
#   python tools/postcards.py [act ...]      writes Resources/UI/post_<act>.png. Run again when an act gets new cards.
import numpy as np, os, sys, json
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as G
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); C=R+'/unity/Assets/Resources/Cards/'; OUT=R+'/unity/Assets/Resources/UI/'; W,H=768,512
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])
A={ # sky stops (top to horizon), sun (x, y, r, colour), water, horizon height, cards: name, x centre, base y (0 horizon, + down), width, haze 0..1
 'marsh':dict(sky=['4a5d78','7f8194','d69a86','f7c68c','ffe0a4'],sun=(.30,.055,.045,'fff0c4'),water='6f7480',hz=.64,cards=[('hills',.5,.0,1.25,.80),('treeline',.72,.005,.62,.62),('church',.33,.005,.22,.55),('windmill',.73,.02,.27,.32),('sails',.73,-.06,.24,.30),('boathouse',.93,.05,.24,.12),('pier_end',.12,.09,.44,.04),('boat_a',.55,.10,.13,.05),('reeds_b',.95,.37,.30,0),('reeds_a',.05,.40,.36,0)],flock=(.52,.26,.30)),
 'town':dict(sky=['2c2b4a','55476e','96647a','e59a5c','ffcc7e'],sun=(.64,.03,.035,'ffe2a0'),water='3c3448',hz=.70,cards=[('hills',.5,.0,1.3,.75),('gasometer',.13,.0,.24,.55),('mill',.90,.0,.26,.5),('church',.76,.0,.15,.45),('viaduct',.28,.015,.40,.34),('viaduct',.66,.015,.40,.34),('train',.5,-.262,.48,.25),('rooftops',.86,.03,.42,.18),('terrace',.10,.06,.52,.03),('lamp',.44,.11,.045,0),('narrowboat',.70,.16,.40,0)],flock=(.46,.24,.30)),
 'coast':dict(sky=['20253f','333c58','4d5a70','a8a272','f4dd72'],sun=(.36,.02,.03,'fff2a0'),water='2a5a60',hz=.60,cards=[('cloud_wall',.30,.02,.95,.10),('cloud_roll',.75,.0,.80,.30),('head_a',.80,.0,.55,.6),('cliff_a',.90,.02,.44,.25),('stack',.66,.015,.17,.3),('pier',.20,.05,.40,.08),('boat_b',.50,.07,.09,.05),('boat_a',.62,.16,.15,0),('wave_a',.30,.30,.6,0)],flock=(.42,.24,.36)),
 'city':dict(sky=['0c1236','1a2560','344584','7a5a86','e08a62'],sun=None,water='141a3c',hz=.70,cards=[('power',.07,.0,.17,.6),('sky1a',.30,.0,.26,.66),('glassa',.66,.0,.095,.5),('glassb',.76,.0,.095,.5),('deco',.52,.01,.105,.36),('hotel',.20,.02,.16,.24),('susp',.60,.03,.70,.2),('crane',.93,.03,.14,.1),('warehouse',.90,.05,.25,.05)],flock=(.40,.20,.42)),
 'crossing':dict(sky=['080d28','101c44','203a68','3f6488','9fb8c8'],sun=(.60,.42,.042,'f4f6f2'),water='10284a',hz=.60,cards=[('ferry',.30,.05,.42,.10),('trawler',.84,.03,.13,.25),('buoy',.72,.16,.06,0)],flock=(.44,.22,.40)),
}
def noise(rng,h,w,sy,sx): n=G(rng.standard_normal((h,w)),(sy,sx),mode='wrap'); return n/n.std()
def strokes(rng,im,n,ln,wd,ang,jit,seed_dir=None):
    # repaint a picture with loose brush strokes that take their colour from it
    h,w=im.shape[:2]; o=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(o,'RGBA')
    for _ in range(n):
        x,y=rng.random()*w,rng.random()*h; a=ang(x/w,y/h)+rng.normal(0,jit); l=ln*(.5+rng.random()); c=im[min(h-1,int(y)),min(w-1,int(x))]*(1+rng.normal(0,.045))+rng.normal(0,.008,3); c=tuple(int(v*255) for v in np.clip(c,0,1)); dx,dy=np.cos(a)*l/2,np.sin(a)*l/2; ww=wd*(.5+rng.random())
        d.line([(x-dx,y-dy),(x+dx,y+dy)],fill=c+(200,),width=max(1,int(ww)))
    return np.asarray(o.filter(ImageFilter.GaussianBlur(.5)))/255.
def paint(act):
    p=A[act]; rng=np.random.default_rng(hash(act)%1000 if 0 else sum(map(ord,act))); yy,xx=np.mgrid[0:H,0:W]/np.array([H,W])[:,None,None]; hz=p['hz']; st=[hx(s) for s in p['sky']]
    v=np.clip(yy/hz+noise(rng,H,W,14,70)*.022,0,.9999)*(len(st)-1); i=v.astype(int); f=(v-i)[...,None]; S=np.array(st); im=S[i]*(1-f)+S[np.minimum(i+1,len(st)-1)]*f
    cl=np.clip(noise(rng,H,W,9,60)*.6+noise(rng,H,W,26,120)*.8-.35,0,1)[...,None]*np.clip(1.2-abs(yy/hz-.55)*1.6,0,1)[...,None]; im=im*(1-cl*.38)+(S[1]*.7+S[-2]*.35)*cl*.38
    if p['sun']: sx,sy,sr,sc=p['sun']; sc=hx(sc); d=np.hypot((xx-sx)*W/H,yy-(hz-sy)); im+=np.exp(-(d/.22)**1.2)[...,None]*sc*.42; m=np.clip((sr-d)*H/2.2,0,1)[...,None]*(yy<hz)[...,None]
    im=strokes(rng,im,2600,46,9,lambda x,y:.12*np.sin(x*5+y*3),.16)
    if p['sun']: im=im*(1-m)+sc*m
    fog=S[-1]*.75+S[-2]*.25; back=hx({'marsh':'2a2a32','town':'221d2c','coast':'1b2632','city':'0d1230','crossing':'0b1226'}[act]); n=0
    for name,cx,by,cw,haze in p['cards']:
        base=C+act+'/'+name
        if not os.path.exists(base+'_col.png'): continue
        n+=1; c=Image.open(base+'_col.png').convert('RGBA'); w=max(4,int(cw*W)); h=max(4,int(w*c.height/c.width)); c=np.asarray(c.resize((w,h),Image.LANCZOS))/255.; e=np.zeros((h,w))
        if os.path.exists(base+'_ext.png'): e=np.asarray(Image.open(base+'_ext.png').convert('RGB').resize((w,h),Image.LANCZOS))[...,0]/255.
        x0=int(cx*W-w/2); y0=int((hz+by)*H)-h; X0,X1=max(0,x0),min(W,x0+w); Y0,Y1=max(0,y0),min(H,y0+h)
        if X1<=X0 or Y1<=Y0: continue
        s=(slice(Y0-y0,Y1-y0),slice(X0-x0,X1-x0)); a=c[...,3][s][...,None]; col=c[...,:3][s]*.42+back*.55; col=col*(1-haze*.62)+fog*haze*.62; al=c[...,3]; rim=np.clip(al-np.roll(np.roll(al,3,0),2 if (p['sun'] or (0,))[0]<cx else -2,1),0,1)[s][...,None]; col=col+rim*fog*.55; em=np.clip(e[s]*1.6,0,1)[...,None]; col=col*(1-em)+hx('ffc873')*em*1.05
        im[Y0:Y1,X0:X1]=im[Y0:Y1,X0:X1]*(1-a)+col*a; gl=np.zeros((H,W)); gl[Y0:Y1,X0:X1]=(e[s]*c[...,3][s]); im+=(G(gl,7)*1.0+G(gl,22)*1.2)[...,None]*hx('ff9c48')*.55
    # flock: a long comma of birds with a dense heart
    fx,fy,fs=p['flock']; fl=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(fl)
    for k in range(2600 if act!='marsh' else 900):
        u=rng.random(); r=np.sin(u*np.pi)**1.3; q=rng.normal(0,.35); X=(fx+(u-.5)*fs*1.5)*W*2; Y=(fy+np.sin(u*5+.6)*fs*.30+q*fs*.30*r)*H*2; s=rng.uniform(1.6,3.6); a=rng.normal(0,.4); d.line([(X-s*np.cos(a),Y-s*np.sin(a)-s*.4),(X,Y),(X+s*np.cos(a),Y+s*np.sin(a)-s*.4)],fill=int(rng.uniform(150,255)),width=2)
    fl=np.asarray(fl.resize((W,H),Image.LANCZOS))[...,None]/255.; im=im*(1-fl*.93)+hx('17131f')*fl*.93
    # water: the picture again, upside down, broken into level strokes
    hy=int(hz*H); dep=H-hy; src=im[max(0,hy-dep*2):hy][::-1]; src=np.asarray(Image.fromarray((np.clip(src,0,1)*255).astype(np.uint8)).resize((W,dep),Image.BILINEAR))/255.; t=np.linspace(0,1,dep)[:,None]; sh=(noise(rng,dep,W,1.2,24)*(3+16*t)).astype(int); ix=np.clip(np.arange(W)[None]+sh,0,W-1); wt=src[np.arange(dep)[:,None],ix]; wt=wt*(.80-.34*t[...,None])+hx(p['water'])*(.16+.30*t[...,None])
    if p['sun'] and act in('crossing','marsh','coast'): sx=p['sun'][0]; g=np.exp(-((np.arange(W)[None]/W-sx)/(.03+.06*t))**2)*np.clip(noise(rng,dep,W,1.0,16)*.6+.55,0,1.3)*(1-.35*t); wt+=g[...,None]*hx(p['sun'][3])*.62
    front=im.copy(); im[hy:]=wt; im[hy:]=strokes(rng,im[hy:],1500,54,4,lambda x,y:0,.03)
    for name,cx,by,cw,haze in p['cards']: # what stands in front of the water line goes back on top
        if by<=.0: continue
        base=C+act+'/'+name
        if not os.path.exists(base+'_col.png'): continue
        c=Image.open(base+'_col.png').convert('RGBA'); w=max(4,int(cw*W)); h=max(4,int(w*c.height/c.width)); al=np.asarray(c.resize((w,h),Image.LANCZOS))[...,3]/255.; x0=int(cx*W-w/2); y0=int((hz+by)*H)-h; X0,X1=max(0,x0),min(W,x0+w); Y0,Y1=max(hy,y0),min(H,y0+h)
        if X1>X0 and Y1>Y0: a=al[Y0-y0:Y1-y0,X0-x0:X1-x0][...,None]; im[Y0:Y1,X0:X1]=im[Y0:Y1,X0:X1]*(1-a)+front[Y0:Y1,X0:X1]*a
    if n==0: return print(act,'has no cards yet')
    # relief of the paint, varnish, and a little less black
    lum=G(im.mean(2),.9)+noise(rng,H,W,.8,2.4)*.012; gy,gx=np.gradient(lum); im=im*(1+np.clip(-gx*1.6-gy*2.2,-.16,.18)[...,None]); im=np.clip(im,0,1.3); im=im/(1+.12*im)*1.10; im=.022+.978*np.clip(im,0,1); im=np.clip(im+(im-im.mean(2,keepdims=True))*.10,0,1)
    Image.fromarray((im*255).astype(np.uint8)).resize((576,384),Image.LANCZOS).save(OUT+'post_%s.png'%act,optimize=True); print(act,n,'cards')
for a in (sys.argv[1:] or A): paint(a)
