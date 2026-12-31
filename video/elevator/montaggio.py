"""python montaggio.py en out.mp4 | python montaggio.py en --prova f1,f2 out.jpg cartella_png"""
import sys,os;Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(Q,'..','..','comune'))
import monta as M
def eti(V):
    T=[v['t0']-.06 for v in V]
    return [(T[4]+.15,T[5]-.1,'reg','GOVERNOR',None,M.AZ,(560,250)),
            (T[6]+.45,T[7]-.08,'cuneo','WEDGES',None,M.AR,(110,300)),(T[6]+.2,T[7]-.08,None,'GAP EXAGGERATED',None,M.GR,(540,1230))]
def velocita(t,C=.34,F1=1.15,F2=1.95):      # stessi numeri della scena: caduta libera, poi frenata costante
    u=t-C;v=0 if u<0 else 9.81*u if u<F1 else max(0,9.81*F1*(1-(u-F1)/(F2-F1)));return round(v*2.23694),'mph',(M.AR if u<F2 else M.AZ)
def con(V):
    n=1.2;a=V[8]['t0']+n;return [(.34,V[1]['t0']-.2,velocita,540,215)]
M.monta(Q,eti,{'snapped','gone','fast','lock','stops','dead','yanks','wedges','tighter','grip','cut','bet'},{'fine','any','one','hold','saves','thinner','wheel','few','inches','skyscrapers'},{},con)
