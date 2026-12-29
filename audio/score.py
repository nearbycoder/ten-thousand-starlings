"""The score of Ten Thousand Starlings.   python score.py [cue ...] [--dry]   renders music/*.ogg and music/music.txt

One tune, "One bird": F# A E D A in D major, the third, the fifth, a leap up to the ninth, home, and the fifth again.
Marsh D, Town G (a waltz), Coast B minor (6/8), City F# minor, Crossing D minor that turns to D major. Roost G, credits B flat, ending D.
Under every second strain the bass climbs in half steps (C C# D, F F# G, C C# D, G G# A, Bb C D): the flock leaving the ground."""
import sys, os
from score_kit import *
import soundfile as sf
MUS=os.path.join(HERE,'..','unity','Assets','Resources','Audio','music')
A_="F#4:1 A4 E5:2 | D5:1 A4:3' / G4:1 B4 F#5:2 | E5:1 B4:3' / A4:1 D5 A5:2 | G5:1 F#5 E5 D5 | E5:1.5 D5:.5 B4:1 C#5 | D5:4'"
B_="F#5:1 D5 G4:2 | A4:1 D5:3' / E5:1 C#5 F#4:2 | G4:1 B4:3' / G4:1 B4 F#5:2 | E5:1 C#5:3 | A4:1 D5 B5:2 | A5:1 F#5 E5:2'"

def marsh():
    C=Cue('marsh',66,4,16,'D',rub=(-.012,-.004,-.006,.026))
    ch=C.harmony([("D2 A3 D4 F#4",4),("B1 A3 D4 F#4",4),("G2 B3 D4 F#4",4),("E2 B3 D4 G4",2),("A2 B3 D4 G4",2),("F#2 A3 D4 F#4",4),("G2 B3 D4 G4",2),("E2 B3 D4 G4",2),("E2 B3 D4 G4",2),("A2 A3 C#4 G4",2),("D2 A3 D4 F#4",2),("D2 B3 D4 G4",2),
        ("G2 B3 D4 F#4",4),("F#2 A3 D4 F#4",4),("A2 A3 C#4 F#4",4),("G2 B3 D4 G4",2),("E2 B3 D4 G4",2),("C3 B3 E4 G4",4),("C#3 A3 E4 G4",4),("D3 B3 D4 F#4",4),("A2 B3 D4 G4",2),("A2 A3 C#4 G4",2)])
    wave=[(0,.75),(6,1.),(15,.7),(20,.95),(24,1.),(31,.65),(36,.9),(44,.8),(52,1.),(59,1.1),(64,.75)]
    p=C.part('bed','harmonium','reed',-26,room='chamber',wet=.45,width=.3,swl=.16,atk=2.2).hair(*wave); up=[(' '.join(v.split()[1:]),d) for v,d in ch]
    p.pad(up,.42,spread=.35); p.pad(up,.34,spread=-.4,tune=.035)
    b="D3:3 C#3:1 | B2:4 | G2:4 | E2:2 A2 | F#2:4 | G2:2 E2 | E2:2 A2 | D2:2 D3:2' / G2:4 | F#2:4 | A2:4 | G2:2 E2 | C3:4 | C#3:4 | D3:3 B2:1 | A2:4'"
    C.part('bed','cello','cello',-26,room='hall',wet=.4,pan=.25,players=3,width=.2,atk=1.8).hair(*wave).sing(b,.5,.1)
    C.part('bed','bass','bass',-30,room='hall',wet=.3,pan=.1,players=2,width=.1,atk=1.8).hair(*wave).sing("r:4 | B1:4 | G1:4 | E2:2 A1 | F#1:4 | G1:2 E1 | E1:2 A1 | D2:4' / G1:4 | F#1:4 | A1:4 | G1:2 E1 | C2:4 | C#2:4 | D2:3 B1:1 | A1:4'",.45,.1)
    pv=[("D2 A2 F#3 A3 E4 F#4",4),("B1 F#2 D3 A3 D4 F#4",4),("G2 D3 B3 D4 F#4 B4",4),("E2 B2 G3 D4 G4 B4",2),("A2 E3 G3 B3 D4 G4",2),("F#2 D3 A3 D4 F#4 A4",4),("G2 D3 B3 D4 G4 B4",2),("E2 B2 G3 B3 D4 G4",2),("E2 B2 G3 D4 E4 G4",2),("A2 E3 G3 C#4 E4 A4",2),("D2 A2 F#3 A3 D4 F#4",2),("D2 B2 G3 B3 D4 G4",2),
        ("G2 D3 B3 D4 F#4 A4",4),("F#2 D3 A3 D4 E4 F#4",4),("A2 E3 A3 C#4 F#4 A4",4),("G2 D3 B3 D4 G4 B4",2),("E2 B2 G3 B3 D4 G4",2),("C2 G2 E3 B3 E4 G4",4),("C#2 A2 E3 G3 C#4 E4",4),("D2 A2 F#3 B3 D4 F#4",4),("A1 E2 G3 B3 D4 G4",2),("A2 E3 G3 C#4 E4 G4",2)]
    C.part('harmony','piano','piano',-23.5,room='chamber',wet=.30,sym=.12,pan=-.12,hum=.011,lag=.004).hair(*wave).fig(pv,["0.2.(34)..5","..1.3.5.","0.2.4.(35).","0.3.","0..5","0.2.3.5.","0.(24).","0.3.","0..5","1.3.","0.24","..3.",
        "0.2.5.4.","0.1.3.(45).","..2.4.5.","0.3.","0..4","0.1.3.5.","0.2.(45).3.","0.1.(35).4.","0.4.","0.3."],.46)
    C.part('melody','viola','viola',-19.,room='hall',wet=.42,pan=.08,lag=.018,porta=1.25,vibx=1.05).hair((0,.8),(20,1.05),(31,.8),(48,1.),(57,1.18),(64,.8)).sing(tr(A_.replace("E5:2 | D5:1 A4:3'","E5:2g | D5:1 A4:3d'",1),-12)+' / '+tr(B_,-12),.66,.25)
    C.part('pulse','pizz','pizz',-27,body='cello',room='chamber',wet=.35,pan=.3,hum=.010).keys("D3:1.5 A2 D3:1 | B2:1.5 F#2 A2:1 | G2:1.5 D3 B2:1 | E2:1.5 B2:.5 A2:1.5 E3:.5 | F#2:1.5 A2 D3:1 | G2:1.5 D3:.5 E2:1.5 G2:.5 | E2:1.5 B2:.5 A2:1.5 C#3:.5 | D3:1.5 A2:.5 D2:2 / G2:1.5 D3 B2:1 | F#2:1.5 A2 D3:1 | A2:1.5 E3 C#3:1 | G2:1.5 D3:.5 E2:1.5 B2:.5 | C3:1.5 G2 E3:1 | C#3:1.5 E3 A2:1 | D3:1.5 A2 B2:1 | A2:1.5 E3:.5 A2:2",.55,.1,ring=.6)
    C.part('pulse','frame','frame',-31,room='chamber',wet=.4,pan=-.15).beat('frame','8..3..5.',16,.5,n=41)
    C.part('pulse','reeds','brush',-38,room='chamber',wet=.3,pan=-.4).beat('shake','..5...4.',16,.5)
    s=C.part('shimmer','high strings','sord',-28,room='vast',wet=.6,players=6,width=.8,atk=3.,vibx=.7).hair(*wave)
    s.sing("A5:8 | B5:4 | B5:4 | A5:4 | B5:4 | B5:2 C#6 | D6:4 | D6:4 | A5:4 | C#6:4 | B5:4 | B5:4 | A5:4 | B5:4 | B5:2 C#6",.42,.1); s.sing("F#5:8 | F#5:4 | G5:4 | F#5:4 | G5:4 | G5:4 | A5:2 G5 | B5:4 | F#5:4 | A5:4 | G5:4 | F#5:4 | G5:2 E5 | F#5:4 | G5:4",.38,.1)
    C.part('shimmer','flute','flute',-27,room='hall',wet=.55,pan=-.35,lag=.01).sing("r:5 F#5:.5 A5 E6:1.25 D6:.25 A5:.5' r:4 | r:1 G5:.5 B5 F#6:1 E6:1' | r:8 r:4 | r:1 A5:.5 B5 D6:1 B5:.5 A5:.5' | r:4 | r:1.5 A5:.25 B5 D6:1 A5:1' | r:4 | r:1 B5:.5 G5 D6:2' | r:4 | r:1 E6:.5 C#6 A5:2' | r:4 | r:1 D6:.5 B5:.5 G5:1.5 r:.5",.6,.2)
    C.part('shimmer','celesta','celesta',-31,room='vast',wet=.6,pan=.4,hum=.014).keys("r:6 A5:.5 E6:1.5 | r:6 B5:.5 F#6:1.5 | r:6 D6:.5 A5:1.5 | r:2 E6:.5 C#6:1.5 D6:.5 F#6:.5 A6:3 | r:4 r:1 F#6:.5 D6 A5:2 | r:3 A6:.5 F#6:.5 | r:2 D6:1 G6:1 | F#6:.5 B5:.5 G6:3 | r:2 E6:.5 G6:1.5 | r:2 F#6:.5 B6:1.5 | r:2 E6:2",.45,.1,ring=1.5)
    return C

