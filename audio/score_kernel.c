// Inner loops of the score's instruments. Built on first use by score_inst.py (cc -O3 -shared).
#include <math.h>
#include <stdint.h>
#include <string.h>
#define TN 2048
static inline float fr1(uint32_t*s){ uint32_t x=*s; x^=x<<13; x^=x>>17; x^=x<<5; *s=x; return (int32_t)x*(1.f/2147483648.f); }

// A sustained voice: a table that morphs over pitch (ns sets, sper per octave from fbase) and over brightness (nb steps),
// with period to period jitter and shimmer, and noise that breathes with the pulse of the string, the reed or the glottis.
void wt(float*out,int n,int hop,const float*fr,const float*am,const float*br,const float*nz,const float*tabs,int ns,int nb,
        float fbase,float sper,float sr,double ph,float jit,float shim,float nfc,float nq,float npulse,uint32_t seed)
{
  double p=ph; uint32_t s=seed|1; float j=0,jt=0,sh=0,st=0,lo=0,bd=0; int nbk=(n+hop-1)/hop;
  for(int b=0;b<nbk;b++){
    int i0=b*hop, e=hop; if(i0+e>n) e=n-i0;
    float f0=fr[b],f1=fr[b+1],a0=am[b],a1=am[b+1],z0=nz[b],z1=nz[b+1];
    if(a0<1e-6f&&a1<1e-6f&&z0<1e-6f&&z1<1e-6f){ p+=f0/sr*e; p-=floor(p); lo*=.5f; bd*=.5f; continue; }
    float si=log2f(f0/fbase)*sper; if(si<0)si=0; if(si>ns-1.001f)si=ns-1.001f; int is=(int)si; float us=si-is;
    float bi=.5f*(br[b]+br[b+1])*(nb-1); if(bi<0)bi=0; if(bi>nb-1.001f)bi=nb-1.001f; int ib=(int)bi; float ub=bi-ib;
    // brightness and register are steady inside a block of 64 samples; mix the four tables' weights once
    const float*A=tabs+((size_t)is*nb+ib)*(TN+1),*B=A+(TN+1),*C=A+(size_t)nb*(TN+1),*D=C+(TN+1);
    float wa=(1-us)*(1-ub),wb=(1-us)*ub,wc=us*(1-ub),wd=us*ub;
    float fc=nfc<0?-nfc*f0:nfc; if(fc>sr*.22f)fc=sr*.22f; float g=2*sinf(3.14159265f*fc/sr), q=1/nq;
    for(int i=0;i<e;i++){
      float u=(float)i/hop; double f=(f0+(f1-f0)*u)*(1+j); p+=f/sr;
      if(p>=1){ p-=1; jt=jit*fr1(&s); st=shim*fr1(&s); }
      j+=(jt-j)*.02f; sh+=(st-sh)*.02f;
      float x=(float)p*TN; int k=(int)x; float t=x-k; if(k>=TN){k=TN-1;t=1;}
      float v=wa*(A[k]+(A[k+1]-A[k])*t)+wb*(B[k]+(B[k+1]-B[k])*t)+wc*(C[k]+(C[k+1]-C[k])*t)+wd*(D[k]+(D[k+1]-D[k])*t);
      float w=fr1(&s); lo+=g*bd; float h=w-lo-q*bd; bd+=g*h;
      float pu=1-npulse+npulse*2*(1-(float)p)*(1-(float)p)*1.5f;
      out[i0+i]+=v*(a0+(a1-a0)*u)*(1+sh)+bd*pu*(z0+(z1-z0)*u);
    }
  }
}
// Struck and plucked things: m decaying partials.
void modes(float*L,float*R,int n,int m,const float*f,const float*al,const float*ar,const float*ph,const float*dec,float sr)
{
  for(int g=0;g<m;g+=8){
    float re[8]={0},im[8]={0},cr[8]={0},ci[8]={0},gl[8]={0},gr[8]={0}; float dmin=1e9f; int c=m-g<8?m-g:8;
    for(int j=0;j<c;j++){ double w=2*M_PI*f[g+j]/sr, r=exp(-dec[g+j]/sr); cr[j]=r*cos(w); ci[j]=r*sin(w); re[j]=cos(ph[g+j]); im[j]=sin(ph[g+j]); gl[j]=al[g+j]; gr[j]=ar[g+j]; if(dec[g+j]<dmin)dmin=dec[g+j]; }
    int e=(int)(9.5f/dmin*sr); if(e>n||e<0)e=n;
    for(int i=0;i<e;i++){ float l=0,r=0; for(int j=0;j<8;j++){ float a=re[j]*cr[j]-im[j]*ci[j], b=re[j]*ci[j]+im[j]*cr[j]; re[j]=a; im[j]=b; l+=b*gl[j]; r+=b*gr[j]; } L[i]+=l; R[i]+=r; }
  }
}
// Two one-pole steps with separate up and down speeds per control step: envelopes and slides.
void slew(float*y,const float*x,const float*ku,const float*kd,int n,float s0)
{ float a=s0,b=s0; for(int i=0;i<n;i++){ float k=x[i]>a?ku[i]:kd[i]; a+=(x[i]-a)*k; k=a>b?ku[i]:kd[i]; b+=(a-b)*k; if(ku[i]>=1){a=x[i];b=x[i];} y[i]=b; } }
