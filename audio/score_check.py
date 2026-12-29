"""Ears for somebody without ears. python score_check.py [cue ...]: harmony, loudness, balance, masking, width, and a picture per cue in out/."""
import sys, glob
from score_kit import *
import soundfile as sf
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
MUS=os.path.join(HERE,'..','unity','Assets','Resources','Audio','music'); ACTS=('marsh','town','coast','city','crossing')
OCT=[(40,80),(80,160),(160,315),(315,630),(630,1250),(1250,2500),(2500,5000),(5000,10000)]
def rd(p):
    x,_=sf.read(p,dtype='float32',always_2d=True); return np.repeat(x.T,2,0) if x.shape[1]==1 else x.T
def bands(x):
    f,p=signal.welch(x.mean(0),SR,nperseg=8192); return np.array([10*np.log10(p[(f>=a)&(f<b)].sum()*f[1]+1e-14) for a,b in OCT])
def name(n): return NM[int(round(n))%12]+str(int(round(n))//12-1)
def harmony(k):
    """Every note against the chord under it, and every pair of long notes a half step (or its octaves) apart."""
    z=np.load(os.path.join(OUT,k+'_log.npz')); L=z['log']; W=z['who']; T=[l.split() for l in open(os.path.join(OUT,k+'.txt')) if l.startswith('chord')]; cs=[(float(t[2]),{int(q)%12 for q in t[3].split(',')}) for t in T]; out=[]; tot=bad=0.
    for (b,d,n),w in zip(L,W):
        c=[c for a,c in cs if a<=b+.01][-1]; pc=int(round(n))%12; tot+=d
        if pc not in c:
            bad+=d; near=min(min((pc-q)%12,(q-pc)%12) for q in c)
            if d>=.9 and near==1 and not any((pc-q)%12 in(2,10) and 0 for q in c): out.append((b,f'{b:6.2f} {w:26s} {name(n):4s} {d:.1f} beats against '+' '.join(sorted(NM[q] for q in c))))
    prs=[]
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            if W[i]==W[j]: continue
            b0=max(L[i][0],L[j][0]); b1=min(L[i][0]+L[i][1],L[j][0]+L[j][1]); iv=abs(L[i][2]-L[j][2])
            if b1-b0>=1. and .9<(iv%12)<1.1 and iv<14: prs.append((b0,f'{b0:6.2f} {W[i]} {name(L[i][2])} / {W[j]} {name(L[j][2])} for {b1-b0:.1f}'))
    print(f' harmony {k}: {100*bad/tot:.1f}% of note time outside the chord'); [print('   out ',s) for _,s in sorted(set(out))[:40]]; [print('   rub ',s) for _,s in sorted(set(prs))[:40]]
def look(k):
    fs=sorted(glob.glob(os.path.join(MUS,k+'_*.ogg'))) if k in ACTS else [os.path.join(MUS,k+'.ogg')]; S={os.path.basename(f)[:-4].split('_')[-1]:rd(f) for f in fs}; n=max(x.shape[1] for x in S.values()); S={a:np.pad(x,((0,0),(0,n-x.shape[1]))) for a,x in S.items()}; mix=sum(S.values()); L=float(open(os.path.join(OUT,k+'.txt')).readline().split()[1]); nl=int(L*SR)
    lp_=mix.copy(); lp_[:,:n-nl]+=mix[:,nl:]; lp_=lp_[:,:nl]      # as it sounds from the second pass on
    print(f'== {k}: {lufs(lp_):.1f} LUFS looped, peak {tpeak(lp_):.1f} dBTP, {n/SR-L:.1f} s of tail, files {sum(os.path.getsize(f) for f in fs)/1e6:.2f} MB')
    B={a:bands(x) for a,x in S.items()}; M=bands(lp_); print('   octaves   '+' '.join(f'{a:>5d}' for a,_ in OCT)); print(f'   {"mix":9s} '+' '.join(f'{v:5.0f}' for v in M-M.max()))
    for a,x in S.items():
        s=x[0]-x[1]; q=x[0]+x[1]; e=np.sqrt(signal.oaconvolve((x**2).sum(0),np.ones(4410)/4410,'same')+1e-12); dyn=np.percentile(20*np.log10(e[:nl]),[10,95]); print(f'   {a:9s} '+' '.join(f'{v:5.0f}' for v in B[a]-M.max())+f'   {lufs(x):6.1f} LUFS width {np.sqrt((s**2).mean()/(q**2).mean()):.2f} crest {tpeak(x)-20*np.log10(np.sqrt((x**2).mean())):.0f} range {dyn[1]-dyn[0]:.0f} dB'+(f' with bed {lufs(x+S["bed"]):.1f}' if 'bed' in S and a!='bed' else ''))
    if 'melody' in S:      # how far the tune stands above everything else in the octaves where it lives, while it plays
        r=sum(x for a,x in S.items() if a!='melody'); f,t,A=signal.spectrogram(S['melody'].mean(0),SR,nperseg=4096); _,_,R=signal.spectrogram(r.mean(0),SR,nperseg=4096); on=A.sum(0)>np.percentile(A.sum(0),45); w=(f>200)&(f<4000); print(f'   tune over the rest, 200 Hz to 4 kHz: {10*np.log10(A[w][:,on].sum()/R[w][:,on].sum()):.1f} dB; share of its partials that stand clear: {np.mean([(a>r_*2)[a>a.max()*1e-3].mean() for a,r_ in zip(A[w][:,on].T,R[w][:,on].T)]):.2f}')
    fig,ax=plt.subplots(len(S)+1,1,figsize=(15,2.6*(len(S)+1)),sharex=True)
    for a,(nme,x) in zip(np.atleast_1d(ax),[('mix',mix)]+list(S.items())):
        f,t,P_=signal.spectrogram(x.mean(0),SR,nperseg=4096,noverlap=3072); a.pcolormesh(t[::2],f[2:],10*np.log10(P_[2:,::2]+1e-13),vmin=-105,vmax=-45,cmap='magma',shading='nearest',rasterized=True); a.set_yscale('log'); a.set_ylim(35,12000); a.set_ylabel(nme); a.axvline(L,color='w',lw=.5)
    plt.tight_layout(); plt.savefig(os.path.join(OUT,k+'.png'),dpi=62); plt.close()
def tuning():
    """Each instrument alone: is it in tune, how bright, how fast does it speak."""
    for ins in INS:
        for n in {'bass':(31,40),'cello':(43,57),'tuba':(38,46),'viola':(55,69),'violin':(67,81),'sord':(67,79),'voice':(60,72),'flute':(74,86)}.get(ins,(55,67)):
            r=[]
            for v in (.35,.8):
                nc=int(2.6*CR)+3; x=voice(int(2.6*SR),ins,perform([(.1,2.,n,v,'')],ins,nc,rng('tune',v),False,vibx=0.),0.,7); x=conv(x[None],body(INS[ins]['body']))[0]; w=x[int(.7*SR):int(1.9*SR)]; X=np.abs(np.fft.rfft(w*np.hanning(len(w)),2**19)); f=np.arange(len(X))*SR/2**19; h=[]
                for q in (1,2,3): z=(f>hz(n)*q*.97)&(f<hz(n)*q*1.03); h.append((X[z].max(),1200*np.log2(f[z][X[z].argmax()]/hz(n)/q)))
                c=max(h)[1]; e=np.abs(signal.hilbert(x)); e=signal.oaconvolve(e,np.ones(441)/441,'same'); on=(np.argmax(e>.5*e.max())/SR-.1)*1000; r.append(f'{c:+5.1f} cents, centre {(X*f).sum()/X.sum():5.0f} Hz, speaks in {on:4.0f} ms, rms {20*np.log10(w.std()):5.1f}')
            print(f'   {ins:7s} {name(n):4s} soft {r[0]} | loud {r[1]}')
if __name__=='__main__':
    a=sys.argv[1:]
    if 'tuning' in a: tuning(); a.remove('tuning')
    for k in a: harmony(k); look(k)