def town():
    C=Cue('town',78,3,24,'G',rub=(-.02,-.01,-.012,.02,-.012,-.008,.008,.034))
    ch=C.harmony([("G2 D3 G3 B3",3),("E2 D3 G3 B3",3),("C3 E3 G3 C4",3),("A2 E3 G3 C4",3),("B2 D3 G3 B3",3),("C3 E3 G3 C4",2),("C#3 E3 G3 A3",1),("D3 F#3 A3 C4",3),("G2 D3 G3 B3",2),("F2 D3 G3 B3",1),
        ("E2 C3 G3 C4",3),("D2 B2 G3 B3",3),("B2 D#3 F#3 A3",3),("C3 E3 A3 C4",3),("F2 C3 E3 A3",3),("F#2 C3 D3 A3",3),("G2 B2 D3 G3",3),("D3 G3 A3 C4",2),("D3 F#3 A3 C4",1),
        ("G2 D3 G3 B3",3),("E2 D3 G3 B3",3),("C3 E3 G3 C4",3),("A2 E3 G3 C4",3),("B2 D3 G3 B3",3),("C3 E3 G3 C4",1),("C3 D#3 G3 C4",2),("D3 G3 A3 C4",1),("D3 F#3 A3 C4",2),("G2 D3 G3 B3",3)])
    w=[(0,.75),(9,.95),(15,1.02),(24,.75),(36,.95),(45,1.08),(48,.92),(60,1.05),(64,1.),(72,.62)]
    C.part('bed','band','horn',-24.5,room='hall',wet=.32,players=2,width=.12,atk=1.5,swl=.28).hair(*w).pad([(' '.join(v.split()[1:]),d) for v,d in ch],.52,spread=.5,tie=False)
    C.part('bed','tuba','tuba',-26.5,room='hall',wet=.25,pan=.2,players=1,atk=1.3).hair(*w).sing("G2:3 | E2:3 | C3:2 B2:1 | A2:3 | B2:3 | C3:2 C#3:1 | D3:2 D2:1 | G2:2' F2:1 / E2:3 | D2:3 | B1:2 D#2:1 | C2:2 E2:1 | F2:3 | F#2:3 | G2:2 B2:1 | D3:2' D2:1 / G2:3 | E2:3 | C3:2 B2:1 | A2:3 | B2:2 G2:1 | C2:3 | D2:3 | G2:3'",.52,.12)
    a=C.part('harmony','accordion','reed',-23.5,room='chamber',wet=.30,pan=-.28,width=.2,atk=.8,swl=.35).hair(*w)
    av=[("B3 D4 G4",3,'c'),("B3 D4 G4",1,'d'),("- D4 G4",.5,'b'),("- D4 A4",.5),("B3 D4 B4",1),("C4 E4 G4",3,'c'),("C4 E4 A4",1,'d'),("- E4 A4",.5,'b'),("- E4 B4",.5),("C4 E4 C5",1),("B3 D4 B4",2,'c'),("B3 D4 D5",1),("C4 E4 C5",2,'d'),("C#4 E4 A4",1),("C4 D4 F#4",3,'c'),("B3 D4 G4",2,'d'),("- D4 F4",1),
        ("C4 E4 G4",3,'c'),("B3 D4 G4",3,'d'),("B3 D#4 F#4",2,'c'),("B3 D#4 A4",1),("C4 E4 A4",3,'d'),("A3 C4 E4",2,'c'),("A3 C4 B4",1),("A3 C4 F#4",3,'d'),("B3 D4 G4",1,'c'),("B3 E4 G4",2),("C4 D4 G4",2,'c'),("C4 D4 F#4",1,'d'),
        ("B3 D4 G4",1,'b'),("- D4 B4",1),("- D4 D5",1),("B3 E4 G4",3,'d'),("C4 E4 G4",1,'b'),("- E4 C5",1),("- G4 E5",1),("C4 E4 A4",3,'d'),("B3 D4 G4",2,'c'),("B3 D4 B4",1),("C4 E4 G4",1),("C4 D#4 G4",2,'d'),("C4 D4 G4",1),("C4 D4 F#4",2),("B3 D4 G4",3,'d')]
    for t in (0.,.10,-.075): a.pad(av,.5 if t==0 else .42,spread=.25,tune=t)
    a1="B3:1 D4 A4 | G4:1 D4:2' / C4:1 E4 B4 | A4:1 E4:2' / D4:1 G4 D5 | C5:1 B4 A4:.5 G4 | A4:1 E4 F#4 | G4:2.5' r:.5"; b1="B4:1 G4 C4 | D4:1 G4:2' / A4:1 F#4 B3 | C4:1 E4:2' / C4:1 E4 B4 | A4:1 F#4:2 | D4:1 G4 E5 | D5:1 B4 A4'"
    a2="B4:.67 C5:.33 D5:1 A5 | G5:1 D5:2' / C5:1 E5:.5 D5:.5 B4:1 | A4:1 E4:2' / D4:1 G4 D5 | C5:1 B4 A4:.5 G4 | A4:1 E4 F#4 | G4:2.5'"
    C.part('melody','flugel','cornet',-19.5,room='hall',wet=.36,pan=.10,lag=.02,eq=lambda f:lp(f,4200,1)).hair((0,.8),(15,1.05),(24,.8),(48,1.),(54,1.15),(63,1.),(72,.68)).sing(a1+" / r:24 / "+a2,.62,.28)
    C.part('melody','euphonium','horn',-20.5,body='tuba',room='hall',wet=.36,pan=-.16,lag=.02,vibx=5.,porta=1.3,eq=lambda f:1+.9*bump(f,1100,.8,1)).hair((24,.85),(42,1.12),(48,.95)).sing("r:24 / "+tr(b1,-12)+" / r:6 | r:2 G3:1 | C4:2' r:1 | r:6 | G3:1.5 A3 | D4:1 C4 A3 | B3:2.5'",.66,.28)
    C.part('melody','second','cornet',-27,room='hall',wet=.4,pan=.32,lag=.03,eq=lambda f:lp(f,3000,1)).sing("r:48 | G4:1 B4 D5 | B4:1 B4:2' / G4:1 C5:.5 B4 G4:1 | E4:1 C4:2' / B3:1 D4 G4 | E4:1 D#4:2 | D4:1 C4:2 | B3:2.5'",.48,.2)
    C.part('pulse','string bass','bpizz',-26,body='bass',room='chamber',wet=.25,pan=.12,hum=.012).keys("G2:3 | E2:3 | C3:3 | A2:3 | B2:3 | C3:2 C#3:1 | D3:3 | G2:2 F2:1 | E2:3 | D2:3 | B1:3 | C2:2 E2:1 | F2:3 | F#2:3 | G2:2 B2:1 | D3:2 D2:1 | G2:3 | E2:3 | C3:2 B2:1 | A2:3 | B2:2 G2:1 | C3:3 | D2:3 | G2:2 D2:1",.6,.1,ring=.3)
    p=C.part('pulse','pub piano','piano',-28,room='chamber',wet=.25,pan=-.25,hum=.014,sym=.05).hair(*w); b=0
    for vs,d in ch:
        v=[m(x)+12 if m(x)<57 else m(x) for x in vs.split()[1:]]
        for k in range(int(d)):
            if (b+k)%3: p.hit(b+k,.55,sorted(set(v)),.36 if (b+k)%3==1 else .30,.010)
        b+=d
    C.part('pulse','brushes','brush',-34,room='chamber',wet=.25,pan=.3,hum=.010).beat('tap','..6..5',24,.5).beat('sweep','5.....',24,.5)
    C.part('shimmer','clarinet','clar',-26,room='hall',wet=.42,pan=-.4,lag=.012).sing("r:4 B4:.5 D5 G5:1 | E5:2.8' r:.2 | r:1 C5:.5 E5 A5:1 | G5:2 D5:1 | E5:1.5 G5:.5 E5 C#5 | D5:1 C5:2 | B4:2' r:1 / E5:3 | D5:2 B4:1 | D#5:1.5 F#5 | E5:2.8' r:.2 | A5:2 E5:1 | F#5:1 D5 C5 | B4:1 D5 G5 | A5:1 G5 F#5' / G5:.5 A5 B5:1 F#5 | G5:1 E5:2' | G5:1 E5 G5 | A5:1.5 G5:.5 E5:1' | G5:1.5 B5 | C6:1 G5:2 | F#5:1 A5:.5 F#5:.5 C5:1 | B4:2.5'",.52,.2)
    C.part('shimmer','music box','celesta',-31,room='vast',wet=.5,pan=.45,hum=.012).keys("r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1 D6:.5 B5 G5:1 | r:1 G6:.5 E6 C6:1 | r:3 | r:1 A6:.5 F#6 D#6:1 | r:3 | B5:.5 C6 E6 A6:1.5 | r:3 | r:1.5 D6:.5 G6 B6 | A6:3 | B5:1 D6 A6 | G6:1 D6:2 | C6:1 E6 B6 | A6:1 E6:2 | r:1.5 B6:.5 G6 D6 | C7:1 B6 A6 | r:1 E6:.5 F#6:1.5 | G6:3",.45,.1,ring=1.5)
    C.part('shimmer','high strings','sord',-31,room='vast',wet=.5,players=5,width=.8,atk=2.5).hair(*w).pad([("D5 G5",6),("E5 G5",6),("D5 G5",3),("E5 G5",3),("F#5 A5",3),("D5 G5",3),("E5 G5",3),("D5 G5",3),("D#5 F#5",3),("E5 A5",3),("E5 A5",3),("F#5 A5",3),("G5 B5",3),("G5 A5",2),("F#5 A5",1),("G5 B5",3),("G5 B5",3),("G5 C6",3),("G5 C6",3),("G5 B5",3),("G5 C6",3),("F#5 C6",3),("G5 B5",3)],.4)
    return C

