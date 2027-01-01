"""Voce, effetti e musica. Uso: python musica.py out.wav"""
import sys,os;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.join(Q,'..','..','comune')]
from audio import *
from clic import w,T,DUR,CL,A,B,SHO,FIN,LIFT,V
s=Traccia(Q,DUR);WHE=w(8,'the',1)-.05
s.tagli(T[1:3]+[w(2,'spring')-.06]+T[3:7]+[w(5,'so')-.05]+T[7:9]+T[10:12])
def giu(t,g=1.): s.agg(s.clic(2300,.018,1.),t,.34*g,-.05,.16);s.agg(s.clic(950,.03,.6),t+.004,.22*g,0,.2)
def su(t,g=1.): s.agg(s.clic(3100,.014,.9),t,.24*g,.08,.16);s.agg(s.clic(1500,.03,.5),t+.006,.14*g,0,.2)
for c in CL:
    if c in (A,B): continue
    g=1.1 if c[0]<T[2] else .8 if c[0]>=T[11]-.2 else .95
    giu(c[1]-.02,g);su(c[3]-.05,g)
def scorre(t,d,g,f=1900): s.agg(filt(s.sfrega(d,f,26),6000),t,g,0,.25)
# clic lento 1: la molla si carica, la rotella supera le nervature, scivola e si ferma
x=x_(A[1]-A[0]);s.agg((np.sin(2*np.pi*np.cumsum(180+170*x/x[-1])/R)*.3+filt(s.rum(len(x)),(700,2600),'band')*.5)*np.minimum(1,x/.2)*np.minimum(1,(x[-1]-x)/.1),A[0],.07,0,.3)
giu(w(4,'clear')-.1,.8);scorre(w(4,'back'),w(4,'turns')-w(4,'back')-.1,.16);s.agg(s.clic(1150,.10,.8),w(4,'turns'),.42,0,.4);s.agg(s.colpo(80,.14),w(4,'turns'),.45,0,.3)
s.agg(s.clic(780,.13,.9),w(5,'catches'),.30,0,.5)
# clic lento 2
giu(w(6,'turns')-.05,.9);scorre(w(7,'grooves'),SHO-w(7,'grooves')-.15,.13);s.agg(s.soffio(.25,900,5200,.7),SHO-.12,.22,0,.3);su(SHO+.10,1.5);s.agg(s.colpo(95,.14),SHO+.10,.5,0,.35)
# scrittura
for a,b in ((T[10]+.05,LIFT-.08),(LIFT+.50,T[11]-.05)):
    if b-a>.15: s.agg(filt(s.sfrega(b-a,2600,7),7000),a,.06,0,.12)
for m,d in ((62,0),(66,.08),(69,.16)): s.agg(s.nota(m,.4),V[11]['t1']-.15+d,.07,0,.9)
# musica: pizzicati leggeri
for c,g in ((0,45),(1,43),(2,48),(3,47),(4,14),(5,61),(6,11)): s.strumento(c,g)
Bt=.25;C=[(38,(62,66,69)),(35,(62,66,71)),(43,(62,67,71)),(33,(61,64,69))]
def ost(a,b,v0,v1,bassi=True,archi=True,su_=0):
    t=a;i=0
    while t<b-.05:
        k,h=C[(i//16)%4];u=(t-a)/max(.1,b-a);v=v0+(v1-v0)*u;s.suona(0,(h[0],h[2],h[1],h[2])[i%4]+su_,t,.18,v+(10 if i%4==0 else 0))
        if bassi and i%4==0: s.suona(1,k,t,.45,v+20)
        if archi and i%16==0: [s.suona(2,q-12,t,min(4.1,b-t),v*.58) for q in h]
        t+=Bt;i+=1
def botta(t,v=104,n=(26,38)): [s.suona(3,q+12,t,1.6,v) for q in n]
ost(.05,T[2]-.1,52,64,False,False);[s.suona(4,q,T[2]+.16*k,1.2,56) for k,q in enumerate((74,78,81))]
ost(T[2],T[3],54,62);ost(T[3],T[4],60,78);[s.suona(2,q,T[4],w(4,'turns')-T[4],50) for q in (50,57,61)];botta(w(4,'turns'),104)
ost(T[5],T[6],54,60,True,False);ost(T[6],T[7],62,80);[s.suona(2,q,T[7],SHO-T[7],54) for q in (52,57,61)];botta(SHO+.10,112);[s.suona(5,q,SHO+.1,.8,76) for q in (38,50,57)]
ost(T[8],T[9],62,70);botta(w(8,'wheel'),92);ost(T[9],T[10],60,72,True,True,12);ost(T[10],T[11],54,62);ost(T[11],FIN,64,86)
ost(FIN,w(11,'tires'),80,92,True,True,12);F_=w(11,'tires')+.05;botta(F_,108);[s.suona(5,q,F_,DUR-F_,80) for q in (38,50,57,62,66)];[s.suona(2,q,F_,DUR-F_,78) for q in (50,57,62,66,69,74)];[s.suona(4,q,F_+.12*k,1.5,64) for k,q in enumerate((74,78,81,86))];s.suona(1,26,F_,DUR-F_,92)
s.orchestra(.34)
s.scrivi(sys.argv[1])
