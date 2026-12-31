"""Voce, effetti e base ritmica. Uso: python musica.py out.wav"""
import sys,os;Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(Q,'..','..','comune'))
from audio import *
import re
V=json.load(open(Q+'/tempi.json'));T=[v['t0']-.06 for v in V];DUR=round((V[-1]['t1']+.9)*30/60)*2.
def w(i,p): return [x for x in V[i]['parole'] if re.sub(r'[^a-z]','',x[0].lower())==p][0][1]
s=Traccia(Q,DUR);CUT=w(0,'cable')+.02;SNAP=w(2,'snap')-.02;TG=w(3,'spinning')-.22;LOCK=w(4,'lock');STOP=w(5,'stops');YAN=w(6,'yanks');MOR=w(6,'rails')-.05;JAM=w(7,'tighter');OTC=w(8,'cut')+.02
s.tagli(T[1:4]+[TG]+T[4:])
def spezza(t,n=5,g=.5):
    for k,d in enumerate((0,.05,.02,.08,.035)[:n]): s.agg(s.corda(88+9*k),t+d,g/(1+.25*k),-.4+.2*k,.45)
def vento(t,d,g,pic=.8): s.agg(s.soffio(d,260,1500,pic),t,g,0,.2)
spezza(CUT);vento(CUT,1.15,.34);s.agg(s.stridio(.75),CUT+.93,.34,.1,.4);s.agg(s.colpo(52,.32),CUT+.93,.8,0,.5);s.agg(s.colpo(64,.25),CUT+1.62,.55,0,.5);s.agg(s.clic(620,.14,.9),CUT+1.62,.30,0,.6)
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
s.base(lambda t:.45 if t<CUT else .9 if t<T[1] else .75 if t<SNAP else .35 if t<T[3] else .75 if t<T[4] else 1. if t<LOCK else .5 if t<T[6] else .9 if t<T[8] else .55 if t<OTC else .8)
s.scrivi(sys.argv[1])
