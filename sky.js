// The painting behind the page. Strokes are laid down once, each remembering where its brush was dipped; every repaint asks those points for their colour.
// So a stroke is always one flat dab of paint, whatever the hour, and its ridges catch the sun.
const VS = `#version 300 es
in vec2 p;out vec2 uv;void main(){uv=p*.5+.5;gl_Position=vec4(p,0,1);}`;
const STROKE_VS = `#version 300 es
in vec2 p;in vec4 a;in vec4 b;uniform vec2 px;out vec2 q;flat out vec4 o;flat out float ln;
void main(){q=p;o=vec4(a.xy,b.y,b.z);ln=a.z/a.w;float c=cos(b.x),s=sin(b.x);vec2 r=vec2(p.x*a.z,p.y*a.w);float bend=(p.x*p.x-.4)*b.w*a.z;r.y+=bend;vec2 w=vec2(r.x*c-r.y*s,r.x*s+r.y*c);gl_Position=vec4((a.xy+w*vec2(px.y/px.x,1.))*2.-1.,0,1);}`;
const STROKE_FS = `#version 300 es
precision highp float;in vec2 q;flat in vec4 o;flat in float ln;out vec4 c;
float h(float n){return fract(sin(n*91.7)*4375.85);}float n1(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return mix(h(i),h(i+1.),f);}
void main(){float s=o.z*137.,v=q.y*6.+s,b=n1(v*1.6)*.6+n1(v*4.3+q.x*.6)*.4,u=q.x*.5+.5,rag=.05+.42*n1(v*1.9+7.);
if(q.x>1.-rag*.75||q.x<-1.+rag*.25)discard;if(abs(q.y)>.8+.2*n1(q.x*2.4*ln*.3+s))discard;if(b<(u-.62)*1.25)discard;
float side=smoothstep(.45,.86,abs(q.y))*.34,hgt=.22+b*.5*(1.-u*.35)+side+smoothstep(.82,1.,1.-abs(q.x+.86)*5.)*.2;c=vec4(o.xy,clamp(hgt,0.,1.),o.z);}`;
const SCENE_FS = `#version 300 es
precision highp float;in vec2 uv;out vec4 o;uniform sampler2D st;uniform vec2 px;uniform float T,travel,reveal,HZ;uniform vec3 hor,mid,zen,sun,cloud,land,wat;uniform vec4 orb;uniform vec4 lum;
// orb: sun or moon x, y, glow, disc. lum: window light, cloud cover, mist, stars
float h1(float n){return fract(sin(n*127.1)*43758.5453);}float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+vec2(17.3,9.1);a*=.5;}return s;}
float win(float X,float a,float b){return smoothstep(a,a+.25,X)*smoothstep(b,b-.25,X);}
float roofs(float X,float cw,float lo,float hi){float i=floor(X/cw),f=fract(X/cw),r=h1(i+3.);float w=lo+(hi-lo)*r;return w+(h1(i+9.)>.35?(.5-abs(f-.5))*cw*.85:0.);}
float towers(float X){float i=floor(X/.085),r=h1(i+31.),q=h1(floor(X/.19)+5.);return .07+.2*r*r+.13*q*q*q+(fract(X/.085)<.12?.0:.0);}
// the skyline: marsh, town, coast, city, then nothing at all but sea
float line(float X,out float lit){lit=0.;float m=win(X,-3.,1.5),t=win(X,1.55,3.1),k=win(X,3.15,4.75),c=win(X,4.8,6.4),y=0.;
 y+=m*(.018+.035*fbm(vec2(X*3.5,1.))+.05*smoothstep(.55,.9,vn(vec2(X*7.,4.)))*vn(vec2(X*23.,2.)));
  float rf=roofs(X,.075,.035,.085);y+=t*rf;float sp=abs(X-2.35);y=max(y,t*(sp<.028?.15:0.));y=max(y,t*(.27-sp*7.5)*step(sp,.026));
 y+=k*(.03+.15*smoothstep(3.5,4.25,X)*(.86+.14*vn(vec2(X*9.,8.))));
 y+=c*towers(X);lit=t+c;return y;}
// Maud's pier: boards, legs, a lamp, and somebody small sitting at the end of it
float pier(vec2 p,out float lamp){lamp=0.;float e=.1*min(1.,px.x/px.y/1.5),a=0.;if(p.x<e){a=max(a,step(abs(p.y+.036),.0048));a=max(a,step(abs(p.y+.012),.0016)*step(p.x,e-.07));float f=abs(fract((p.x-e)/.085+.12)-.5)*.085;a=max(a,step(f,.0032)*step(p.y,-.034)*step(-.118,p.y));a=max(a,step(f,.0018)*step(-.036,p.y)*step(p.y,-.011)*step(p.x,e-.07));float bx=fract((p.x-e)/.085+.62)*.085,by=(p.y+.1)/.06;a=max(a,step(abs(bx-.0425-(by-.5)*.07),.0016)*step(0.,by)*step(by,1.));}
 vec2 m=p-vec2(e-.028,-.014);a=max(a,step(length(m*vec2(1.25,.82)),.0125));a=max(a,step(length(m-vec2(.002,.0205)),.0072));a=max(a,step(length((m-vec2(.0015,.0255))*vec2(.7,2.)),.0072));a=max(a,step(abs(m.y+.009),.0026)*step(abs(m.x-.011),.012));a=max(a,step(abs(m.x-.021),.0022)*step(abs(m.y+.017),.0095));
 vec2 l=p-vec2(e-.105,.0);a=max(a,step(abs(l.x),.0018)*step(-.036,p.y)*step(p.y,.044));a=max(a,step(length(l-vec2(0.,.047)),.0052));lamp=exp(-length(l-vec2(0.,.045))*70.);return a;}
float mill(vec2 p){float w=mix(.0165,.0105,clamp(p.y/.1,0.,1.)),a=step(abs(p.x),w)*step(p.y,.1);a=max(a,step(length((p-vec2(0.,.1))*vec2(1.,1.2)),.0125));vec2 h=p-vec2(0.,.103);float t=.5+T*.05,c=cos(t),s=sin(t);h=vec2(h.x*c-h.y*s,h.x*s+h.y*c);if(abs(h.y)>abs(h.x))h=h.yx*vec2(1.,-1.);float L=abs(h.x),sd=h.y*sign(h.x);a=max(a,step(L,.074)*step(-.0016,sd)*step(sd,L<.016?.0016:.0115)*step(.12,fract(L/.0125))+step(L,.076)*step(abs(sd),.0017));return min(a,1.);}
vec3 scene(vec2 c,float r,out float hl){float asp=px.x/px.y;vec2 w=vec2((c.x-.5)*asp,c.y-HZ),pp=vec2((uv.x-.5)*asp,uv.y-HZ),w0=w;bool sea=w.y<0.;float dep=-w.y;hl=0.;
 if(sea){float rp=vn(vec2(w.x*9./(.12+dep*1.6)+T*.35,dep*70.-T*.9))-.5;w.y=dep*1.06+rp*.05*(.25+dep*2.2);w.x+=rp*.03+(r-.5)*.012;}
 float y=clamp(w.y/(1.-HZ),0.,1.);vec3 col=mix(hor,mid,smoothstep(0.,.42,y));col=mix(col,zen,smoothstep(.28,.95,y));
 vec2 s=w-orb.xy;float d=length(s*vec2(.72,1.2));vec3 glow=sun*(exp(-d*6.5)*.62+exp(-d*2.1)*.3)*orb.z;col+=glow;
 vec2 cp=vec2(w.x*.95+travel*.32+T*.006,w.y*3.6+.6);float n=fbm(cp),n2=fbm(cp+vec2(-s.x,-s.y*2.)*.16/(d+.35));float cm=smoothstep(.62-lum.y*.24,.86-lum.y*.2,n+.05*sin(w.y*22.));float edge=clamp((n-n2)*3.4+.35,0.,1.);
 vec3 cc=mix(cloud,sun*(.55+orb.z*.35)+hor*.2,edge*exp(-d*1.15)*.95);col=mix(col,cc,cm*(.82-.35*y));
 float disc=smoothstep(.046,.041,length(mix(s,pp-orb.xy,sea?0.:.86)));col=mix(col,sun*1.06+.1,disc*orb.w*(sea?0.:1.));
 if(lum.w>0.)col+=vec3(.78,.82,.95)*step(.985,r)*lum.w*smoothstep(.06,.5,y)*(.55+.45*sin(T*1.7+c.x*90.));
 // far hills, then the skyline, both soft with distance
 vec2 we=sea?w:mix(w,pp,.55);float X=we.x+travel,lit,fx=w.x*.8+travel*.45,far=.02+.075*fbm(vec2(fx*1.6,3.))*(1.-win(travel,6.2,99.));vec3 haze=mix(hor,sun*.8,.22*orb.z);
 float open=1.-smoothstep(6.1,7.,travel);if(w.y<far*open)col=mix(land,haze,.62+.2*lum.z);
 float ln=line(X,lit);if(sea||w0.y>-.5){vec2 mp=(sea?w:mix(w,pp,.8))+vec2(travel-.62,0.);if(travel<1.6&&abs(mp.x)<.09&&mp.y<.19&&mill(mp)>.5)col=mix(land,haze,.2);}if(we.y<ln){float k=clamp(w.y/max(ln,.001),0.,1.);vec3 L=mix(land,haze,.2+.28*lum.z*(1.-k)+.04);float cl=win(X,3.4,4.8);L=mix(L,mix(vec3(.72,.7,.62)*(.25+.6*dot(hor,vec3(.33))),land,.35+.3*vn(vec2(X*30.,w.y*8.))),cl*.75*step(.05,ln));L*=.86+.3*r;
  if(lit>.5){vec2 g=vec2(X*(X>4.7?74.:46.),w.y*(X>4.7?88.:60.));float q=h2(floor(g)+7.);float on=step(X>4.7?.72:.82,q)*step(.12,k)*step(k,.86)*lum.x;vec3 lamp=q>.985?vec3(.95,.25,.62):q>.8?vec3(1.,.72,.36):vec3(1.,.86,.6);L=mix(L,lamp,on*.92);hl=on;}col=L;}
 float mist=exp(-abs(w.y)*24.)*lum.z;col=mix(col,haze,mist*.55);
 if(sea){col=mix(col*.8,wat,.2+.34*smoothstep(0.,.32,dep));float gx=abs((c.x-.5)*asp-orb.x),road=smoothstep(.05+dep*.42,0.,gx)*step(.5-.16*orb.z,vn(vec2(w.x*26./(.2+dep*2.),dep*120.-T*1.4))*.75+r*.25);col+=sun*road*orb.z*(.42-.4*dep);}
 if(travel<1.4){vec2 q=mix(w0,pp,.86)+vec2(travel*1.45,0.);float lp;float pr=pier(q,lp);vec2 q2=vec2(q.x+(r-.5)*.01,-.236-q.y);float l2,rf=q.y<-.118?pier(q2,l2)*step(.25,fract(r*7.+T*.12)):0.;col=mix(col,land*.72,rf*.55);col=mix(col,land*.42,pr);col+=vec3(1.,.66,.3)*lp*.75*(.35+lum.x);hl=max(hl,lp);}
 col*=1.+(r-.5)*.17;col+=(vec3(h1(r*31.),h1(r*57.),h1(r*83.))-.5)*.034;return col;}
void main(){vec2 e=1./px;vec3 c=vec3(0);float a=0.,hl=0.,hs=0.;
 for(int i=0;i<4;i++){vec2 j=vec2(i==0||i==3?.125:-.375,i<2?-.25:.25)+vec2(i>1?.25:0.,0.);vec4 s=texture(st,uv+j*e);float r=s.w,g;float k=smoothstep(0.,.03,reveal*1.5-(s.y*.72+r*.5+.15*sin(s.x*9.+s.y*4.)));if(k>0.)c+=scene(s.xy,r,g)*k;a+=k;hs+=g*k;}
 if(a<=0.){o=vec4(0);return;}c/=a;a*=.25;hl=hs*.25;
 float hx=texture(st,uv+vec2(e.x,0)).z-texture(st,uv-vec2(e.x,0)).z,hy=texture(st,uv+vec2(0,e.y)).z-texture(st,uv-vec2(0,e.y)).z;vec4 s0=texture(st,uv);float asp=px.x/px.y;vec2 ld=vec2(orb.x,orb.y+HZ)-vec2((uv.x-.5)*asp,uv.y);ld/=length(ld)+.12;
 float df=dot(-vec2(hx,hy),ld);float lumc=dot(c,vec3(.3,.6,.1));c*=1.+clamp(df,-.6,.8)*.44*(1.-hl);c+=sun*pow(clamp(df*1.5,0.,1.),2.)*.16*(.35+orb.z)*(.3+lumc);c*=.94+.1*s0.z;
 vec2 wv=uv*px/1.6;c*=1.+.018*sin(wv.x*2.2)*sin(wv.y*2.2);o=vec4(clamp(c,0.,1.)*a,a);}`;
