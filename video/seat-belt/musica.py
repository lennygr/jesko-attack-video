"""Voce, effetti e musica. Uso: python musica.py out.wav"""
import sys,os;Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(Q,'..','..','comune'))
from audio import *
import re
V=json.load(open(Q+'/tempi.json'));T=[v['t0']-.06 for v in V];DUR=round((V[-1]['t1']+.9)*30/60)*2.
def w(i,p): return [x for x in V[i]['parole'] if re.sub(r'[^a-z]','',x[0].lower())==p][0][1]
s=Traccia(Q,DUR);LK=w(1,'yank')+.23;DIVE=w(1,'so')-.04;SWI,CAT,LKS=w(4,'swings'),w(4,'catches'),w(4,'locks');BRA,ROL,LIF,WLK=w(7,'brakes'),w(7,'rolls')-.05,w(7,'lifts'),w(7,'locks')
FIR,YNK,TWI,OUT=w(9,'fires'),w(9,'yanks'),w(11,'twists'),w(11,'lets');R1,R2,R3,R4=w(12,'locks')-.28,w(12,'pulls')-.30,w(12,'and')-.03,w(12,'just')-.05
s.tagli([DIVE]+T[2:]+[R4])
def nastro(t,d,g): s.agg(filt(s.sfrega(d,700,14),3800),t,g,.1,.15)          # cintura che scorre
def giri(t0,t1,a,b,g):
    t=t0
    while t<t1: u=(t-t0)/(t1-t0);s.agg(s.clic(2700,.015,.7),t,g*(.6+.6*u),.1,.12);t+=1/(a+(b-a)*u)
def blocco(t,g=1.): s.agg(s.clic(720,.12,1),t,.5*g,0,.5);s.agg(s.colpo(72,.17),t,.75*g,0,.45)
nastro(.15,1.7,.07);nastro(LK-.18,.18,.28);blocco(LK,1.1)
giri(T[2],T[3],3,3,.05);giri(T[3],T[4],4.5,4.5,.07);nastro(T[3],T[4]-T[3],.035);giri(T[4],CAT+.10,6,34,.11);nastro(T[4],CAT-T[4],.06);s.agg(s.soffio(.3,500,2400),SWI-.15,.10,0,.2);blocco(CAT+.10,1.15)
x=x_(T[6]-T[5]+.1);e=np.minimum(1,x/.3)*np.minimum(1,(x[-1]-x)/.1);s.agg((filt(s.rum(len(x)),(90,420),'band')*1.1+.25*np.sin(2*np.pi*np.cumsum(62+10*x/x[-1])/R)+.3*filt(s.rum(len(x)),(900,3000),'band'))*e,T[5],.22,0,.1)
s.agg(s.nota(74,.3),w(6,'steel'),.09,0,.8);s.agg(s.stridio(.75,1900),BRA-.05,.20,0,.35)
x=x_(.45);s.agg(filt(s.rum(len(x)),(400,1600),'band')*np.minimum(1,x/.05)*np.exp(-x/.2),ROL-.1,.16,0,.3);s.agg(s.clic(1900,.06,.5),ROL+.28,.16,0,.3);s.agg(s.clic(1250,.08,.7),LIF+.02,.26,0,.4);blocco(WLK,1.1)
n_=s.soffio(.5,300,900);s.agg(n_,T[8]+.2,.06)
# carica esplosiva
x=x_(1.1);bo=np.tanh(3*(filt(s.rum(len(x)),1800)*np.exp(-x/.09)+.9*np.sin(2*np.pi*(44*x+5*(1-np.exp(-x*18))))*np.exp(-x/.28)))
s.agg(bo,FIR,.85,0,.5);s.agg(s.soffio(.45,700,5000,.15),FIR+.02,.22,0,.3);nastro(FIR+.12,YNK-FIR+.1,.20);s.agg(s.clic(900,.10,.9),YNK+.18,.32,0,.4)
x=x_(.9);s.agg(filt(np.sign(np.sin(2*np.pi*np.cumsum(34+10*x)/R))*.5+s.rum(len(x))*.25,(180,1100),'band')*np.minimum(1,x/.2)*np.exp(-x/.7),T[10]+.2,.12,0,.3)
x=x_(T[12]-TWI);s.agg(filt(np.sin(2*np.pi*np.cumsum(150+55*np.sin(2*np.pi*1.3*x)+70*x)/R)+.5*s.rum(len(x)),(200,2200),'band')*np.minimum(1,x/.15)*np.minimum(1,(x[-1]-x)/.2)*(.6+.4*np.sign(np.sin(2*np.pi*17*x))),TWI,.16,0,.35);nastro(OUT,T[12]-OUT-.1,.07)
blocco(R1+.28,.9);s.agg(bo[:int(.6*R)],R2+.05,.5,0,.4);nastro(R3,.5,.09)
for m,d in ((62,0),(66,.08),(69,.16)): s.agg(s.nota(m,.4),V[12]['t1']-.15+d,.07,0,.9)
# musica
for c,g in ((0,45),(1,43),(2,48),(3,47),(4,14),(5,61),(6,46)): s.strumento(c,g)
B=.25;C=[(38,(62,65,69)),(34,(62,65,70)),(41,(60,65,69)),(36,(60,64,67))]
def ost(a,b,v0,v1,bassi=True,archi=True,su=0):
    t=a;i=0
    while t<b-.05:
        k,h=C[(i//16)%4];u=(t-a)/max(.1,b-a);v=v0+(v1-v0)*u;s.suona(0,(h[0],h[1],h[2],h[1])[i%4]+su,t,.18,v+(10 if i%4==0 else 0))
        if bassi and i%4==0: s.suona(1,k,t,.45,v+22)
        if archi and i%16==0: [s.suona(2,q-12,t,min(4.1,b-t),v*.62) for q in h]
        t+=B;i+=1
def botta(t,v=112,n=(26,38)): [s.suona(3,q+12,t,1.8,v) for q in n]
ost(.05,LK-.3,52,60,False,False);botta(LK,108);[s.suona(4,q,DIVE+.18*k,1.2,58) for k,q in enumerate((74,77,81))]
ost(T[2],T[4],54,62);ost(T[4],CAT,66,92);botta(CAT+.10,116);[s.suona(5,q,CAT+.1,.9,82) for q in (38,50,57)]
ost(T[5],T[6],78,88);s.suona(4,81,w(6,'loose'),1.4,60);ost(T[6],BRA-.1,44,50,False,False);botta(BRA,92);[s.suona(2,q,BRA,WLK-BRA,54) for q in (50,53,57)];botta(WLK,112)
[s.suona(2,q,T[8],T[9]-T[8],44) for q in (50,57,62)];[s.suona(3,38,FIR-1.0+.12*k,.14,34+7*k) for k in range(8)];botta(FIR,120);[s.suona(5,q,FIR,1.1,92) for q in (38,50,57)]
[s.suona(2,q,T[10],T[11]-T[10],76) for q in (50,53,56,59)];botta(w(10,'tight'),98);ost(T[11],T[12]-.1,60,76);[s.suona(2,q,TWI,T[12]-TWI,58) for q in (57,62,65)]
botta(R1+.28,104);botta(R2+.1,110);[s.suona(5,q,R4,DUR-R4,84) for q in (38,50,57,62,66)];[s.suona(2,q,R4,DUR-R4,80) for q in (50,57,62,66,69,74)];[s.suona(4,q,R4+.14*k,1.6,64) for k,q in enumerate((74,78,81,86))];s.suona(1,26,R4,DUR-R4,94);botta(R4,104)
s.orchestra(.36)
s.scrivi(sys.argv[1])
