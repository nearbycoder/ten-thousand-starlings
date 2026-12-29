"""Writes Resources/Acts/town.json: where every card stands.
Cards that carry lettering (narrowboat, pub, mill, terrace, terrace2, phonebox, viaduct2) are never flipped and never repeated: a repeat flips every other copy."""
import json, os, re
here=os.path.dirname(os.path.abspath(__file__)); info=json.load(open(os.path.join(here,"info.json"))); L=[]
FRAME={m[1]:tuple(float(q) for q in m[2].split("|")) for m in re.finditer(r"^(\w+)\|\d+\|((?:-?[\d.]+\|){3}-?[\d.]+)\|",open(os.path.join(here,"cards.sh")).read(),re.M)}
def add(card,x,y,z,w,**k):
    """x: middle of the model's frame (the table in cards.sh), y: where the model's own ground stands, w: width of that frame.
    The game wants the middle, foot and width of the trimmed picture, so what was trimmed away (info.json) is taken off here."""
    x0,x1,y0,y1=FRAME[card]; s=w/(x1-x0); i=info.get(card) or dict(x=(x0+x1)/2,y=y0,w=x1-x0); dx=(i["x"]-(x0+x1)/2)*s
    if k.get("repeat",0)>1: k["gap"]=k.get("gap",0)+w-i["w"]*s
    d=dict(card="town/"+card,x=x+(-dx if k.get("flip") else dx),y=y+i["y"]*s,z=z,w=i["w"]*s,flip=False,sway=0,shadow=True,glow=1,tint="#ffffff",repeat=0,gap=0,jitter=0,tag=""); d.update(k)
    for q in ("x","y","w","gap"): d[q]=round(d[q],3)
    L.append(d)
Q=1.05                                     # top of the quay
# --- far: hills with their terraces, then the town's roofs in the haze
add("hills",-40,1.0,320,170,repeat=3,gap=-.4,shadow=False,tint="#d9d4ee")
add("hills",10,0.4,210,132,repeat=3,gap=-.3,flip=True,shadow=False,tint="#e6dff0")
add("mill",100,0.6,96,40); add("chimney",123,0.6,99,6.6); add("chimney",22,0.6,150,7.5,tint="#d8d2e6")
add("mill",4,0.6,156,42,tint="#dcd6ea"); add("gasometer",30,0.4,78,30)
add("gasometer",186,0.4,120,30,tint="#dcd8ea"); add("church",166,0.8,40,21.2)
add("rooftops",-96,0.8,44,37,repeat=10); add("terrace_houses",-81,0.9,28,24,repeat=13,gap=3.5,jitter=1.2)
# --- the near bank: back streets, the high street, the far side of the viaduct
add("terrace_houses",3.5,Q,13.0,24.0); add("terrace_houses",28.5,Q,13.4,24.0,flip=True,tint="#eee6f2")
add("terrace",57.0,Q,12.5,26.0); add("pub",77.6,Q,12.0,15.7); add("terrace2",97.2,Q,12.5,23.8)
add("terrace_houses",169.0,Q,13.0,24.0); add("pub",188.6,Q,12.4,15.7)
for x,z,f in ((4.6,8.5,False),(33.0,9.4,True),(69.8,9.2,False),(110.4,9.8,True),(157.4,9.0,False),(178.6,9.5,True)): add("tree",x,Q,z,11.2,sway=.25,flip=f)
ST=(48,57,66,75,84,93)                     # the six lamps of the high street; the rules use the same numbers
for x in ST: add("lamp",x,Q,4.0,1.667,tag="lamp")
for x in (11.0,26.0,106.0,161.0,174.0): add("lamp",x,Q,6.8,1.5,tag="lamp")
add("phonebox",85.95,Q,8.2,1.5); add("phonebox",24.0,Q,9.4,1.5)
add("bench",53.2,Q,3.9,3.4,tag="maud")
add("poles",-9,Q,17,18,repeat=3); add("poles",158,Q,17,18,repeat=3)
for x,z in ((57,4.1),(75,4.1),(84,4.12)): add("starlight",x,7.1,z,18.0,sway=.3,shadow=False)     # one swag from lamp to lamp; the last two lie over each other between 75 and 84
# --- canal furniture and the viaduct
add("quay",-76,0,3.0,16,repeat=12,gap=-.03); add("quay",163.5,0,3.0,16,repeat=5,gap=-.03); add("quay",118.5,0,5.15,16,repeat=3,gap=-.03,tint="#d4d0de")     # the last is the far side of the basin, under the arches
add("lockgate",20.0,0,2.6,14.0); add("footbridge",38,0,2.4,24.0)
add("viaduct",121.5,0,4.0,22.04); add("viaduct2",143.5,0,4.0,22.04)   # the arches stand at 116, 127, 138, 149
# the line comes round behind the high street and goes away behind the houses on the other side
# (each stretch runs on behind the next, so no camera finds a slit of sky between them; viaduct2 has bills pasted on it and never repeats)
for x,c in ((55.5,"viaduct2"),(77.5,"viaduct"),(99.5,"viaduct2"),(110.5,"viaduct"),(154.5,"viaduct"),(176.5,"viaduct2"),(198.5,"viaduct"),(220.5,"viaduct2"),(242.5,"viaduct")): add(c,x,0.5,17.0 if x!=110.5 else 17.1,22.08,tint="#e2dcec")
add("viaduct",-75,0.5,47.0,22.0,repeat=7,gap=-.08,tint="#d8d2e6")
for x,z,y in ((109.6,3.7,0),(155.4,3.7,0),(44.2,16.7,.5),(121.6,16.8,.5),(143.4,16.8,.5),(68.0,46.8,.5)): add("tower",x,y,z,4.6)     # the pier towers that end each stretch, with their signals
add("narrowboat",6.5,-0.02,1.6,19.8,tag="boat"); add("narrowboat2",70,-0.02,1.7,19.8,tag="boat"); add("narrowboat",172,-0.02,1.9,19.8,tag="boat")
# --- close to the eye
add("railings",-56.5,2.0,-4.2,12,repeat=5,gap=-.02); add("railings",190,2.0,-4.2,12,repeat=5,gap=-.02)     # the near bank at both ends of the act, clear of the boats; a lamp closes each run
add("lamp",-2.4,.8,-4.3,1.6); add("lamp",183.9,.8,-4.3,1.6)
add("tree",-9.5,.8,-3.7,11.2,sway=.4,shadow=False); add("tree",191.0,.8,-3.7,11.2,sway=.4,shadow=False,flip=True)     # bare planes on it, to look between
# --- smoke: the picture's foot leaves the pot 12 % in from its left side (smoke.py); only smoke has the tag, for the game lets it drift
def smoke(card,x,y,z,w,**k): L.append(dict(card="town/"+card,x=round(x+.38*w,3),y=round(y,3),z=z,w=w,flip=False,sway=0,shadow=False,glow=1,tint="#ffffff",repeat=0,gap=0,jitter=0,tag="smoke") | k)
smoke("smoke_mill",122.6,51.0,99.5,40); smoke("smoke_mill",21.6,58.0,150.5,46,tint="#dcd6ea")
for x,y,z,w in ((51.0,14.3,12.9,3.4),(72.7,15.6,12.4,3.0),(90.0,14.3,12.9,3.2),(103.2,14.4,12.9,2.8),(1.3,11.6,13.4,3.2),(33.5,11.6,13.8,3.0),(171.6,11.6,13.4,3.2),(183.6,15.6,12.8,3.0)): smoke("smoke_house",x,y,z,w)
G=[dict(tex="town/cobbles",x0=-110,x1=280,z0=5.2,z1=40,y=Q,tile=4,edge=.6,wet=.75),
   dict(tex="town/quay_stone",x0=-110,x1=110.5,z0=2.9,z1=5.6,y=Q,tile=4,edge=.25,wet=.85),dict(tex="town/quay_stone",x0=154.5,x1=280,z0=2.9,z1=5.6,y=Q,tile=4,edge=.25,wet=.85)]
