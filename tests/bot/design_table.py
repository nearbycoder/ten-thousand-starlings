# Writes the upgrade table at the end of docs/DESIGN.md from Content.Upgrades.cs.   python3 tests/bot/design_table.py
import re,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
s=open(R+'/unity/Assets/Core/Content.Upgrades.cs').read()
s=re.sub(r'BirdKind\.','',s); A={'M':'Marsh','T':'Town','C':'Coast','Y':'City','X':'Crossing'}
rx=re.compile(r'U\("([^"]+)", "([^"]+)", (\w+), (\w), (\w+), ([\d.]+), ([\d.]+)f, ([\d.]+)f, "([^"]*)", "([^"]*)", "([^"]*)"([^;]*)\);')
out=['| Id | Name | Bird | Act | Pay | Cost | Max | Place (x, y) | Needs | Kind |','| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
n=v=0
for m in rx.finditer(s):
    g=m.groups(); x=[t.strip() for t in g[11].split(',') if t.strip()]
    mx=1; verb=lead=False; ei=''
    pos=[t for t in x]
    if len(pos)>0: mx=int(pos[0])
    if len(pos)>2: verb=pos[2]=='true'
    if len(pos)>3: lead=pos[3]=='true'
    if len(pos)>4: ei=pos[4].strip('"')
    k=', '.join(t for t in ['LEADER' if lead else '','verb' if verb else '','either '+ei if ei else ''] if t)
    bird='Starling' if g[2]=='St' else g[2]
    out.append(f'| `{g[0]}` | {g[1]} | {bird} | {A[g[3]]} | {g[4]} | {g[5]} | {mx} | {g[6]}, {g[7]} | {g[8].replace(","," ")} | {k} |'); n+=1; v+=verb
p=R+'/docs/DESIGN.md'; d=open(p).read(); cut='<!-- upgrades: made by tests/bot/design_table.py -->'
d=d.split(cut)[0]+cut+'\n\n'+f'{n} upgrades, {v} change the verb.\n\n'+'\n'.join(out)+'\n'
open(p,'w').write(d); print(n,v)