def coast():
    C=Cue('coast',60,2,24,'Bm',rub=(-.01,-.006,-.004,.008,-.006,-.004,.004,.018)); C.unit=1/3; BAR[0]=6
    ch=C.harmony([("B1 F#3 B3 D4",2),("G2 G3 B3 D4",2),("E2 G3 B3 E4",2),("A2 G3 C#4 E4",2),("D2 F#3 B3 D4",2),("E2 G3 B3 D4",2),("F#2 F#3 B3 C#4",1),("F#2 F#3 A#3 C#4",1),("B1 F#3 B3 D4",2),
        ("E2 G3 B3 D4",2),("D2 F#3 B3 D4",2),("F#2 F#3 A3 D4",2),("G2 G3 B3 E4",2),("C2 G3 C4 E4",2),("C#2 E3 A3 E4",2),("D2 G3 B3 D4",2),("F#2 F#3 B3 C#4",1),("F#2 F#3 A#3 E4",1),
        ("D2 F#3 A3 D4",2),("C#2 E3 A3 C#4",2),("B1 F#3 A3 D4",2),("A1 E3 A3 C#4",2),("G2 D3 G3 B3",2),("E2 G3 B3 D4",2),("E2 G3 B3 C#4",2),("F#2 E3 A#3 C#4",2)])
    big=[(0,.7),(14,.9),(16,.78),(28,1.),(32,1.05),(40,1.15),(48,.75)]; sea=[]
    for k in range(12): g=np.interp(k*4+2,*zip(*big)); sea+=[(k*4,.62*g),(k*4+2.2,1.08*g),(k*4+3.6,.68*g)]
    v=C.part('bed','celli','cello',-24,room='hall',wet=.32,pan=.22,players=5,width=.3,atk=.62,swl=.1).hair(*sea); w=C.part('bed','violas','viola',-29,room='hall',wet=.35,pan=-.1,players=4,width=.3,atk=.7,swl=.1).hair(*sea)
    ev=[];eu=[]; b=0; k=0
    for vs,d in ch:
        n=[m(x) for x in vs.split()]; lo=n[0]+(12 if n[0]<43 else 0); P_=[lo,n[1],n[2],n[3],n[2],n[1]]; Q=[n[3],n[2],n[1],n[2],n[3],n[2]] if k%2 else [n[2],n[3],n[2],n[1],n[2],n[3]]
        if k%4==3: P_=[lo,n[1],n[3],n[2],n[1],n[2]]
        for j in range(int(d*3)): ev.append((b+j/3,1/3,[P_[j%6]],'',.62*(1.12 if j%3==0 else .92))); eu.append((b+j/3,1/3,[Q[j%6]],'',.5*(1.1 if j%3==0 else .92)))
        b+=d; k+=1
    v.sing(ev,raw=True); w.sing(eu,raw=True)
    C.part('bed','basses','bass',-26,room='hall',wet=.3,pan=.3,players=3,width=.15,atk=1.2).hair(*sea).sing("B1:6 | G1:6 | E2:6 | A1:6 | D2:6 | E2:6 | F#1:6 | B1:6' / E2:6 | D2:6 | F#1:6 | G1:6 | C2:6 | C#2:6 | D2:6 | F#2:3 F#1:3' / D2:6 | C#2:6 | B1:6 | A1:6 | G1:6 | E2:6 | E2:6 | F#1:6'",.62,.05)
    C.part('harmony','horns','horn',-24.5,room='hall',wet=.42,players=2,width=.15,atk=1.6,swl=.34).hair(*sea).pad([(' '.join(x.split()[1:]),d) for x,d in ch],.58,spread=.45,tie=False)
    C.part('harmony','clarinets','clar',-29,room='hall',wet=.42,pan=-.3,atk=1.6,swl=.3).hair(*sea).pad([("F#4 B4",2),("B4 D5",2),("B4 E5",2),("C#5 E5",2),("B4 D5",2),("B4 D5",2),("B4 C#5",1),("A#4 C#5",1),("B4 D5",2),("B4 G5",2),("B4 F#5",2),("A4 F#5",2),("B4 E5",2),("C5 E5",2),("C#5 E5",2),("D5 G5",2),("C#5 F#5",1),("A#4 E5",1),("A4 F#5",2),("A4 E5",2),("A4 F#5",2),("A4 E5",2),("B4 G5",2),("B4 D5",2),("B4 E5",2),("A#4 E5",2)],.5,spread=.2)
    C.part('melody','horn','horn',-19,room='hall',wet=.48,pan=-.12,lag=.02,vibx=1.6).hair((0,.85),(10,1.1),(16,.85),(32,.95),(42,1.15),(48,.8)).sing("D4:2 F#4:1 C#5:3 | B4:2 F#4:4' / E4:2 G4:1 D5:3 | C#5:2 G4:4' / F#4:2 B4:1 F#5:3 | E5:2 D5:1 C#5:2 B4:1 | C#5:3 A#4 | B4:5' r:1 / r:48 / F#4:3 A4 | E5:6 | D5:3 A4:3 | A4:5' r:1 / G4:3 B4 | F#5:6 | E5:3 B4 | C#5:3 A#4:2.5'",.70,.22)
    s=C.part('melody','violins','violin',-19.5,room='hall',wet=.42,pan=-.3,players=8,width=.45,lag=.015).hair((0,1),(16,.85),(28,1.1),(34,.8),(44,1.12),(48,.75)); up="D5:2 B4:1 E4:3 | F#4:2 B4:4' / C#5:2 A4:1 D4:3 | E4:2 G4:4' / E4:2 G4:1 D5:3 | C#5:2 A4:4 | F#4:2 B4:1 G5:3 | F#5:2 D5:1 C#5:3'"
    s.sing("r:48 / "+up,.64,.2,players=6); s.sing("r:48 / "+tr(up,12),.52,.2,players=6); s.sing("r:96 / A5:6 | A5:3 C#6 | D6:6 | C#6:3 E5' / B5:6 | B5:3 D6 | C#6:3 B5 | A#5:5.5'",.55,.15,players=6)
    C.part('pulse','timpani','timp',-29,room='hall',wet=.4,pan=.1).hair(*big).drums("B2:5 F#2:1 | B2:6 | E3:5 B2:1 | A2:6 | D3:5 A2:1 | E3:6 | F#2:3 F#2:2 F#2:1 | B2:6 | E3:5 B2:1 | D3:6 | F#2:5 F#2:1 | G2:6 | C3:5 G2:1 | C#3:6 | D3:4 D3:1 D3:1 | F#2:3 F#2:1 F#2:1 F#2:1 | D3:5 A2:1 | A2:6 | B2:5 F#2:1 | A2:6 | G2:5 D3:1 | E3:6 | E3:5 B2:1 | F#2:3 F#2:2 F#2:1",v=.5)
    C.part('pulse','pizz','pizz',-26.5,body='cello',room='hall',wet=.3,pan=.3).hair(*big).fig([(' '.join([NM[(m(x.split()[0])+12)%12]+str((m(x.split()[0])+12)//12-1)]+x.split()[1:]),d) for x,d in ch],["0.1.2.","0..2.1","0.1.3.","0..1.2","0.1.2.","0..2.1","0.1","0.2"],.6,step=1/3,acc=(1.,.7,.75,.9,.7,.75),hold=.8)
    C.part('pulse','low drum','low',-32,room='hall',wet=.4).hair(*big).beat('low','8.....5..3.4',12,.6,step=1/3,n=31,acc=(1,))
    h=C.part('shimmer','harp','harp',-26,room='hall',wet=.42,pan=.38,hum=.006).hair(*sea); b=0
    for k,(x,d) in enumerate(ch):
        n=[m(q) for q in x.split()[1:]]; sc=sorted({q+o for q in n for o in (0,12,24)}); up=sc[:int(d*6)] if d==2 else sc[2:8]; q=up if k%2==0 else up[::-1]
        for j,z in enumerate(q[:int(d*6)]):
            if (k*7+j)%5!=3: h.hit(b+j/6,max(.4,d-j/6+.1),[z],.30+.22*np.sin(np.pi*j/len(q)),0)
        b+=d
    C.part('shimmer','tremolo','violin',-30,room='hall',wet=.5,players=8,width=.8,trem=.75,atk=2.,vibx=.4).hair(*sea).pad([("F#5 B5",2),("G5 D6",2),("G5 E6",2),("G5 E6",2),("F#5 D6",2),("G5 D6",2),("F#5 C#6",2),("F#5 D6",2),("G5 D6",2),("F#5 D6",2),("A5 D6",2),("G5 E6",2),("G5 E6",2),("A5 E6",2),("B5 D6",2),("B5 C#6",1),("A#5 E6",1),("A5 F#6",2),("A5 E6",2),("A5 F#6",2),("A5 E6",2),("B5 G6",2),("B5 D6",2),("B5 E6",2),("A#5 E6",2)],.45)
    C.part('shimmer','flute','flute',-28.5,room='hall',wet=.5,pan=-.45).sing("r:6 r:2 B5:1 D6 F#6:2' | r:6 | r:2 C#6:1 E6 G6:2' | r:6 | r:6 | r:6 | r:1 B5:1 C#6 D6 F#6:2' | r:6 r:2 F#6:1 D6 B5:2' | r:6 | r:2 E6:1 D6 B5:2' | r:6 | r:2 A5:1 C#6 E6:2' | r:12 / A6:3 F#6:3 | E6:6' | r:3 F#6:1 E6 D6 | E6:6' | B6:3 G6 | F#6:6 | G6:3 E6 | C#6:5'",.55,.2)
    w=C.part('shimmer','surf','brush',-36,room='hall',wet=.4)
    for k in range(6): w.wash(k*8+1,3,.5 if k%2 else .7,900,6000)
    return C

def city():
    C=Cue('city',76,4,16,'F#m')
    ch=C.harmony([("F#2 E3 G#3 C#4",4),("D2 F#3 A3 C#4",4),("B1 F#3 A3 D4",4),("G#2 E3 B3 D4",2),("C#2 F3 B3 D4",2),("D2 F#3 A3 C#4",4),("C#2 E3 A3 C#4",2),("B1 F#3 A3 D4",2),("E2 F#3 A3 D4",2),("E2 E3 G#3 D4",2),("A1 E3 G#3 C#4",2),("C#2 F3 B3 C#4",2),
        ("D2 F#3 A3 C#4",4),("C#2 E3 A3 C#4",4),("C#2 E3 G#3 B3",4),("B1 D3 F#3 A3",4),("G2 D3 F#3 B3",4),("G#2 D3 E3 B3",4),("A2 E3 F#3 C#4",4),("E2 F#3 A3 D4",2),("C#2 F3 B3 C#4",2)])
    w=[(0,.8),(14,.95),(20,1.05),(31,.78),(36,.9),(52,1.1),(60,1.),(64,.78)]
    C.part('bed','low strings','sord',-25.5,body='viola',room='hall',wet=.35,players=5,width=.5,atk=1.8,eq=lambda f:lp(f,1900,1)).hair(*w).pad([(' '.join(v.split()[1:]),d) for v,d in ch],.48,spread=.4)
    C.part('bed','double bass','bass',-26,room='chamber',wet=.22,pan=.1,players=2,width=.08,atk=1.1).hair(*w).sing("F#2:3.5 E2:.5 | D2:3.5 C#2:.5 | B1:3.5 A1:.5 | G#1:2 C#2 | D2:4 | C#2:2 B1 | E2:4 | A1:2 C#2' / D2:4 | C#2:3 B1:.5 A1:.5 | G#1:2 C#2:2 | B1:4 | G1:4 | G#1:4 | A1:4 | E2:2 C#2'",.55,.08)
    C.part('bed','glass','glass',-30,room='vast',wet=.6,width=1.5,hum=.02).hair(*w).fig([(tr(' '.join(v.split()[1:]),12),d) for v,d in ch],["0.2.1...","2...0.1.","1.0...2.","0.2.","1.2.","..1.0.2."],.42)
    vb=[("A3 C#4 E4 G#4",4),("F#3 A3 C#4 E4",4),("A3 D4 F#4 C#5",4),("B3 D4 G#4",2),("B3 F4 G#4",2),("A3 C#4 F#4",4),("A3 C#4 E4",2),("A3 D4 F#4",2),("A3 D4 F#4",2),("G#3 D4 F#4",2),("G#3 C#4 E4",2),("G#3 B3 F4",2),("F#3 A3 C#4 E4",4),("E3 A3 C#4 E4",4),("E3 G#3 B3 E4",4),("F#3 A3 D4",4),("F#3 B3 D4",4),("G#3 B3 D4",4),("A3 C#4 E4",4),("A3 D4 F#4",2),("B3 C#4 F4",2)]
    C.part('harmony','vibraphone','vibe',-24.5,room='chamber',wet=.35,pan=-.25,width=.8,hum=.010).hair(*w).fig(vb,["..(0123)....3.","(012)....(13)..","...(0123)..2.",".(012)..","(012)...",".(012)...2..","(02).1.",".(012)..","(012)...","..(12).",".(012)..","(012)..."],.48,roll=.010,acc=(1.,.92,.95,.9))
    C.part('harmony','piano','piano',-25,room='chamber',wet=.28,sym=.10,pan=.22,hum=.010).hair(*w).fig([(' '.join(v.split()),d) for v,d in ch],["0..1..2.","0...3.1.","0..2..3.","0.2.","0.3.","0..1.32.","0..2","0.1.","0.3.","0..1","0.2.","0.13"],.42)
    C.part('melody','muted trumpet','harmon',-18.5,room='hall',wet=.42,pan=.05,lag=.03,porta=1.4).hair((0,.85),(18,1.05),(30,.8),(48,.9),(58,1.1),(64,.8)).sing("r:.5 A4 C#5:1 G#5:2 | F#5:.67 C#5:3d' r:.33 / r:.5 B4 D5:1 A5:2 | G#5:.67 D5:3d' r:.33 / r:.33 C#5:.67 F#5:1 B5:2 | A5:1.33 G#5:.67 F#5:1.33 E5:.67 | B4:1.5 A4:.5 F#4:1 G#4 | A4:2.6' r:1.4 / r:16 / r:.5 D5 F#5:1 C#5:2 | B4:.67 G#4:3d' r:.33 / r:.5 E4 A4:1 F#5:2g | E5:1.33 C#5:.67 B4:1.6'",.66,.24)
    C.part('melody','vibraphone','vibe',-21,room='chamber',wet=.35,pan=-.2,width=.4,lag=.015).keys("r:28 | r:2.5 E5:.5 G#5 B5 / C#6:1 A5 D5:1.5 F#5:.5 | E5:1 A5:1.5 C#6:.5 A5:1 / B5:1 G#5 C#5:1.5 E5:.5 | D5:1 F#5:1.5 A5:.5 B5:1 / r:3 A5:.5 F#5 | r:2 E5:.5 D5 B4:1 | r:4 | r:2 G#5:.5 F5 C#5:1",.55,.2,ring=1.)
    mr=C.part('pulse','marimba','marimba',-25.5,room='chamber',wet=.25,pan=-.3,width=.5,hum=.004).hair(*w); mr.fig([(' '.join(v.split()[1:]),d) for v,d in ch],["0.10.20.10.2.012","0.10.20.10.21.20","1.20.21.20.1.210","0.10.20.","1.20.12."],.46,step=.25,acc=(1.,.55,.72,.6),hold=.5,roll=0)
    C.part('pulse','bass pizz','bpizz',-25.5,body='bass',room='near',wet=.2,pan=.08,hum=.005).keys("F#2:1.5 F#2:1 C#2:1.5 | D2:1.5 D2:1 A2:1 C#2:.5 | B1:1.5 B1:1 F#2:1.5 | G#1:1.5 G#1:.5 C#2:1.5 C#2:.5 | D2:1.5 D2:1 A2:1.5 | C#2:1.5 C#2:.5 B1:1.5 F#2:.5 | E2:1.5 E2:1 B1:1.5 | A1:1.5 E2:.5 C#2:2 | D2:1.5 D2:1 A2:1.5 | C#2:1.5 C#2:1 A1:1 B1:.5 | C#2:1.5 G#2:1 C#2:1.5 | B1:1.5 B1:1 F#2:1.5 | G1:1.5 G1:1 D2:1.5 | G#1:1.5 G#1:1 E2:1.5 | A1:1.5 A1:1 E2:1.5 | E2:1.5 E2:.5 C#2:2",.62,.05,ring=.2)
    C.part('pulse','rails','brush',-31,room='near',wet=.3,pan=.25,hum=.003).beat('train','94.25.3.94.25.33',16,.55,step=.25)
    C.part('pulse','low drum','low',-31,room='chamber',wet=.25,hum=.004).beat('low','8.......5..3....',16,.55,step=.25,n=30,acc=(1,))
    g=C.part('shimmer','glass lights','glass',-27,room='vast',wet=.55,width=1.6,hum=.012).hair(*w); b=0
    for k,(x,d) in enumerate(ch):
        n=[m(q)+24 for q in x.split()[1:]]; sq=[2,0,1,2,1,0]
        for j in range(int(round(d/ (2/3)))):
            if (k+j)%4!=3: g.hit(b+j*2/3,2.,[n[sq[(j+k)%6]]],.34+.12*((j*5+k)%3),0)
        b+=d
    C.part('shimmer','celesta','celesta',-31,room='vast',wet=.5,pan=.45,hum=.01).keys("r:4 | r:2 C#6:.5 E6 A6:1 | r:4 | r:2 B5:.5 F6 G#6:1 | r:4 | r:2 F#6:.5 D6 A5:1 | r:4 | C#6:.5 E6 G#6 B6 r:2 | r:4 | r:2.5 E6:.5 A6 C#6 | r:4 | r:2 A6:.5 F#6 D6:1 | D6:.5 F#6 C#7:3 | r:4 | r:1 E6:.5 A6 F#7:2 | r:2 F6:.5 G#6 B6:1",.42,.1,ring=1.5)
    C.part('shimmer','harmonics','sord',-30,room='vast',wet=.6,players=5,width=.8,atk=3.,vibx=.4).hair(*w).pad([("G#5 C#6",4),("F#5 C#6",4),("F#5 D6",4),("G#5 D6",2),("G#5 D6",2),("F#5 C#6",4),("E5 C#6",2),("F#5 D6",2),("F#5 D6",2),("G#5 D6",2),("G#5 C#6",4),("A5 C#6",4),("A5 E6",4),("G#5 E6",4),("F#5 D6",4),("F#5 D6",4),("G#5 E6",4),("A5 E6",4),("A5 D6",2),("G#5 C#6",2)],.4)
    return C

def crossing():
    C=Cue('crossing',64,4,16,'Dm-D',rub=(-.012,-.006,-.004,.022))
    ch=C.harmony([("Bb1 F3 A3 D4",4),("Bb1 E3 G3 C4",4),("A1 F3 A3 D4",4),("A1 E3 G3 C4",4),("G1 F3 Bb3 D4",4),("Eb2 G3 Bb3 D4",4),("E2 G3 Bb3 C4",4),("F2 A3 C4 F4",2),("A1 A3 C4 F4",2),("Bb1 F3 A3 D4",4),("C2 E3 G3 C4",4),
        ("D2 F#3 A3 D4",4),("F#2 F#3 A3 D4",4),("G2 G3 B3 D4",4),("E2 G3 B3 D4",2),("A2 G3 B3 D4",2),("A1 F#3 A3 D4",4),("A1 E3 G3 D4",2),("A1 E3 G3 C#4",2)])
    w=[(0,.62),(6,.8),(15,.7),(22,.86),(30,.78),(37,1.),(40,1.18),(47,1.),(56,1.12),(63,.66),(64,.62)]
    C.part('bed','low strings','cello',-25,room='vast',wet=.36,players=6,width=.45,atk=2.2).hair(*w).pad([(' '.join(v.split()[:3]),d) for v,d in ch],.55,spread=.3)
    C.part('bed','basses','bass',-27,room='vast',wet=.28,pan=.2,players=3,width=.15,atk=1.8).hair(*w).sing("Bb1:8 | A1:8 | G1:4 | Eb2:4 | E2:4 | F2:2 A1 | Bb1:4 | C2:4 | D2:4 | F#1:4 | G1:4 | E2:2 A1 | A1:8'",.55,.05)
    C.part('bed','low choir','voice',-28,body='mm',room='vast',wet=.55,players=6,width=.6,atk=1.8).hair(*w).pad([(' '.join(v.split()[1:3]),d) for v,d in ch],.5,spread=.4)
    cv=[("F4 D5",4),("G4 E5",4),("F4 D5",4),("G4 C5",4),("F4 D5",4),("G4 D5",4),("G4 C5",4),("F4 C5",4),("F4 D5",4),("G4 E5",4),("A4 F#5",4),("A4 D5",4),("B4 D5",4),("G4 D5",4),("A4 F#5",4),("G4 E5",4)]
    for bd,lv,hh in (('oo',-26,[(0,.9),(34,1.),(40,.8),(64,.85)]),('ah',-26,[(0,.0),(30,.12),(37,.6),(40,1.15),(48,1.),(56,1.12),(63,.2),(64,0)])):
        k=[(a,b*np.interp(a,*zip(*w))) for a,b in hh]; q=C.part('harmony','women '+bd,'voice',lv,body='A_'+bd,room='vast',wet=.6,players=7,width=.75,atk=1.5).hair(*k); q.pad(cv,.55,spread=.35)
        q=C.part('harmony','men '+bd,'voice',lv-1,body='T_'+bd,room='vast',wet=.55,players=6,width=.7,atk=1.5,vibx=.8).hair(*k); q.pad([(' '.join(v.split()[2:]),d) for v,d in ch],.55,spread=.35)
    lg="F4:2 A4 | E5:4 | D5:2 A4:6' / G4:2 Bb4 | F5:4 | E5:2 Bb4 | A4:4' / A4:2 D5 | A5:3 G5:1 | F#5:4 | E5:1 D5 A4:2' / G4:1 B4 F#5:2 | E5:1 B4:3' / A4:1 D5 A5:2 | E5:3.5'"
    dyn=((0,.7),(20,.9),(31,.75),(38,1.05),(42,1.2),(48,.95),(58,1.18),(64,.7))
    s=C.part('melody','violins','violin',-19.5,room='vast',wet=.42,pan=-.22,players=9,width=.45,lag=.015,porta=1.3).hair(*dyn); s.sing(lg,.64,.2,players=8); s.sing(tr(lg,12),.46,.2,players=7)
    C.part('melody','celli','cello',-25,room='vast',wet=.4,pan=.35,players=5,width=.2,lag=.02,porta=1.3).hair(*dyn).sing(tr(lg,-12),.6,.2)
    C.part('melody','soprano','voice',-26,body='S_ah',room='vast',wet=.75,pan=.05,lag=.03,vibx=1.3,porta=1.3).hair((0,.8),(32,.9),(40,1.15),(64,.75)).sing(lg,.62,.2)
    C.part('melody','horn','horn',-26,room='vast',wet=.55,pan=.3).sing("r:36 | r:2 G4:1 C5 | D5:3 A4:1 | F#4:1 A4 D5:2' | r:1 D4:1 G4 B4 | G4:4' | r:2 F#4:1 A4 | G4:3'",.62,.2)
    hv=[(' '.join(v.split()+[NM[m(x)%12]+str(m(x)//12) for x in v.split()[1:]]),d) for v,d in ch]
    C.part('pulse','harp','harp',-25,room='hall',wet=.42,pan=-.3,width=.7,hum=.008).hair(*w).fig(hv,["01234543","0.123456","01235432","0.213454","0123","0.23"],.52,acc=(1.,.75,.88,.78),roll=.0)
    C.part('pulse','engine','low',-29,room='hall',wet=.35).hair(*w).beat('low','8.5...4.',16,.55,n=29,acc=(1,))
    C.part('pulse','timpani','timp',-31,room='vast',wet=.4).hair(*w).drums("Bb2:4 | r:4 | A2:4 | r:3 A2:1 | G2:4 | Eb3:4 | E3:4 | F2:3 A2:1 | Bb2:4 | C3:2 C3:1 C3:1 | D3:4 | F#2:4 | G2:4 | E3:2 A2 | A2:4 | A2:2 A2:1 A2:1",v=.5)
    s=C.part('shimmer','high strings','sord',-28,room='vast',wet=.6,players=8,width=.85,atk=3.,vibx=.6).hair(*w); s.pad([("D6 A6",4),("E6 G6",4),("D6 A6",4),("C6 G6",4),("D6 F6",4),("D6 G6",4),("C6 G6",4),("C6 F6",4),("D6 F6",4),("E6 G6",4),("F#6 A6",4),("D6 A6",4),("D6 B6",4),("D6 B6",4),("D6 A6",4),("D6 G6",2),("C#6 G6",2)],.4)
    C.part('shimmer','glass','glass',-29,room='vast',wet=.55,width=1.4,hum=.016).hair(*w).fig([(tr(' '.join(v.split()[1:]),24),d) for v,d in ch],["..0.2.1.","2...1.0.",".1...2..","0..2..1."],.42)
    C.part('shimmer','celesta','celesta',-30,room='vast',wet=.55,pan=.4,hum=.012).keys("r:4 | r:2 G5:.5 C6 E6:1 | r:4 | r:2 G5:.5 C6 G6:1 | r:4 | r:2 D6:.5 G6 Bb6:1 | r:4 | r:2 C6:.5 F6 A6:1 | r:4 | r:1 G5:.5 C6 E6 G6 C7:1 | F#6:1 A6 E7:2 | D7:1 A6:3 | G6:1 B6 F#7:2 | E7:1 B6:3 | A6:1 D7 A7:2 | r:2 G6:.5 E6 C#6:1",.45,.1,ring=2.)
    w2=C.part('shimmer','light','brush',-36,room='vast',wet=.5); w2.wash(36,4,.8,2200,11000); w2.wash(6,3,.3,900,5000); w2.wash(22,3,.35,900,5000); w2.wash(56,3,.3,1200,7000)
    return C

def title():
    C=Cue('title',60,4,10,'D',tail=5.,tempo=None,target=-23)
    C.harmony([("D2 A3 D4 F#4",12),("G2 B3 D4 F#4",12),("B1 A3 D4 F#4",6),("D2 A3 D4 F#4",10)])
    C.part('title','piano','piano',-20,room='chamber',wet=.34,sym=.16,hum=0.).keys([(.6,3.2,[66],'',.36),(1.72,3.,[69],'',.42),(2.80,3.6,[76],'',.56),(5.05,2.8,[74],'',.47),(6.20,5.6,[69],'',.36), (9.0,3.,[50,57],'',.16),
        (12.6,3.4,[67],'',.36),(13.68,3.,[71],'',.42),(14.74,4.6,[78],'',.56),(14.80,8.,[43],'',.27),(17.05,3.2,[76],'',.46),(18.24,5.4,[71],'',.35),(20.6,3.,[62],'',.24),(21.7,3.,[59],'',.22),
        (24.8,3.2,[66],'',.34),(25.84,3.,[69],'',.40),(26.9,3.4,[76],'',.54),(26.96,4.4,[47,54],'',.26),(29.2,3.,[74],'',.46),(30.5,7.4,[69],'',.36),(31.4,8.6,[38,45],'',.26),(33.6,6.,[78],'',.22),(35.4,5.,[81],'',.16)],v=1.,arc=0.)
    C.part('title','far strings','sord',-36,room='vast',wet=.9,players=5,width=.8,atk=5.,vibx=.6).hair((0,.2),(6,.5),(11,.9),(18,1),(24,.6),(31,1.1),(38,.3),(40,0)).pad([("D4 A4",12),("D4 B4",12),("D4 F#4",6),("D4 A4",10)],.4)
    return C

def roost():
    C=Cue('roost',68,4,16,'G',rub=(-.016,-.008,-.004,.03),target=-20)
    ch=C.harmony([("G2 D3 G3 B3 D4",4),("E2 B2 G3 B3 D4",4),("C3 G3 C4 D4 G4",4),("A2 E3 G3 C4 E4",2),("D3 A3 C4 E4 G4",2),("B2 G3 B3 D4 G4",4),("C3 G3 C4 E4 G4",4),("A2 E3 G3 C4 E4",2),("D3 A3 C4 F#4 A4",2),("G2 D3 G3 B3 D4",4),
        ("C3 G3 C4 E4 G4",4),("B2 G3 B3 D4 G4",4),("A2 E3 G3 C4 E4",4),("E2 B2 G3 B3 D4",4),("C3 G3 B3 E4 G4",4),("C3 G3 A3 D#4 G4",4),("D3 G3 B3 D4 G4",4),("D3 A3 C4 G4 A4",2),("D3 A3 C4 F#4 A4",2)])
    w=[(0,.8),(12,1.),(20,1.05),(31,.75),(40,.95),(50,1.08),(56,.95),(64,.75)]
    C.part('roost','guitar','guitar',-21.5,body='guitar',room='chamber',wet=.26,pan=-.22,width=.3,hum=.011).hair(*w).fig(ch,["0.2.3.41","0.23.4.2","0.1.3.42","0.23","0.2.","0.2.4.31","0.13.4.2","0.23","0.34","0.2.(34)..."],.56,roll=.014)
    C.part('roost','clarinet','clar',-20.5,room='hall',wet=.38,pan=.18,lag=.02).hair((0,.8),(20,1.),(32,.8),(52,1.05),(64,.75)).sing("B4:1.33 D5:.67 A5:2 | G5:1 D5:2.7' r:.3 / C5:1.33 E5:.67 B5:2 | A5:1 E5:2.7' r:.3 / D5:1 G5 D6:2 | C6:1 B5 A5:1.5 G5:.5 | A5:1.5 G5:.5 E5:1 F#5 | G5:3' r:1 / r:1 B4:.5 G4:.5 C4:2 | D4:1 G4:2.6' r:.4 / r:1 C5:.5 A4:.5 E4:2 | G4:1 B4:2.6' r:.4 / C5:1 E5 B5:2 | A5:1.5 G5:.5 D#5:2 | D5:3 B4:1 | A4:3' r:1",.58,.25)
    C.part('roost','cello','cello',-25,room='hall',wet=.4,pan=.3,atk=1.6).hair(*w).sing("G2:4 | E2:4 | C3:4 | A2:2 D3 | B2:4 | C3:3 B2:1 | A2:2 D3 | G2:4' / E3:4 | D3:4 | C3:3 D3:1 | E3:2 B2 | G3:2 E3 | D#3:2 C3 | D3:4 | D3:3 A2:1'",.52,.1)
    C.part('roost','strings','sord',-27,room='hall',wet=.5,players=5,width=.7,atk=2.4).hair(*w).pad([("B3 G4",8),("C4 G4",4),("C4 E4",2),("C4 G4",2),("D4 G4",4),("E4 G4",4),("C4 E4",2),("C4 F#4",2),("B3 D4",4),("E4 G4",4),("D4 G4",4),("C4 G4",4),("B3 G4",4),("B3 G4",4),("C4 G4",4),("D4 G4",4),("C4 G4",2),("C4 F#4",2)],.42)
    C.part('roost','piano','piano',-26,room='chamber',wet=.36,sym=.14,pan=-.05,hum=.014).keys("r:4 | r:3 D5:.5 G5 | r:4 | r:3 C5:.5 E5 | r:4 | r:2 E5:.5 G5 C6:1 | r:4 | r:1 D5:.5 G5 B5:1.5 r:.5 | r:3 E5:.5 G5 | r:2 G5:.5 B5 D6:1 | r:4 | r:2 G5:.5 D6 B5:1 | r:4 | r:2.5 C6:.5 G5:1 | r:1 B5:.5 D6 G6:2 | r:4",.40,.15,ring=1.5)
    return C

def credits():
    C=Cue('credits',72,4,20,'Bb',rub=(-.014,-.006,-.004,.024),target=-19)
    ch=C.harmony([("Bb1 F3 Bb3 D4",4),("G2 F3 Bb3 D4",4),("Eb2 G3 Bb3 D4",4),("C2 G3 Bb3 Eb4",2),("F2 G3 Bb3 Eb4",2),("D2 F3 Bb3 D4",4),("Eb2 G3 Bb3 Eb4",2),("C2 G3 Bb3 Eb4",2),("C2 G3 Bb3 Eb4",2),("F2 A3 C4 Eb4",2),("Bb1 F3 Bb3 D4",4),
        ("Eb2 G3 Bb3 F4",4),("D2 F3 Bb3 D4",4),("D2 F3 A3 C4",4),("C2 G3 Bb3 Eb4",4),("Ab2 G3 C4 Eb4",4),("A2 F3 C4 Eb4",4),("Bb2 F3 G3 D4",4),("F2 G3 Bb3 Eb4",2),("F2 A3 C4 Eb4",2),("Bb1 F3 Bb3 D4",4),("G2 F3 Bb3 D4",4),("Eb2 Gb3 Bb3 C4",4),("F2 G3 Bb3 Eb4",2),("F2 A3 C4 Eb4",2)])
    w=[(0,.75),(12,.95),(22,1.05),(31,.8),(44,1.),(58,1.15),(64,1.),(72,.85),(80,.7)]
    C.part('credits','piano','piano',-23,room='chamber',wet=.28,sym=.13,pan=-.12,hum=.009).hair(*w).fig([(' '.join(v.split()+[NM[m(v.split()[1])%12]+str(m(v.split()[1])//12)]),d) for v,d in ch],["0.123.21","0.12.321","0.12.342","0.23","0.32","0.123.21","0.23","0.13","0.23","0.12","0.12.(34).."],.48,acc=(1.,.78,.88,.8))
    C.part('credits','cello','cello',-20.5,room='hall',wet=.4,pan=.12,lag=.018,porta=1.4,vibx=1.15).hair((0,.8),(20,1.05),(32,.8),(64,.95),(80,.75)).sing(tr(A_,-16)+" / r:16 / C4:2 Bb3 | Eb3:2 F3 | Bb3:2 G3 | F3:3 r:1 / D3:1 F3 C4:2 | Bb3:1 F3:3' | Gb3:1 Bb3 Eb4:2 | D4:1 C4:3'",.68,.25)
    C.part('credits','viola','viola',-21.5,room='hall',wet=.42,pan=-.2,lag=.02,porta=1.3).hair((0,.8),(32,.85),(57,1.12),(80,.75)).sing("r:32 / "+tr(B_,-4)+" / D5:2 Bb4 | F4:4' | Eb4:2 Gb4 | G4:2 A4:1.8'",.62,.25)
    C.part('credits','strings','sord',-26.5,room='hall',wet=.48,players=6,width=.75,atk=2.).hair((0,.2),(14,.5),(32,.9),(58,1.1),(72,.85),(80,.45)).pad([(' '.join(v.split()[1:]),d) for v,d in ch],.48)
    C.part('credits','bass','bpizz',-28,body='bass',room='chamber',wet=.25,pan=.1).keys("r:32 | Eb2:3 Bb1:1 | D2:4 | D2:3 A1:1 | C2:3 G1:1 | Ab1:4 | A1:3 F2:1 | Bb1:3 F2:1 | F2:2 F1:2 | Bb1:3 F2:1 | G1:4 | Eb2:3 Bb1:1 | F1:4",.55,.1,ring=.5)
    return C

def ending():
    B=[1.]*(23*4)
    for a,b,q in ((0,8,1.10),(36,40,1.04),(60,64,1.03),(64,68,1.08),(68,72,1.16),(72,76,1.22),(76,80,1.35),(80,92,1.28)): B[a:b]=[q]*(b-a)
    C=Cue('ending',80,4,23,'D',tail=6.,tempo=B,target=-17)
    ch=C.harmony([("D2 A3 D4 F#4",4),("A1 A3 D4 E4",4),("D2 A3 D4 F#4",4),("B1 A3 D4 F#4",4),("G2 B3 D4 F#4",4),("E2 B3 D4 G4",2),("A2 B3 D4 G4",2),("F#2 A3 D4 F#4",4),("G2 B3 D4 G4",2),("E2 B3 D4 G4",2),("E2 B3 D4 G4",2),("A1 A3 C#4 G4",2),("D2 A3 D4 F#4",2),("D2 B3 D4 G4",2),
        ("G2 B3 D4 F#4",4),("F#2 A3 D4 F#4",4),("A2 A3 C#4 F#4",4),("G2 B3 D4 G4",2),("E2 B3 D4 G4",2),("C2 B3 E4 G4",4),("C#2 A3 E4 G4",4),("D2 B3 D4 F#4",4),("A1 B3 D4 G4",2),("A1 A3 C#4 G4",2),("D2 A3 D4 F#4",2),("G2 B3 D4 G4",2),("D2 A3 D4 F#4",4),("D2 A3 D4 F#4",12)])
    full=[(0,.0),(4,.2),(7.9,.6),(8,.64),(20,.78),(28,.95),(36,.86),(40,.84),(52,.98),(64,1.12),(66,1.18),(72,1.1),(76,1.2),(78,.92),(80,0),(92,0)]; mid=[(a,b*(.85 if a<40 else 1)) for a,b in full]; core=ch[:-1]; hi=[(' '.join(v.split()[1:]),d) for v,d in core]; E='all'
    C.part(E,'piano','piano',-24,room='hall',wet=.34,sym=.16,hum=.002).keys([(.4,3.,[66],'',.42),(1.5,3.,[69],'',.48),(2.5,3.,[76],'',.62),(4.6,2.6,[74],'',.52),(5.7,3.,[69],'',.42),(80.6,3.4,[66],'',.36),(81.7,3.,[69],'',.42),(82.8,3.6,[76],'',.56),(82.86,3.6,[43,50],'',.28),(85.,3.,[74],'',.44),(86.2,6.,[69],'',.34),(87.2,6.,[38,45],'',.30)],v=1.,arc=0.)
    C.part(E,'low strings','cello',-23,room='hall',wet=.36,players=7,width=.45,atk=1.6).hair(*full).pad([(' '.join(v.split()[:3]),d) for v,d in core],.72,spread=.35)
    C.part(E,'basses','bass',-24,room='hall',wet=.28,pan=.25,players=4,width=.15).hair(*full).sing("r:4 | A1:4 | D2:4 | B1:4 | G1:4 | E2:2 A1 | F#1:4 | G1:2 E2 | E2:2 A1 | D2:4' / G1:4 | F#1:4 | A1:4 | G1:2 E2 | C2:4 | C#2:4 | D2:4 | A1:4' / D2:2 G1 | D2:4'",.75,.05)
    s=C.part(E,'violins','violin',-19.5,room='hall',wet=.38,pan=-.25,players=10,width=.45,porta=1.25,lag=.012).hair(*full); t="r:8 / "+A_+" / "+B_+" / F#5:1 A5 E6:2 | D6:4d'"; s.sing(t,.80,.2,players=9); s.sing(tr(t.replace('E6:2 | D6','E5:2 | D5'),12),.62,.2,players=8)
    C.part(E,'violas','viola',-24,room='hall',wet=.38,pan=.12,players=6,width=.3).hair(*mid).sing("r:8 | A4:2 D4 | F#4:3 E4:1 | D4:2 B3 | D4:4 | F#4:2 A4 | B4:2 G4 | G4:2 G4 | F#4:2 G4 / B4:2 B3 | F#4:2 A4 | C#5:2 A4 | B4:2 G4 | E4:2 B4 | A4:2 G4 | F#4:2 F#5 | D5:2 C#5 / A4:2 B4 | F#4:4d",.7,.15)
    C.part(E,'horns','horn',-22.5,room='hall',wet=.45,pan=-.1,players=4,width=.3).hair((0,0),(8,.7),(24,.95),(40,1.),(66,1.15),(78,1.),(80,0)).sing("r:8 | D4:4 | r:1 A3:1 D4 F#4 | G4:3 F#4:1 | E4:2 G4 | A4:3 F#4:1 | D4:1 E4 G4 B4 | B4:2 A4:1 G4 | F#4:1 A4 D5 B4' / B4:3 A4:1 | F#4:1 A4 D5:2 | C#5:3 A4:1 | B4:1 G4 E4:2 | E4:1 G4 B4:2 | A4:1 G4 E4:2 | D4:1 F#4 D5:2 | D5:2 C#5' / D5:2 B4 | A4:4d'",.82,.2)
    C.part(E,'brass','cornet',-25,room='hall',wet=.42,pan=.2,players=3,width=.25).hair((0,0),(39,0),(40,.7),(56,.95),(66,1.1),(76,1.15),(80,0)).pad([(' '.join(v.split()[2:]),d) for v,d in core],.8,spread=.3)
    C.part(E,'tuba','tuba',-26,room='hall',wet=.3,pan=.2).hair((0,0),(7,0),(8,.6),(40,.9),(76,1.1),(80,0)).pad([(v.split()[0],d) for v,d in core],.75)
    cv=[("A4 D5",4),("A4 D5",4),("A4 F#5",4),("A4 D5",4),("B4 D5",4),("B4 D5",4),("A4 F#5",4),("B4 G5",4),("B4 E5",2),("A4 E5",2),("A4 F#5",2),("B4 D5",2),("B4 F#5",4),("A4 F#5",4),("A4 E5",4),("B4 E5",4),("B4 G5",4),("A4 G5",4),("B4 F#5",4),("B4 G5",2),("A4 E5",2),("A4 F#5",2),("B4 G5",2),("A4 F#5",4)]
    ck=[(0,0),(4,.15),(8,.42),(28,.72),(36,.7),(40,.86),(56,1.),(66,1.18),(76,1.22),(79,.7),(80,0)]
    C.part(E,'women','voice',-23.5,body='S_ah',room='vast',wet=.5,players=10,width=.75,atk=1.2).hair(*ck).pad(cv,.72,spread=.35); C.part(E,'men','voice',-24.5,body='B_ah',room='vast',wet=.45,players=9,width=.65,atk=1.2,vibx=.8).hair(*ck).pad(hi,.72,spread=.35)
    hv=[(' '.join(v.split()+[NM[m(x)%12]+str(m(x)//12) for x in v.split()[1:]]),d) for v,d in core]
    C.part(E,'harp','harp',-27,room='hall',wet=.4,pan=-.4,width=.5).hair((0,0),(7,0),(8,.8),(40,1.),(76,1.1),(77,0)).fig(hv,["01234543","01234565","0123","0123"],.7,acc=(1.,.78,.9,.8),roll=0)
    C.part(E,'timpani','timp',-26,room='hall',wet=.4,pan=.1).hair((0,.0),(5,.3),(8,.8),(40,.95),(76,1.1)).drums("r:4 | A2:1 A2:1 A2:.5 A2 A2 A2 | D3:3 A2:1 | B2:4 | G2:3 D3:1 | E3:2 A2:1 A2 | F#2:4 | G2:2 E3 | E3:2 A2:1 A2:.5 A2 | D3:3 D3:1 / G2:3 D3:1 | F#2:4 | A2:3 A2:1 | G2:2 E3 | C3:3 C3:1 | C#3:3 C#3:.5 C#3 | D3:2 D3:1 D3:.5 D3 | A2:1 A2 A2:.5 A2 A2 A2 / D3:2 G2 | D3:4",v=.8)
    C.part(E,'low drum','low',-28,room='hall',wet=.4).hair((0,0),(8,.5),(40,.9),(76,1.1),(80,0)).beat('low','9.....5.',20,.8,n=30,acc=(1,))
    C.part(E,'glock','glock',-31,room='vast',wet=.5,pan=.35).keys("r:40 / "+tr(B_,12).replace("'","")+" / F#6:1 A6 E7:2 | D7:4",.5,.1,ring=1.5)
    q=C.part(E,'cymbals','brush',-31,room='hall',wet=.4); q.wash(5,3,.6); q.wash(36,4,.8); q.wash(60,4,.7); q.wash(69,3,1.); q.wash(74.5,1.5,.9)
    return C

CUES=dict(marsh=marsh,town=town,coast=coast,city=city,crossing=crossing,title=title,roost=roost,credits=credits,ending=ending)
ACTS=('marsh','town','coast','city','crossing')
def encode(x,path,q):
    """Trims the silence, keeps no more of the top than there is, writes beside and moves into place."""
    tmp=path+f'.{os.getpid()}.tmp'; n=x.shape[1]; e=np.maximum.accumulate(np.abs(x).max(0)[::-1])[::-1]; k=min(n,int((e>db(-74)).sum())+SR//8); x=x[:,:k]; f,p=signal.welch(x,SR,nperseg=2048); p=p.sum(0); top=lambda a:10*np.log10(p[f>a].sum()/p.sum()+1e-15)
    rate=22050 if top(9500)<-66 else 32000 if top(14000)<-64 else SR; side=np.sqrt(((x[0]-x[1])**2).mean()/((x[0]+x[1])**2).mean()+1e-12)
    if rate!=SR: x=signal.resample_poly(x,1,2,axis=1) if rate==22050 else signal.resample_poly(x,320,441,axis=1)
    y=x.mean(0) if side<.06 else x.T
    with sf.SoundFile(tmp,'w',rate,1 if y.ndim==1 else 2,format='OGG',subtype='VORBIS',compression_level=q) as g:
        for i in range(0,len(y),rate): g.write(y[i:i+rate])
    os.replace(tmp,path); return os.path.getsize(path)
def table():
    L=[]
    for k,f in CUES.items():
        p=os.path.join(OUT,k+'.txt')
        if os.path.exists(p): L.append(open(p).read())
    L=[l for t in L for l in t.splitlines()]; L=[l for l in L if not l.startswith('chord ')]+[l for l in L if l.startswith('chord ')]; p=os.path.join(MUS,'music.txt'); open(p+'.tmp','w').write('\n'.join(L)+'\n'); os.replace(p+'.tmp',p)
if __name__=='__main__':
    import time; os.makedirs(MUS,exist_ok=True); args=[a for a in sys.argv[1:] if not a.startswith('-')] or list(CUES)
    for k in args:
        t0=time.time(); c0=time.process_time(); C=CUES[k](); t1=time.time(); st=C.render(); tot=0; mix=sum(st.values()); tp=tpeak(mix)
        if tp>-1.2:
            g=db(-1.2-tp)
            if tp>1.5: print(f'  {k}: peak {tp:.1f} dBTP before the ceiling')
        lim=mix
        for s,x in st.items():
            y=x if len(st)>1 else limit(x,-1.4); tot+=encode(y,os.path.join(MUS,f'{k}_{s}.ogg' if k in ACTS else f'{k}.ogg'),{'title':.85}.get(k,.97))
        open(os.path.join(OUT,k+'.txt'),'w').write('\n'.join([f'{k} {C.L:.6f} {C.bpm:g} {C.bpb} {C.key} {C.gain:g}']+[f'chord {k} {b:g} '+','.join(str(int(n)) for n in ns) for b,ns in C.chords])+'\n'); table()
        np.savez_compressed(os.path.join(OUT,k+'_log.npz'),log=np.array([(b,d,n) for p in C.parts for b,d,n,_ in p.log]),who=np.array([w for p in C.parts for *_,w in p.log])); sf.write(os.path.join(OUT,k+'_mix.wav'),mix.T,SR,subtype='PCM_16')
        print(f'{k:9s} L {C.L:.2f}s  {lufs(mix):.1f} LUFS  peak {tp:.1f} dBTP  '+' '.join(f'{s} {lufs(x):.1f}' for s,x in st.items())+f'  {tot/1e6:.2f} MB  {t1-t0:.0f}+{time.time()-t1:.0f}s cpu {time.process_time()-c0:.0f}s',flush=True)
