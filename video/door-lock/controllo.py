"""Controllo automatico: durata, giunzioni tra i blocchi, fotogrammi neri. python controllo.py file.mp4"""
import sys,cv2,numpy as np
c=cv2.VideoCapture(sys.argv[1]);p=None;d=[];m=[]
while True:
    ok,f=c.read()
    if not ok: break
    f=cv2.resize(f,(135,240),interpolation=cv2.INTER_AREA).astype(np.int16);m.append(f.mean())
    if p is not None: d.append(np.abs(f-p).mean())
    p=f
d=np.array(d);n=len(m);tagli=[73,123,165,220,274,328,370,412,469,513,564,607,652,691,811,914,999];print('CONTROLLO',sys.argv[1],'fotogrammi',n,'atteso 1020')
for k in range(60,n,60):
    v=np.median(np.r_[d[k-6:k-1],d[k:k+5]]);
    if d[k-1]>max(1.,2.5*v) and min(abs(k-t) for t in tagli)>8: print('CONTROLLO giunzione sospetta',k,round(d[k-1],2),round(v,2))
print('CONTROLLO neri',[i for i,x in enumerate(m) if x<4 and 12<i<1010][:10]);assert n==1020