const BLIT_FS = `#version 300 es
precision mediump float;in vec2 uv;out vec4 o;uniform sampler2D st;void main(){o=texture(st,uv);}`;
const BIRD_VS = `#version 300 es
in vec3 p;in vec4 a;in vec4 b;uniform vec2 view;uniform float T,size,still;uniform vec3 ink,glint,haze;out vec4 col;
void main(){vec2 v=a.zw;float sp=length(v)+.001;vec2 f=v/sp,r=vec2(-f.y,f.x);float ph=b.y,z=b.x,beat=T*(13.+ph*.9)+ph*7.;float fl=mix(sin(beat),.35,smoothstep(.2,.9,sin(T*.9+ph*3.))*.85);fl=mix(fl,.25,still);
 float s=size*z*(1.+b.z*.32),bank=clamp(abs(r.y)*.35+.65+b.z*.3,0.,1.2);vec2 q=a.xy+f*p.y*s+r*p.x*s*(.4+.6*abs(cos(fl*1.15)))*bank;q.y-=p.z*fl*s*.42;q=q/view*2.-1.;if(b.z<-.5){float d=fract(ph*3.7)>.5?1.:-1.;vec2 k=normalize(vec2(d*.62,-.8));q=a.xy+(k*p.y*1.15+vec2(-k.y,k.x)*p.x*(p.z>0.?.16:1.35))*size*.92-vec2(0.,size*.34);q=q/view*2.-1.;}gl_Position=vec4(q.x,-q.y,0,1);
 float g=pow(max(0.,sin(ph*5.+T*.7+atan(f.y,f.x))),6.)*p.z;vec3 c=mix(ink,haze,clamp((1.02-z)*.62,0.,.4)*(1.-b.z));c+=glint*g*(.35+.4*b.z);float al=b.w*(.8+.2*min(1.,z)+.2*b.z);col=vec4(c,1.)*min(al,1.);}`;
