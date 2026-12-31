"""Voce, effetti e base ritmica. Uso: python musica.py out.wav"""
import sys,os;Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(Q,'..','..','comune'))
from audio import *
import re
V=json.load(open(Q+'/tempi.json'));T=[v['t0']-.06 for v in V];DUR=round((V[-1]['t1']+.9)*30/60)*2.
def w(i,p): return [x for x in V[i]['parole'] if re.sub(r'[^a-z]','',x[0].lower())==p][0][1]
s=Traccia(Q,DUR);CUT=.34;SNAP=w(2,'all')-.05;SKY=w(9,'and')-.05;TG=w(3,'spinning')-.22;LOCK=w(4,'lock');STOP=w(5,'stops');YAN=w(6,'yanks');MOR=w(6,'rails')-.05;JAM=w(7,'tighter');OTC=w(8,'cut')+.02
s.tagli(T[1:4]+[TG]+T[4:]+[SKY])
def spezza(t,n=5,g=.5):
    for k,d in enumerate((0,.05,.02,.08,.035)[:n]): s.agg(s.corda(88+9*k),t+d,g/(1+.25*k),-.4+.2*k,.45)
def vento(t,d,g,pic=.8): s.agg(s.soffio(d,260,1500,pic),t,g,0,.2)
spezza(CUT);vento(CUT,1.35,.40);s.agg(s.stridio(.9),CUT+1.13,.34,.1,.4);s.agg(s.colpo(52,.32),CUT+1.13,.8,0,.5);s.agg(s.colpo(64,.25),CUT+1.95,.55,0,.5);s.agg(s.clic(620,.14,.9),CUT+1.95,.30,0,.6)
for k in range(5): s.agg(s.clic(1500+90*k,.09),T[1]+.55+.09*k,.13,-.4+.2*k,.4)
q=w(1,'any')-.10
for m,d in ((62,0),(69,.07)): s.agg(s.nota(m),q+d,.09,0,.8)
spezza(SNAP,5,.55);vento(SNAP,.9,.26,.9)
s.agg(s.sfrega(w(3,'spinning')-T[3]-.2,900,9),T[3]+.1,.03,.2,.2)
def giri(t0,t1,a,b,g):   # ticchettio della ruota che accelera
    t=t0
    while t<t1: u=(t-t0)/(t1-t0);s.agg(s.clic(2300,.018,.8),t,g*(.6+.6*u),.1,.15);t+=1/(a+(b-a)*u)
giri(TG,T[4],9,9,.10);giri(T[4],LOCK,9,30,.12);s.agg(s.clic(700,.13,1),LOCK,.55,0,.6);s.agg(s.colpo(70,.18),LOCK,.75,0,.5)
s.agg(s.clic(1100,.10,.8),STOP,.32,.3,.5);x=x_(.8);s.agg(np.sin(2*np.pi*np.cumsum(140+160*np.minimum(1,x/.7))/R)*np.minimum(1,x/.05)*np.exp(-x/.5),STOP+.02,.07,.3,.5)
s.agg(s.sfrega(max(.25,MOR-YAN),1300,26),YAN,.11,.1,.3);s.agg(s.clic(820,.12,1),MOR,.45,.1,.5);s.agg(s.colpo(80,.14),MOR,.5,.1,.4)
s.agg(s.stridio(JAM-T[7]+.5),T[7],.24,.15,.5);s.agg(s.colpo(54,.3),JAM+.5,.6,0,.5)
s.agg(s.sfrega(.9,420,5),T[8]+.3,.05,-.2,.3);s.agg(filt(s.corda(120),2600),OTC,.6,0,.5);s.agg(s.clic(520,.11,1),OTC+.13,.55,0,.6);s.agg(s.colpo(74,.2),OTC+.13,.7,0,.5)
for m,d in ((62,0),(66,.08),(69,.16)): s.agg(s.nota(m,.4),V[9]['t1']-.1+d,.07,0,.9)

# tema di tensione in re minore: pizzicati, contrabbassi, archi; tace mentre si aspetta e si apre alla fine
for c,g in ((0,45),(1,43),(2,48),(3,47),(4,14),(5,61),(6,46)): s.strumento(c,g)
B=.25;C=[(38,(62,65,69)),(34,(62,65,70)),(41,(60,65,69)),(36,(60,64,67))]
def ost(a,b,v0,v1,bassi=True,archi=True):
    t=a;i=0
    while t<b-.05:
        k,h=C[(i//16)%4];u=(t-a)/max(.1,b-a);v=v0+(v1-v0)*u;s.suona(0,(h[0],h[1],h[2],h[1])[i%4],t,.18,v+(10 if i%4==0 else 0))
        if bassi and i%4==0: s.suona(1,k,t,.45,v+22)
        if archi and i%16==0: [s.suona(2,q-12,t,min(4.1,b-t),v*.62) for q in h]
        t+=B;i+=1
def botta(t,v=112,n=(26,38)): [s.suona(3,q+12,t,1.8,v) for q in n]
botta(CUT);[s.suona(2,q,CUT,1.9,86) for q in (50,53,56,59)];botta(CUT+1.95,96)
ost(CUT+2.4,T[1],44,52,False);ost(T[1],SNAP-.05,54,64);s.suona(4,81,w(1,'any'),1.5,62);botta(SNAP,100)
ost(SNAP+.9,T[3]+.1,40,44,False,False);ost(T[3]+.3,T[4],56,66);ost(T[4],LOCK-.05,66,92);botta(LOCK,118);[s.suona(5,q,LOCK,.9,84) for q in (38,50,57)]
[s.suona(2,q,LOCK+.1,T[6]-LOCK,40) for q in (50,57)];s.suona(1,38,STOP,1.2,88)
ost(T[6],MOR,60,78);botta(MOR,96);ost(T[7],T[8]-.05,78,96);[s.suona(5,q,JAM,1.3,80) for q in (38,50,57)]
[s.suona(6,q,T[8]+.18*k,2.2,58) for k,q in enumerate((50,57,62,65))];ost(T[8]+.9,OTC-1.1,44,50,False)      # poi silenzio prima del taglio
[s.suona(3,38,OTC-1.0+.12*k,.14,34+7*k) for k in range(8)];botta(OTC+.13,110);[s.suona(2,q,OTC+.2,max(.3,SKY-OTC-.2),46) for q in (50,54,57)]
botta(SKY,112);[s.suona(5,q,SKY,DUR-SKY,92) for q in (38,50,57,62,66)];[s.suona(2,q,SKY,DUR-SKY,84) for q in (50,57,62,66,69,74)];[s.suona(4,q,SKY+.14*k,1.6,66) for k,q in enumerate((74,78,81,86))];s.suona(1,26,SKY,DUR-SKY,96)
s.orchestra(.36)
s.scrivi(sys.argv[1])
