"""Forty seconds for the trailer: the bird alone, the others arriving, everyone, the last word on the piano. -> out/trailer.wav"""
from score import *
def trailer():
    C=Cue('trailer',72,4,11,'D',tail=40-11*4*60/72,target=-16)
    ch=C.harmony([("D2 A3 D4 F#4",4),("B1 A3 D4 F#4",4),("G2 B3 D4 F#4",4),("E2 B3 D4 G4",2),("A2 B3 D4 G4",2),("F#2 A3 D4 F#4",4),("G2 B3 D4 G4",4),("C2 B3 E4 G4",2),("A1 A3 C#4 G4",2),("D2 A3 D4 F#4",4),("F#2 A3 D4 F#4",4),("G2 B3 D4 F#4",2),("A1 B3 D4 G4",1),("A1 A3 C#4 G4",1),("D2 A3 D4 F#4",4)])
    w=[(0,0),(4,.1),(8,.35),(16,.55),(24,.9),(27.6,1.05),(28,1.12),(39.5,1.2),(40,1.2),(41,.9),(42.5,.35),(44,.2)]; hi=[(' '.join(v.split()[1:]),d) for v,d in ch]; E='all'
    C.part(E,'piano','piano',-22,room='hall',wet=.34,sym=.16,hum=.002).keys([(.3,3.,[66],'',.46),(1.3,3.,[69],'',.52),(2.3,3.,[76],'',.68),(4.35,2.6,[74],'',.56),(5.4,3.,[69],'',.44),(6.0,3.,[47,54],'',.26),(41.6,2.4,[76],'',.40),(42.4,2.,[74],'',.36),(43.1,3.,[69],'',.30)],v=1.,arc=0.)
    C.part(E,'piano arp','piano',-26,room='hall',wet=.3,sym=.12,pan=-.15).hair((0,0),(7.9,0),(8,.8),(28,1.1),(40,.9)).fig([(' '.join(v.split()+[NM[m(v.split()[1])%12]+str(m(v.split()[1])//12)]),d) for v,d in ch[:-1]],["........","........","0.123.21","0.23","0.32","01234321","01234321","0123","0123","01234321","01234321","0123","01","01"],.55)
    C.part(E,'viola','viola',-21,room='hall',wet=.42,pan=.1,porta=1.3).sing("r:8 / G3:1 B3 F#4:2 | E4:1 B3:3 | A3:1 D4 A4:2 | G4:1 F#4 E4 D4 | E4:2 C#4:2'",.7,.2)
    s=C.part(E,'violins','violin',-19,room='hall',wet=.38,pan=-.25,players=10,width=.45,porta=1.25).hair(*w); s.sing("r:16 / A4:1c D5 A5:2 | G5:1 F#5 E5 D5 | E5:2 G5:1.8' r:.2 / F#5:1 A5 E6:2 | D6:1 A5:3 | A5:1 D6 B6:1 A6 | F#6:2.4d'",.85,.1,players=9); s.sing("r:28 / F#4:1 A4 E5:2 | D5:1 A4:3 | A4:1 D5 B5:1 A5 | F#5:2.4d'",.8,.1,players=9)
    C.part(E,'low strings','cello',-23,room='hall',wet=.36,players=7,width=.45,atk=1.4).hair(*w).pad([(' '.join(v.split()[:3]),d) for v,d in ch[:-1]]+[("D2 A3 D4",2.4)],.75,spread=.35)
    C.part(E,'basses','bass',-24,room='hall',wet=.28,pan=.25,players=4,width=.15).hair(*w).sing("r:8 | G1:4 | E2:2 A1 | F#1:4 | G1:4 | C2:2 A1 | D2:4 | F#1:4 | G1:2 A1 | D2:2.4'",.8,.05)
    C.part(E,'horns','horn',-22,room='hall',wet=.45,pan=-.1,players=4,width=.3).hair((0,0),(16,.6),(28,1.1),(44,1.2)).sing("r:16 | F#4:1 A4 D4:2 | B3:1 D4 G4:2 | E4:2 C#4:1.8' r:.2 | D4:1 F#4 A4:2 | A4:1 F#4 D4 A3 | D4:1 G4 B4:1 C#5 | D5:2.4d'",.85,.15)
    C.part(E,'brass','cornet',-24,room='hall',wet=.42,pan=.2,players=3,width=.25).hair((0,0),(23,0),(24,.6),(28,1.),(40,1.15)).pad([(' '.join(v.split()[1:]),d) for v,d in hi[:-1]]+[("D4 F#4 A4",2.4)],.85,spread=.3)
    ck=[(0,0),(8,0),(16,.35),(24,.75),(28,1.1),(40,1.2),(42.5,.5),(43,0)]
    C.part(E,'women','voice',-22.5,body='S_ah',room='vast',wet=.5,players=10,width=.75).hair(*ck).pad([("A4 D5",4),("A4 D5",4),("B4 D5",4),("B4 D5",4),("A4 F#5",4),("B4 G5",4),("B4 G5",2),("A4 E5",2),("A4 F#5",4),("A4 F#5",4),("B4 F#5",2),("B4 G5",1),("A4 E5",1),("A4 F#5",2.6)],.78,spread=.35)
    C.part(E,'men','voice',-24,body='B_ah',room='vast',wet=.45,players=9,width=.65).hair(*ck).pad(hi[:-1]+[("A3 D4 F#4",2.6)],.75,spread=.35)
    C.part(E,'timpani','timp',-23,room='hall',wet=.4).hair((0,.4),(16,.6),(28,1.1)).drums("r:16 | F#2:3 F#2:1 | G2:2 G2 | C3:1 C3 A2:.5 A2 A2 A2 | D3:3 A2:1 | F#2:2 F#2 | G2:2 A2:.5 A2 A2 A2 | D3:4",v=.85)
    C.part(E,'low drum','low',-24,room='hall',wet=.4).hair((0,0),(15.9,0),(16,.55),(28,1.05),(40.1,1.2),(40.2,0)).beat('low','9..5..7.',10,.9,n=29,acc=(1,)).drums("r:40 | F1:1",'low',1.)
    C.part(E,'glock','glock',-29,room='vast',wet=.5,pan=.35).keys("r:28 / F#6:1 A6 E7:2 | D7:1 A6:3 | A6:1 D7 B7:1 A7 | F#7:3",.5,.1,ring=1.5)
    q=C.part(E,'cymbals','brush',-27,room='hall',wet=.4); q.wash(12,4,.35); q.wash(23.5,4.5,1.); q.wash(37.5,2.5,1.)
    return C
if __name__=='__main__':
    C=trailer(); x=limit(sum(C.render().values()),-1.2); n=40*SR; x=x[:,:n]; x[:,-SR//2:]*=smooth(np.linspace(1,0,SR//2)); p=os.path.join(OUT,'trailer.wav'); sf.write(p+'.tmp',x.T,SR,subtype='PCM_24',format='WAV'); os.replace(p+'.tmp',p); print('trailer',x.shape[1]/SR,'s',round(lufs(x),1),'LUFS',round(tpeak(x),1),'dBTP')