const BIRD_FS = `#version 300 es
precision mediump float;in vec4 col;out vec4 o;void main(){o=col;}`;

const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
// The evening, by the clock. q runs 0 (golden hour) to 1 (dawn).
const K = (q, hor, mid, zen, sun, cloud, land, wat, orb, lum, ink, glint) => ({ q, c: [hor, mid, zen, sun, cloud, land, wat, ink, glint].map(hex).flat(), n: [...orb, ...lum] });
export const HOURS = [
  K(0, '#ffc27a', '#d98f7c', '#55708c', '#ffdf9a', '#8f7384', '#3a3540', '#5b6a7c', [.34, .115, .95, 1], [.25, .62, .8, 0], '#15110f', '#c98d5a'),
  K(.13, '#fb9f62', '#b46c74', '#3f5474', '#ffc884', '#6d5a76', '#2e2a38', '#43546c', [.3, .05, 1, 1], [.55, .66, .75, 0], '#120f12', '#c07f62'),
  K(.27, '#e8714c', '#7d4e6b', '#2b3a5e', '#ffa468', '#4d4364', '#231f30', '#2e3b58', [.24, -.02, .85, 0], [.9, .7, .6, 0], '#0e0c12', '#a86a72'),
  K(.42, '#a75862', '#4a4371', '#1d2a50', '#e98a78', '#383a63', '#191829', '#22305a', [.1, -.08, .5, 0], [1, .74, .5, .35], '#0a0911', '#7f6aa0'),
  K(.56, '#5f6f9c', '#2a3b6e', '#172343', '#c8d3ea', '#34456f', '#121526', '#1b2c55', [-.6, .3, .36, .9], [1, .58, .5, .8], '#05060d', '#8fa3cf'),
  K(.68, '#5872a2', '#263a6e', '#152143', '#d2dcee', '#314670', '#111525', '#192b53', [.03, .64, .38, 1], [1, .54, .48, .9], '#05060d', '#97abd6'),
  K(.8, '#4f6c9a', '#203768', '#131f40', '#dbe4f2', '#2d4470', '#0f1424', '#16294f', [.5, .52, .42, 1], [1, .5, .45, 1], '#04050c', '#9fb4dc'),
  K(.9, '#b98a97', '#59618f', '#2a3a63', '#f0c3a6', '#5a5f86', '#1c2033', '#3a4a72', [.42, -.03, .55, 0], [.4, .6, .7, .3], '#0a0a12', '#b5a0b8'),
  K(1, '#ffd2a2', '#e9a9a2', '#7f95b6', '#ffe6b8', '#b98f9c', '#3b3f52', '#8695ae', [.36, .1, 1, 1], [0, .66, .9, 0], '#17141c', '#d8a27c'),
];
export function hour(q) { let i = 0; while (i < HOURS.length - 2 && q > HOURS[i + 1].q) i++; const a = HOURS[i], b = HOURS[i + 1]; let t = Math.min(1, Math.max(0, (q - a.q) / (b.q - a.q))); t = t * t * (3 - 2 * t); const m = (x, y) => x.map((v, j) => v + (y[j] - v) * t); return { c: m(a.c, b.c), n: m(a.n, b.n) }; }

