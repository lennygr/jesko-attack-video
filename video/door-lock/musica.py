"""Voce, effetti e base ritmica, tutto generato. Uso: python musica.py out.wav"""
import numpy as np,sys,json,os,wave
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
Q=os.path.dirname(os.path.abspath(__file__));V=json.load(open(Q+'/tempi.json'));T0=[v['t0']-.06 for v in V]
R=48000;T=34.;N=int(T*R);rng=np.random.default_rng(3);L=np.zeros((N,2));FX=np.zeros((N,2));SE=np.zeros((N,2))
def filt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=R,output='sos'),x)
def agg(s,t0,g,pan=0,rev=0,dst=None):
    dst=FX if dst is None else dst;i=int(t0*R)
    if i<0: s=s[-i:];i=0
    if i>=N: return
    s=s[:N-i];a=np.stack([s*np.cos((pan+1)*np.pi/4),s*np.sin((pan+1)*np.pi/4)],1)*g;dst[i:i+len(s)]+=a
    if rev: SE[i:i+len(s)]+=a*rev
x_=lambda d:np.arange(int(d*R))/R
def clic(f=2600,d=.05,corpo=.5):    # scatto metallico: parziali inarmonici e transitorio
    x=x_(d*6);s=sum(np.sin(2*np.pi*f*r*x+rng.random()*6)*np.exp(-x/(d*q))*a for r,q,a in ((1,1,1),(1.47,.8,.7),(2.09,.55,.6),(2.76,.4,.45),(3.9,.25,.3)));n=filt(rng.standard_normal(len(x)),2500,'high')*np.exp(-x/.003);return s*.32+n*corpo
def colpo(f=70,d=.16):              # tonfo del catenaccio
    x=x_(.7);return np.sin(2*np.pi*(f*x+f*.9/20*(1-np.exp(-x*20))))*np.exp(-x/d)+.5*filt(rng.standard_normal(len(x)),(300,2400),'band')*np.exp(-x/.018)
def soffio(d,a,b,pic=.6):
    x=np.linspace(0,1,int(d*R));n=rng.standard_normal(len(x));e=np.where(x<pic,(x/pic)**2.2,((1-x)/(1-pic))**1.6);return (filt(n,(a,a*2.2),'band')*(1-x)+filt(n,(b,min(b*2.2,20000)),'band')*x)*e
def sfrega(d,f=1800): x=x_(d);n=filt(rng.standard_normal(len(x)),(f,f*2.4),'band');return n*(.55+.45*np.sign(np.sin(2*np.pi*34*x)))*np.minimum(1,x/.03)*np.minimum(1,(d-x)/.05)
TAGLI=[2.42,T0[1],T0[2],7.35,T0[3],10.95,T0[4],13.75,T0[5],17.1,T0[6],20.25,T0[7],23.05,T0[8],T0[9],33.3]
for i,c in enumerate(TAGLI): agg(soffio(.34,500,2600),c-.2,.075,(-.4,.4)[i%2],.25)
# raggi X in apertura e chiusura
def scan(d,su=True): x=x_(d);u=x/d if su else 1-x/d;return (np.sin(2*np.pi*np.cumsum(240+900*u**2)/R)+.5*np.sin(2*np.pi*np.cumsum(361+1350*u**2)/R))*np.sin(np.pi*x/d)**1.3
agg(scan(1.1),.5,.10,0,.8);agg(soffio(1.1,900,5000,.8),.5,.09,0,.5);agg(scan(.6,False),33.32,.08,0,.8)
agg(clic(3200),T0[1]+.27,.30,0,.4);agg(clic(2500),T0[1]+.76,.16,0,.3)
for j in range(5): agg(clic(2100+170*j),T0[2]+.50+.09*j,.30,-.5+.25*j,.3)
agg(clic(1500,.09),T0[2]+1.0,.16,0,.6)
def bloccato(a,b,g):
    k=0
    while a+k*.1923<b: agg(clic(980+60*(k%2),.045,.9),a+k*.1923+.02,g,(-.15,.15)[k%2],.25);agg(colpo(120,.05),a+k*.1923+.02,g*.7);k+=1
