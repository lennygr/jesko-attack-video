"""Musica elettronica minimale, 100 BPM, generata da zero. Uso: python musica.py out.wav"""
import numpy as np,sys,wave
from scipy.signal import butter,sosfilt,fftconvolve
R=48000;T=45.;N=int(T*R);B=.6;rng=np.random.default_rng(7);t=np.arange(N)/R;TAGLI=[4,8,20,28,33,39]
L=np.zeros((N,2));SEND=np.zeros((N,2));hz=lambda m:440*2**((m-69)/12)
def agg(s,t0,g,pan=0,rev=0):
    i=int(t0*R)
    if i>=N: return
    s=s[:N-i];a=np.stack([s*np.cos((pan+1)*np.pi/4),s*np.sin((pan+1)*np.pi/4)],1)*g;L[i:i+len(s)]+=a
    if rev: SEND[i:i+len(s)]+=a*rev
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=R,output='sos'),x)
def env(n,a,d): x=np.arange(n)/R;return np.minimum(1,x/a)*np.exp(-np.maximum(0,x-a)/d)
ACC=[[45,57,60,64,67],[41,53,57,60,64],[36,55,60,64,67],[43,55,59,62,66]]   # Am7 Fmaj7 C Gmaj7
BAT=4*B
def lv(x):   # intensita' per sezione
    return .25 if x<4 else .5 if x<8 else 1. if x<20 else .85 if x<28 else .65 if x<33 else .9 if x<39 else .7 if x<42 else .35
# tappeto
for k in range(int(T/BAT)+1):
    a=ACC[(k//2)%4] if 1 else 0;n=int((BAT+1.2)*R);x=np.arange(n)/R;s=np.zeros(n)
    for m in a[1:]:
        for d in (-.06,.05): s+=sum(np.sin(2*np.pi*hz(m+d)*h*x+rng.random()*6)/h**1.7 for h in (1,2,3,4))
    e=np.minimum(1,x/.9)*np.minimum(1,np.maximum(0,(n/R-x))/1.2);agg(filt(s*e,900+500*lv(k*BAT)),k*BAT,.021,(-.35,.35)[k%2],.6)
# basso, arpeggio, ritmo
def cassa():
    n=int(.32*R);x=np.arange(n)/R;return np.sin(2*np.pi*(46*x+ (95/28)*(1-np.exp(-x*28))))*np.exp(-x/.11)*np.minimum(1,x/.002)
def piatto(d): n=int(.12*R);return filt(rng.standard_normal(n),7500,'high')*env(n,.001,d)
K=cassa();duck=np.ones(N)
for b in range(int(T/B)):
    x0=b*B;i=lv(x0);a=ACC[int(x0//(2*BAT))%4]
    if 8<=x0<42 or (4<=x0<8 and b%2==0):
        agg(K,x0,.42*i**.5);q=int(x0*R);w=int(.26*R);duck[q:q+w]=np.minimum(duck[q:q+w],.55+.45*np.linspace(0,1,w)[:len(duck[q:q+w])])
    if 8<=x0<42:
        for h in (.5,)if i<.9 else (.25,.5,.75): agg(piatto(.02 if h!=.5 else .045),x0+h*B,.045*i,.25)
        if b%4==2 and i>=.85: n=int(.2*R);agg(filt(rng.standard_normal(n),(1400,5200),'band')*env(n,.001,.05),x0,.10*i,-.1,.5)
    if x0>=4 and x0<42.5:
        for h in (0,.5,.75)if b%2 else (0,.5):
            n=int(.3*R);x=np.arange(n)/R;f=hz(a[0]-(0 if a[0]<42 else 12)+12);s=np.tanh(1.6*(np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)))*env(n,.004,.13);agg(filt(s,420),x0+h*B,.17*i**.6)
    if x0>=1.8:
        for h in range(4):
            if (h+b)%4==3 and i<.8: continue
            m=a[1+(b*4+h*3)%4]+12*(1+((b+h)%3==0));n=int(.5*R);x=np.arange(n)/R;f=hz(m);s=(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)*np.exp(-x/.05)+.15*np.sin(6*np.pi*f*x)*np.exp(-x/.03))*env(n,.003,.12);agg(s,x0+h*B/4,.034*(.6+.5*i),.55*np.sin(b*1.7+h*2.1),.7)
# accenti sui cambi scena: crescendo e nota profonda
for c in TAGLI+[43.1]:
    n=int(1.1*R);x=np.linspace(0,1,n);s=filt(rng.standard_normal(n),(900,6000),'band')*x**3;agg(s,c-1.1,.05,0,.6)
    n=int(2.2*R);x=np.arange(n)/R;a=ACC[int(c//(2*BAT))%4];s=np.sin(2*np.pi*hz(a[0]-(0 if a[0]<42 else 12)+0)*x)*np.exp(-x/.6);agg(s*np.minimum(1,x/.004),c,.33,0,.2)
    for m in a[2:]: agg(np.sin(2*np.pi*hz(m+12)*x)*np.exp(-x/.7)*np.minimum(1,x/.004),c,.05,0,1.)
n=int(2.4*R);ir=np.stack([filt(rng.standard_normal(n),5000)*np.exp(-np.arange(n)/R/.55) for _ in 'lr'],1);ir/=np.sqrt((ir**2).sum(0))
L*=duck[:,None]*.35+.65;L+=.55*np.stack([fftconvolve(SEND[:,c],ir[:,c])[:N] for c in (0,1)],1)
L=np.stack([filt(L[:,c],28,'high') for c in (0,1)],1);f=np.minimum(1,t/.4)*np.clip((T-t)/2.4,0,1)**1.4;L*=f[:,None];L=np.tanh(L/np.abs(L).max()*1.5);L*=.84/np.abs(L).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((L*32767).astype('<i2').tobytes());w.close()
