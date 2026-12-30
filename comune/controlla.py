"""Controllo automatico: durata, giunzioni tra blocchi (esclusi i cambi di scena), fotogrammi neri. python controlla.py file.mp4 attesi [t1,t2.. tagli in secondi]"""
import sys,cv2,numpy as np
c=cv2.VideoCapture(sys.argv[1]);N=int(sys.argv[2]);tg=[float(x)*30 for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [];p=None;d=[];m=[]
while True:
    ok,f=c.read()
    if not ok: break
    f=cv2.resize(f,(135,240),interpolation=cv2.INTER_AREA).astype(np.int16);m.append(f.mean())
    if p is not None: d.append(np.abs(f-p).mean())
    p=f
d=np.array(d);n=len(m);print('CONTROLLO',sys.argv[1],'fotogrammi',n,'atteso',N)
for k in range(60,n,60):
    v=np.median(np.r_[d[k-6:k-1],d[k:k+5]])
    if d[k-1]>max(1.,2.5*v) and min([99]+[abs(k-t) for t in tg])>8: print('CONTROLLO giunzione sospetta',k,round(d[k-1],2),round(v,2))
print('CONTROLLO neri',[i for i,x in enumerate(m) if x<4][:10]);assert n==N
