"""sheet.py out.png cellw cols name... : each card on mid grey and on bright orange, straight alpha, at its own aspect."""
import sys, os, cv2, numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../unity/Assets/Resources/Cards/')
out,cw,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); cells=[]
for n in sys.argv[4:]:
    p=R+n+'_col.png'
    if not os.path.exists(p): print('missing',n); continue
    im=cv2.imread(p,-1).astype(np.float32)/255; h,w=im.shape[:2]; s=min(cw/w,cw*.62/h); 
    pm=im.copy(); pm[...,:3]*=im[...,3:]; pm=cv2.resize(pm,(max(1,int(w*s)),max(1,int(h*s))),interpolation=cv2.INTER_AREA)
    row=[]
    for bg in ((.5,.5,.5),(.1,.55,1.)):
        c=np.full((int(cw*.62)+22,cw,3),bg,np.float32); y=int(cw*.62)-pm.shape[0]; x=(cw-pm.shape[1])//2
        r=c[y:y+pm.shape[0],x:x+pm.shape[1]]; r[:]=r*(1-pm[...,3:])+pm[...,:3]
        c[int(cw*.62):]=.1; row.append(c)
    c=(np.concatenate(row,1).clip(0,1)*255).astype(np.uint8).copy(); cv2.putText(c,f'{n} {w}x{h}',(4,int(cw*.62)+16),cv2.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1,cv2.LINE_AA); cells.append(c)
rows=[cells[i:i+cols] for i in range(0,len(cells),cols)]
rows=[np.concatenate(r+[np.zeros_like(cells[0])]*(cols-len(r)),1) for r in rows]
cv2.imwrite(out,np.concatenate(rows,0)); print(out)