bloccato(7.55,8.9,.30);bloccato(20.45,21.5,.34)
agg(sfrega(1.6,2200),10.05,.035,-.3,.2)
for q,t in enumerate((10.1,10.3,10.5,10.72,10.95,11.1,11.28,11.42,11.55)): agg(clic(2300+rng.integers(0,900),.03),t,.17,-.4+.09*q,.25)
agg(clic(1300,.07,.8),11.72,.34,0,.4);agg(colpo(150,.05),11.72,.22)
for m,d in ((660,0),(990,.07),(1320,.14)): x=x_(1.3);agg(np.sin(2*np.pi*m*x)*np.exp(-x/.35)*np.minimum(1,x/.004),T0[4]+.12+d,.075,0,.9)
agg(sfrega(.95,1500),13.97,.075,.1,.2);agg(colpo(66,.20),14.86,.60,.1,.5);agg(clic(760,.12,.9),14.86,.34,.1,.5)
agg(clic(3400),17.2,.22,0,.4)
x=x_(.9);agg(np.sin(2*np.pi*np.cumsum(330-120*np.minimum(1,x/.35))/R)*np.exp(-x/.28),17.22,.11,0,.7)
agg(colpo(58,.30),T0[6]+.08,.50,0,.5);x=x_(.8);agg(np.tanh(3*np.sin(2*np.pi*98*x))*np.exp(-x/.16),T0[6]+.08,.09,0,.4)
agg(sfrega(.6,900),T0[8]+.35,.09);agg(clic(880,.08,1),T0[8]+.93,.42,.2,.4);agg(colpo(90,.09),T0[8]+.93,.42,.2,.3)
for k in range(5):
    t=T0[9]+.10+.50*k;agg(clic(1900*2**(k*2/12),.06,.8),t+.12,.42,-.3+.15*k,.45);x=x_(.7);agg(np.sin(2*np.pi*440*2**((0,3,5,7,12)[k]/12)*x)*np.exp(-x/.2)*np.minimum(1,x/.003),t+.12,.07,0,.8)
agg(sfrega(.4,1500),T0[9]+2.32,.09);agg(colpo(62,.2),T0[9]+2.70,.45,0,.5)
# base: impulso basso, tic e tappeto
B=.5;hz=lambda m:440*2**((m-69)/12);AC=[(38,50,57,62,65),(34,50,58,62,65),(41,53,57,60,65),(36,52,55,60,67)]
def lv(t): return .55 if t<4 else .8 if t<13.7 else 1. if t<15.6 else .6 if t<21.7 else .8 if t<27 else 1. if t<33.2 else .5
for k in range(int(T/2)+1):
    a=AC[(k//2)%4];x=x_(3.);e=np.minimum(1,x/.7)*np.minimum(1,np.maximum(0,3-x)/1.);s=np.zeros(len(x))
    for m in a[1:]:
        for d in (-.05,.06): s+=sum(np.sin(2*np.pi*hz(m+d)*h*x+rng.random()*6)/h**1.8 for h in (1,2,3))
    agg(filt(s*e,900),k*2,.014*lv(k*2),(-.4,.4)[k%2],.5,L)
for b in range(int(T/B)):
    t=b*B;i=lv(t);a=AC[int(t//4)%4]
    if b%2==0: x=x_(.3);agg(np.sin(2*np.pi*(48*x+90/28*(1-np.exp(-x*28))))*np.exp(-x/.1)*np.minimum(1,x/.002),t,.26*i,0,0,L)
    for h in (0,.25,.375):
        x=x_(.24);f=hz(a[0]);agg(filt(np.tanh(1.7*(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)))*np.exp(-x/.10)*np.minimum(1,x/.004),500),t+h,.13*i,0,0,L)
    n=int(.05*R);agg(filt(rng.standard_normal(n),8000,'high')*np.exp(-np.arange(n)/R/.014),t+.25,.035*i,.3,.1,L)
n=int(1.7*R);ir=np.stack([filt(rng.standard_normal(n),6000)*np.exp(-np.arange(n)/R/.36) for _ in 'lr'],1);ir/=np.sqrt((ir**2).sum(0));REV=np.stack([fftconvolve(SE[:,c],ir[:,c])[:N] for c in (0,1)],1)
w=wave.open(Q+'/voce.wav');v=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768;v=resample_poly(v,2,1);v=np.r_[v,np.zeros(max(0,N-len(v)))][:N];v=filt(v,80,'high');v=v+.25*filt(v,3000,'high')
e=np.sqrt(np.maximum(0,filt(v**2,8)));g=1/np.maximum(1,(np.maximum(e,1e-5)/.11)**.45);v=v*g;v/=np.abs(v).max()
du=1-.52*np.clip(filt(np.abs(v),5)/.07,0,1)       # la base si abbassa sotto la voce
Y=L*du[:,None]*.95+(FX+.5*REV)*(1-.30*(1-du)/.52)[:,None]*.95+v[:,None]*.80
Y=np.stack([filt(Y[:,c],30,'high') for c in (0,1)],1);t=np.arange(N)/R;Y*=np.clip((T-t)/.12,0,1)[:,None];Y=np.tanh(Y*1.35);Y*=.89/np.abs(Y).max()
w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((Y*32767).astype('<i2').tobytes());w.close()
