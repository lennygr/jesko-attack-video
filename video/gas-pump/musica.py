"""Voce, effetti e musica. Uso: python musica.py out.wav"""
import sys,os;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.join(Q,'..','..','comune')]
from audio import *
from pistola import w,T,DUR,V,S1,S2,CO,ME,LI,SL,PE,CH,SC,CM,UR,EN,flusso,aria
s=Traccia(Q,DUR)
s.tagli([T[1],T[2],w(2,'just')-.06,T[3],T[5],T[6],w(6,'so')-.05,T[7],T[8],w(8,'so')-.06,T[9],w(9,'gas',1)-.08,T[10],T[11]])
# carburante che scorre: fruscio grave che segue la valvola
t=np.arange(s.N)/R;k=np.arange(0,DUR,.01);fl=np.interp(t,k,[flusso(x)*(x<T[9]) for x in k]);ar=np.interp(t,k,[aria(x)*(x>T[2])*(x<T[6]) for x in k])
n=s.rum(s.N);s.agg((filt(n,(180,900),'band')*.9+filt(n,(900,2600),'band')*.35)*fl*(.7+.3*np.sin(2*np.pi*2.3*t)*np.sin(2*np.pi*3.7*t)),0,.13,0,.15)
s.agg(filt(s.rum(s.N),(2600,5200),'band')*ar,0,.035,.2,.1)
def scatto(t_,g): s.agg(s.colpo(95,.12),t_,.75*g,0,.3);s.agg(s.clic(1250,.06,1.),t_,.5*g,0,.3);s.agg(s.clic(2500,.03,.8),t_+.01,.25*g,.1,.2)
s.agg(s.clic(700,.05,.8),S1+.08,.30,0,.2);scatto(S2+.06,1.)
def bolla(t_,f,g=.1): x=x_(.09);s.agg(np.sin(2*np.pi*np.cumsum(f*(1+.9*x/.09))/R)*np.exp(-x/.03)*np.minimum(1,x/.003),t_,g,0,.3)
for q,f in enumerate((420,520,460,610,700)): bolla(CO-.42+.09*q,f)
s.agg(s.colpo(60,.2),w(5,'stops'),.45,0,.4)
s.agg(s.soffio(.7,250,900,.7),ME,.16,0,.3);s.agg(s.sfrega(.5,1500,20),LI,.07,0,.3);s.agg(s.clic(1500,.08,.6),LI+.5,.22,0,.35)
for q,(dt,f) in enumerate(((.30,3300),(.36,3700),(.43,3000))): s.agg(s.clic(f,.05,.7),SL+dt,.28,(-.4,.4,0)[q],.35)
s.agg(s.sfrega(.5,900,16),PE,.13,0,.25);s.agg(s.colpo(80,.12),PE+.5,.35,0,.3)
scatto(CH+.11,1.35);s.agg(s.nota(50,.5),CH+.11,.12,0,.5)
# scintilla e compressione
s.agg(filt(s.rum(int(.16*R)),4000,'high')*np.exp(-x_(.16)/.04)*(np.sin(2*np.pi*90*x_(.16))>0),SC-.04,.35,-.3,.2)
def scoppio(t_,p): x=x_(.9);s.agg(filt(s.rum(len(x)),420)*np.exp(-x/.16)*2.2+np.sin(2*np.pi*(52*x+60/18*(1-np.exp(-x*18))))*np.exp(-x/.2),t_,.55,p,.35)
scoppio(SC+.03,-.25);s.agg(s.soffio(.9,300,2400,.96),CM-.86,.20,.25,.2);scoppio(CM,.25)
# beccuccio che urta e beccuccio che entra
W_=w(10,'wider')
for t_,g in ((W_,1.),(UR,1.)): s.agg(s.clic(820,.09,.9),t_,.5*g,0,.35);s.agg(s.colpo(110,.1),t_,.6*g,0,.3)
s.agg(s.sfrega(.8,2000,9),EN,.10,0,.25);s.agg(s.colpo(70,.15),w(11,'into')+.3,.5,0,.35)
x=x_(DUR-w(11,'mistake'));s.agg((filt(s.rum(len(x)),(180,900),'band')*.9+filt(s.rum(len(x)),(900,2600),'band')*.35)*np.minimum(1,x/.25),w(11,'mistake'),.13,0,.15)
# musica: pizzicati leggeri
for c,g in ((0,45),(1,43),(2,48),(3,47),(4,14),(5,61),(6,11)): s.strumento(c,g)
Bt=.25;C=[(40,(64,67,71)),(36,(60,64,67)),(43,(62,67,71)),(38,(62,66,69))]
def ost(a,b,v0,v1,bassi=True,archi=True,su_=0):
    t=a;i=0
    while t<b-.05:
        k,h=C[(i//16)%4];u=(t-a)/max(.1,b-a);v=v0+(v1-v0)*u;s.suona(0,(h[0],h[2],h[1],h[2])[i%4]+su_,t,.18,v+(10 if i%4==0 else 0))
        if bassi and i%4==0: s.suona(1,k,t,.45,v+20)
        if archi and i%16==0: [s.suona(2,q-12,t,min(4.1,b-t),v*.58) for q in h]
        t+=Bt;i+=1
def botta(t,v=104,n=(28,40)): [s.suona(3,q+12,t,1.6,v) for q in n]
ost(.05,S2,56,72,False,False);botta(S2+.05,92);ost(T[1],T[2],52,64);ost(T[2],T[3],56,64);[s.suona(4,q,w(2,'tiny')+.15*j,1.2,58) for j,q in enumerate((76,79,83))]
ost(T[3],T[4],58,72);ost(T[4],T[5],62,76,True,True,12);ost(T[5],CO,66,86);[s.suona(2,q,CO,T[6]-CO,50) for q in (52,59,64)]
ost(T[6],LI,54,70,True,False);[s.suona(2,q,LI,T[7]-LI,56) for q in (55,60,64)];ost(T[7],w(7,'so'),58,66);ost(w(7,'so'),T[8],64,84);ost(T[8],w(8,'so'),60,70,False,True)
[s.suona(2,q,w(8,'so'),CH-w(8,'so'),60) for q in (52,55,59,64)];botta(CH+.10,116);[s.suona(5,q,CH+.1,1.,80) for q in (40,52,59)]
ost(T[9],w(9,'gas',1),56,64);ost(w(9,'gas',1),T[10],60,80);botta(SC+.03,92);botta(CM,98)
ost(T[10],T[11],62,72);botta(W_,84);ost(T[11],w(11,'so'),62,80,True,True,12);F_=w(11,'you')+.12;ost(w(11,'so'),F_,66,90);botta(F_,110);[s.suona(5,q,F_,DUR-F_,78) for q in (40,52,59,64)];[s.suona(2,q,F_,DUR-F_,78) for q in (52,59,64,67,71)];s.suona(1,28,F_,DUR-F_,92)
s.orchestra(.34)
s.scrivi(sys.argv[1])
