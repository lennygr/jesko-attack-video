"""Suoni generati e missaggio con la voce: parte comune. Ogni video crea Traccia(cartella, durata), aggiunge effetti e chiama scrivi(file)."""
import numpy as np,json,wave
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
R=48000;hz=lambda m:440*2**((m-69)/12);x_=lambda d:np.arange(int(d*R))/R
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=R,output='sos'),x)
class Traccia:
    def __init__(s,Q,T,seme=3):
        s.Q=Q;s.T=T;s.N=int(T*R);s.r=np.random.default_rng(seme);s.L,s.FX,s.SE=[np.zeros((s.N,2)) for _ in range(3)]
    def agg(s,y,t0,g,pan=0,rev=0,dst=None):
        dst=s.FX if dst is None else dst;i=int(t0*R)
        if i<0: y=y[-i:];i=0
        if i>=s.N or not len(y): return
        y=y[:s.N-i];a=np.stack([y*np.cos((pan+1)*np.pi/4),y*np.sin((pan+1)*np.pi/4)],1)*g;dst[i:i+len(y)]+=a
        if rev: s.SE[i:i+len(y)]+=a*rev
    def rum(s,n): return s.r.standard_normal(n)
    def clic(s,f=2600,d=.05,corpo=.5):
        x=x_(d*6);y=sum(np.sin(2*np.pi*f*k*x+s.r.random()*6)*np.exp(-x/(d*q))*a for k,q,a in ((1,1,1),(1.47,.8,.7),(2.09,.55,.6),(2.76,.4,.45),(3.9,.25,.3)));return y*.32+filt(s.rum(len(x)),2500,'high')*np.exp(-x/.003)*corpo
    def colpo(s,f=70,d=.16): x=x_(.7);return np.sin(2*np.pi*(f*x+f*.9/20*(1-np.exp(-x*20))))*np.exp(-x/d)+.5*filt(s.rum(len(x)),(300,2400),'band')*np.exp(-x/.018)
    def soffio(s,d,a,b,pic=.6):
        x=np.linspace(0,1,int(d*R));n=s.rum(len(x));e=np.where(x<pic,(x/pic)**2.2,((1-x)/(1-pic))**1.6);return (filt(n,(a,a*2.2),'band')*(1-x)+filt(n,(b,min(b*2.2,20000)),'band')*x)*e
    def sfrega(s,d,f=1800,batt=34): x=x_(d);n=filt(s.rum(len(x)),(f,f*2.4),'band');return n*(.55+.45*np.sign(np.sin(2*np.pi*batt*x)))*np.minimum(1,x/.03)*np.minimum(1,(d-x)/.05)
    def stridio(s,d,f=1500):
        """acciaio che frena su acciaio: scende di tono e si spegne"""
        x=x_(d);u=x/d;k=np.cumsum(f*(1-.35*u)+30*filt(s.rum(len(x)),12)*8)/R;y=sum(np.sin(2*np.pi*k*q+q)*a for q,a in ((1,1),(1.503,.6),(2.01,.4),(2.74,.3)));return (np.tanh(1.5*y)*.35+filt(s.rum(len(x)),(1800,6000),'band')*.8)*np.minimum(1,x/.012)*(1-u)**1.2
    def nota(s,m,d=.35): x=x_(d*4);return np.sin(2*np.pi*hz(m)*x)*np.exp(-x/d)*np.minimum(1,x/.004)
    def corda(s,f=95):
        """fune d'acciaio che si spezza: schiocco e frustata"""
        x=x_(.9);return .9*filt(s.rum(len(x)),1200,'high')*np.exp(-x/.012)+np.sin(2*np.pi*(f*x+f*.5*np.exp(-x*9)))*np.exp(-x/.12)+.5*np.sin(2*np.pi*np.cumsum(1900*np.exp(-x*5)+300)/R)*np.exp(-x/.10)
    def tagli(s,L):
        for i,c in enumerate(L): s.agg(s.soffio(.34,500,2600),c-.2,.07,(-.4,.4)[i%2],.25)
    def base(s,lv,AC=((38,50,57,62,65),(34,50,58,62,65),(41,53,57,60,65),(36,52,55,60,67)),B=.5):
        for k in range(int(s.T/(4*B))+1):
            a=AC[(k//2)%4];x=x_(6*B);e=np.minimum(1,x/.7)*np.minimum(1,np.maximum(0,6*B-x));y=np.zeros(len(x))
            for m in a[1:]:
                for d in (-.05,.06): y+=sum(np.sin(2*np.pi*hz(m+d)*h*x+s.r.random()*6)/h**1.8 for h in (1,2,3))
            s.agg(filt(y*e,900),k*4*B,.014*lv(k*4*B),(-.4,.4)[k%2],.5,s.L)
        for b in range(int(s.T/B)):
            t=b*B;i=lv(t);a=AC[int(b//8)%4]
            if i<.05: continue
            if b%2==0: x=x_(.3);s.agg(np.sin(2*np.pi*(48*x+90/28*(1-np.exp(-x*28))))*np.exp(-x/.1)*np.minimum(1,x/.002),t,.26*i,0,0,s.L)
            for h in (0,.5*B,.75*B): x=x_(.24);f=hz(a[0]);s.agg(filt(np.tanh(1.7*(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)))*np.exp(-x/.10)*np.minimum(1,x/.004),500),t+h,.13*i,0,0,s.L)
            n=int(.05*R);s.agg(filt(s.rum(n),8000,'high')*np.exp(-np.arange(n)/R/.014),t+.5*B,.035*i,.3,.1,s.L)
    def scrivi(s,out,voce=.80,fx=.95,mus=.95):
        n=int(1.7*R);ir=np.stack([filt(s.rum(n),6000)*np.exp(-np.arange(n)/R/.36) for _ in 'lr'],1);ir/=np.sqrt((ir**2).sum(0));REV=np.stack([fftconvolve(s.SE[:,c],ir[:,c])[:s.N] for c in (0,1)],1)
        w=wave.open(s.Q+'/voce.wav');v=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768;v=resample_poly(v,R,w.getframerate());v=np.r_[v,np.zeros(max(0,s.N-len(v)))][:s.N];v=filt(v,80,'high');v=v+.20*filt(v,3000,'high')
        e=np.sqrt(np.maximum(0,filt(v**2,8)));v=v/np.maximum(1,(np.maximum(e,1e-5)/.11)**.45);v/=np.abs(v).max();du=1-.52*np.clip(filt(np.abs(v),5)/.07,0,1)
        Y=s.L*du[:,None]*mus+(s.FX+.5*REV)*(1-.30*(1-du)/.52)[:,None]*fx+v[:,None]*voce
        Y=np.stack([filt(Y[:,c],30,'high') for c in (0,1)],1);t=np.arange(s.N)/R;Y*=np.clip((s.T-t)/.45,0,1)[:,None];Y=np.tanh(Y*1.35);Y*=.89/np.abs(Y).max()
        w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((Y*32767).astype('<i2').tobytes());w.close()
