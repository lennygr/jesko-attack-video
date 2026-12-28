"""Voce sintetica (Kokoro-82M, Apache 2.0) e tempi delle parole. Uso: python voce.py cartella_modelli  -> voce.wav, tempi.json
Modelli: github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0"""
import sys,json,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
FRASI=[  # testo, pausa dopo (s)
 ("Five tiny pins are guarding your front door. And they share one flaw.",.22),
 ("Each pin is cut in two.",.10),
 ("Springs push them across this line, so the cylinder can't turn.",.22),
 ("The right key lifts every pin to its own exact height.",.18),
 ("All five cuts meet the line, and the lock opens.",.40),
 ("Now change one notch, by less than half a millimeter.",.16),
 ("One pin crosses the line. Nothing moves.",.35),
 ("So where's the flaw? No lock is perfectly made. The holes never line up exactly.",.12),
 ("So the pins don't jam together. They jam one at a time.",.20),
 ("And that's how a lock gets picked: one pin at a time.",.0)]
k=Kokoro(sys.argv[1]+'/kokoro-v1.0.int8.onnx',sys.argv[1]+'/voices-v1.0.bin');R=24000;A=[np.zeros(int(.12*R))];t=.12;T=[]
for s,p in FRASI:
    a,_=k.create(s,voice=sys.argv[2] if len(sys.argv)>2 else 'am_michael',speed=1.12,lang='en-us')
    n=np.where(np.abs(a)>.012)[0];a=a[max(0,n[0]-240):n[-1]+1200];d=len(a)/R
    # parole: durata in proporzione alla lunghezza, con peso extra per la punteggiatura
    W=s.split();w=np.array([len(x)+1.6+(3.2 if x[-1] in '.?:' else 1.6 if x[-1]==',' else 0) for x in W],float);w[-1]=len(W[-1])+1.6;c=np.r_[0,np.cumsum(w)/w.sum()]*(d-.05)
    T.append({'t0':round(t,3),'t1':round(t+d,3),'parole':[[x,round(t+c[i],3),round(t+c[i+1],3)] for i,x in enumerate(W)]});A+=[a,np.zeros(int(p*R))];t+=d+p
y=np.concatenate(A);sf.write('voce.wav',y*.89/np.abs(y).max(),R,subtype='PCM_16');json.dump(T,open('tempi.json','w'))
for x in T: print(x['t0'],x['t1'],' '.join(q[0] for q in x['parole']))
print('totale',round(t,2))