A=[dict(x=38,y=3.4,hw=4,hh=3,tag="canal")]+[dict(x=x,y=7,hw=4.2,hh=5.6,tag="viaduct") for x in (116,127,138,149)]
P=[]
def lamp(x,y,z,r,warm=1,tag=""): P.append(dict(x=x,y=y,z=z,r=r,warm=warm,tag=tag))
for x in ST: lamp(x,6,4,5,1,"street")
for x in (11.0,26.0,106.0,161.0,174.0): lamp(x,Q+4.45,6.6,5.0,1,"side")
for x,r in ((47.3,4.6),(53.5,4.6),(60.0,4.6),(66.2,4.6),(88.2,4.4),(94.0,4.4),(100.0,4.4),(106.0,4.0)): lamp(x,Q+1.9,11.2,r,1,"shop")
for x in (73.2,75.8,78.4,81.6): lamp(x,Q+1.9,11.0,3.6,1,"pub")
for x,y in ((31.8,8.1),(38.0,8.7),(44.2,8.1)): lamp(x,y,2.2,3.6,1,"bridge")
for x in (121.5,143.5): lamp(x,5.5,3.4,4.2,1,"viaduct")
lamp(13.6,4.7,2.6,3.2,1,"lock"); lamp(85.95,Q+1.4,7.8,2.6,.8,"phone"); lamp(24.0,Q+1.4,9.0,2.6,.8,"phone"); lamp(172,14.5,39,7,1,"clock")
LETTERED={"town/"+n for n in ("viaduct2","narrowboat2","narrowboat","pub","mill","terrace","terrace2","phonebox")}
for l in L: assert not (l["card"] in LETTERED and (l["flip"] or l["repeat"]>1)), "backwards lettering: "+l["card"]
assert len(P)<=48, "the game keeps 48 lamps"
json.dump(dict(act="town",layers=L,grounds=G,arches=A,lamps=P),open(os.path.join(here,"../../unity/Assets/Resources/Acts/town.json"),"w"),indent=1)
print(len(L),"layers")
