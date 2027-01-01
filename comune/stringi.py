"""Toglie una fettina di silenzio da ogni pausa fra le frasi, senza cambiare velocita. python stringi.py cartella secondi_finali"""
import sys,json,wave,numpy as np
Q,F=sys.argv[1],float(sys.argv[2]);V=json.load(open(Q+'/tempi.json'));w=wave.open(Q+'/voce.wav');r=w.getframerate();a=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
G=[(x['t1'],y['t0']) for x,y in zip(V,V[1:]) if y['t0']-x['t1']>=.2];C=min(.16,(V[-1]['t1']-F)/len(G));n=int(C*r);tg=[]
for g0,g1 in G: tg.append(min((np.abs(a[i:i+n]).max(),i) for i in range(int((g0-.02)*r),max(int((g0-.02)*r)+1,int(g1*r)-n),int(.005*r))))
print('taglio',round(C,3),'picchi',[round(m/32768,4) for m,_ in tg]);tg=[i for _,i in tg];f=int(.008*r);u=np.linspace(0,1,f)
for i in tg[::-1]: a=np.r_[a[:i],a[i:i+f]*(1-u)+a[i+n:i+n+f]*u,a[i+n+f:]]
s=lambda t:round(t-C*sum(i/r<t-.01 for i in tg),3)
for v in V: v['t0']=s(v['t0']);v['t1']=s(v['t1']);v['parole']=[[p,s(x),s(y)] for p,x,y in v['parole']]
o=wave.open(Q+'/voce.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(r);o.writeframes(a.astype('<i2').tobytes());json.dump(V,open(Q+'/tempi.json','w'));print('fine',V[-1]['t1'])