export class Sky {
  constructor(canvas, birds, keep = false) {
    this.cv = canvas; const gl = this.gl = canvas.getContext('webgl2', { alpha: true, antialias: true, premultipliedAlpha: true, preserveDrawingBuffer: keep }); if (!gl) throw new Error('no webgl2');
    this.cap = birds; this.HZ = .2; this.init();
  }
  prog(v, f, at) { const gl = this.gl, p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(h)); } at.forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) || 0; for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i).name; u[a] = gl.getUniformLocation(p, a); } return { p, u }; }
  init() {
    const gl = this.gl; this.P = { stroke: this.prog(STROKE_VS, STROKE_FS, ['p', 'a', 'b']), scene: this.prog(VS, SCENE_FS, ['p']), blit: this.prog(VS, BLIT_FS, ['p']), bird: this.prog(BIRD_VS, BIRD_FS, ['p', 'a', 'b']) };
    const buf = d => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); return b; }, vao = () => { const v = gl.createVertexArray(); gl.bindVertexArray(v); return v; }, att = (i, n, st, of, div) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, st, of); if (div) gl.vertexAttribDivisor(i, 1); };
    this.quad = vao(); buf(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1])); att(0, 2, 0, 0);
    this.sv = vao(); gl.bindBuffer(gl.ARRAY_BUFFER, buf(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]))); att(0, 2, 0, 0); this.sb = buf(new Float32Array(8)); att(1, 4, 32, 0, 1); att(2, 4, 32, 16, 1);
    // a starling: body, tail, and two long triangles for wings. x across, y along, z how far out on the wing
    const L = s => [0, .24, 0, 0, -.12, 0, s * .5, .05, .5, 0, -.12, 0, s * .5, .05, .5, s * .46, -.13, .5, s * .5, .05, .5, s * .46, -.13, .5, s * 1.04, -.26, 1.15];
    const bird = [0, .44, 0, -.1, .2, 0, .1, .2, 0, -.1, .2, 0, .1, .2, 0, 0, -.3, 0, 0, -.12, 0, -.1, -.46, 0, .1, -.46, 0, ...L(1), ...L(-1)], F = s => [0, .3, 0, 0, -.1, 0, s * .34, .16, .2, 0, -.1, 0, s * .34, .16, .2, s * .62, -.42, .5];
    const falcon = [0, .62, 0, -.13, .3, 0, .13, .3, 0, -.13, .3, 0, .13, .3, 0, 0, -.5, 0, 0, -.3, 0, -.1, -.78, 0, .1, -.78, 0, ...F(1), ...F(-1)];
    this.bv = vao(); buf(new Float32Array([...bird, ...falcon])); att(0, 3, 0, 0); this.nb = bird.length / 3; this.nf = falcon.length / 3; this.bd = new Float32Array((this.cap + 1) * 8); this.bb = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.bb); gl.bufferData(gl.ARRAY_BUFFER, this.bd.byteLength, gl.DYNAMIC_DRAW); att(1, 4, 32, 0, 1); att(2, 4, 32, 16, 1);
    gl.bindVertexArray(null); this.t1 = this.t2 = null; this.lost = false;
  }
  target(w, h, lin) { const gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, lin ? gl.LINEAR : gl.NEAREST], [gl.TEXTURE_MAG_FILTER, lin ? gl.LINEAR : gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; }
  resize(w, h, dpr) {
    const gl = this.gl; this.w = w; this.h = h; const cw = Math.round(w * dpr), ch = Math.round(h * dpr); if (this.cv.width !== cw || this.cv.height !== ch) { this.cv.width = cw; this.cv.height = ch; }
    for (const o of [this.t1, this.t2]) if (o) { gl.deleteTexture(o.t); gl.deleteFramebuffer(o.f); }
    const m = Math.min(1, Math.sqrt(2.1e6 / (cw * ch))), sw = Math.round(cw * m), sh = Math.round(ch * m), q = Math.min(1.35, 2560 / Math.max(sw, sh)); this.t2 = this.target(sw, sh, true); this.t1 = this.target(Math.round(sw * q), Math.round(sh * q), false); this.lay();
  }
  /** Lay every stroke down once. Big and loose first, small and careful near the horizon. */
  lay() {
    const gl = this.gl, asp = this.w / this.h, A = [], HZ = this.HZ; let sd = 7; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647, u = Math.max(.72, Math.min(1.25, 900 / this.h));
    const put = (x, y, l, w, an, bend, r = R() * .97) => A.push(x, y, l, w, an, r, 0, bend), angle = (x, y) => { if (y < HZ) return (R() - .5) * .1; const k = Math.min(1, (y - HZ) * 3); return (Math.sin(x * 2.1 + y * 3.4) * .42 + Math.sin(x * 4.7 - y * 5.3 + 2) * .24) * k + (R() - .5) * .35 * k; };
    const layer = (n, l, w, y0, y1, up = 0) => { const L = []; for (let i = 0; i < n; i++) L.push([(i + R()) / n * asp * 1.04 - asp * .02, y0 + R() * (y1 - y0)]); L.sort(() => R() - .5); for (const [x, y] of L) { const s = .7 + R() * .7, t = up * R() > .45; put(x / asp, y, l * s * u * (t ? .45 : 1), w * s * u * (y < HZ ? .72 : 1), t ? 1.45 + R() * .3 : angle(x, y), (R() - .5) * .35); } };
    const a = asp / 1.6; layer(1500 * a | 0, .11, .03, -.04, 1.04); layer(2600 * a | 0, .066, .0155, -.02, 1.02); layer(3600 * a | 0, .036, .0085, HZ - .02, HZ + .5); layer(2600 * a | 0, .042, .0062, -.01, HZ); layer(9000 * a | 0, .0105, .0034, HZ - .006, HZ + .17, 1.6); layer(5200 * a | 0, .0105, .0034, HZ + .1, HZ + .32, 1.6); layer(1600 * a | 0, .016, .003, HZ - .05, HZ + .012);
    for (let i = 0; i < 170 * a; i++) { const w = .0014 + R() * R() * .0026; put(R(), HZ + .16 + R() * (1 - HZ), w * 1.35, w, R() * 3, 0, .99 + R() * .009); }
    const d = new Float32Array(A); gl.bindVertexArray(this.sv); gl.bindBuffer(gl.ARRAY_BUFFER, this.sb); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 32, 0); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 32, 16);
    gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, this.t1.f); gl.viewport(0, 0, this.t1.w, this.t1.h); gl.clearColor(.5, .5, .4, .5); gl.clear(gl.COLOR_BUFFER_BIT); gl.useProgram(this.P.stroke.p); gl.uniform2f(this.P.stroke.u.px, this.w, this.h); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, d.length / 8);
  }
  paint(q, travel, reveal, T) {
    const gl = this.gl, s = this.P.scene, H = this.now = hour(q), c = H.c, n = H.n; gl.bindFramebuffer(gl.FRAMEBUFFER, this.t2.f); gl.viewport(0, 0, this.t2.w, this.t2.h); gl.disable(gl.BLEND); gl.useProgram(s.p); gl.bindTexture(gl.TEXTURE_2D, this.t1.t); gl.uniform1i(s.u.st, 0); gl.uniform2f(s.u.px, this.t2.w, this.t2.h);
    gl.uniform1f(s.u.T, T); gl.uniform1f(s.u.travel, travel); gl.uniform1f(s.u.reveal, reveal); gl.uniform1f(s.u.HZ, this.HZ); ['hor', 'mid', 'zen', 'sun', 'cloud', 'land', 'wat'].forEach((k, i) => gl.uniform3f(s.u[k], c[i * 3], c[i * 3 + 1], c[i * 3 + 2]));
    const ax = Math.min(1, this.w / this.h / 1.3); gl.uniform4f(s.u.orb, n[0] * ax, n[1], n[2], n[3]); gl.uniform4f(s.u.lum, n[4], n[5], n[6], n[7]); gl.bindVertexArray(this.quad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  /** Everything else, every frame: the finished painting, then the birds, then him. */
  show(f, T, size, falcon, still = 0) {
    const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.cv.width, this.cv.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.useProgram(this.P.blit.p); gl.bindTexture(gl.TEXTURE_2D, this.t2.t); gl.uniform1i(this.P.blit.u.st, 0); gl.bindVertexArray(this.quad); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    const n = Math.min(f.n, this.cap), D = this.bd; for (let i = 0, j = 0; i < n; i++, j += 8) { D[j] = f.x[i]; D[j + 1] = f.y[i]; D[j + 2] = f.vx[i]; D[j + 3] = f.vy[i]; D[j + 4] = f.z[i]; D[j + 5] = f.ph[i]; D[j + 6] = f.dark[i]; D[j + 7] = f.fade[i] * Math.min(1, (n - i) / (1 + n * .02)); if (n < 60) D[j + 7] = f.fade[i]; }
    if (falcon) D.set([falcon.x, falcon.y, falcon.vx, falcon.vy, 1.3, 0, 0, 1], n * 8);
    const b = this.P.bird, c = this.now.c; gl.useProgram(b.p); gl.uniform2f(b.u.view, this.w, this.h); gl.uniform1f(b.u.T, T); gl.uniform1f(b.u.still, still); gl.uniform1f(b.u.size, size); gl.uniform3f(b.u.ink, c[21], c[22], c[23]); gl.uniform3f(b.u.glint, c[24], c[25], c[26]); gl.uniform3f(b.u.haze, c[3], c[4], c[5]);
    gl.bindVertexArray(this.bv); gl.bindBuffer(gl.ARRAY_BUFFER, this.bb); gl.bufferSubData(gl.ARRAY_BUFFER, 0, D, 0, (n + (falcon ? 1 : 0)) * 8); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 32, 0); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 32, 16); gl.drawArraysInstanced(gl.TRIANGLES, 0, this.nb, n);
    if (falcon) { gl.uniform1f(b.u.size, falcon.size); gl.uniform1f(b.u.still, 1); gl.uniform3f(b.u.ink, .1, .06, .055); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 32, n * 32); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 32, n * 32 + 16); gl.drawArraysInstanced(gl.TRIANGLES, this.nb, this.nf, 1); }
  }
}
