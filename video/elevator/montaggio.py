"""python montaggio.py en out.mp4 | python montaggio.py en --prova f1,f2 out.jpg cartella_png"""
import sys,os;Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(Q,'..','..','comune'))
import monta as M
def eti(V):
    T=[v['t0']-.06 for v in V]
    return [(T[4]+.15,T[5]-.1,'reg','GOVERNOR',None,M.AZ,(560,250)),
            (T[6]+.55,T[7]-.08,'cuneo','WEDGES',None,M.AR,(110,300)),(T[6]+.2,T[7]-.08,None,'GAP EXAGGERATED',None,M.GR,(540,1230)),
            (T[8]+.15,T[9]-.08,None,'NEW YORK, 1854',None,M.GR,(540,1290))]
M.monta(Q,eti,{'cut','cable','snap','fall','fast','lock','stops','yanks','wedges','jams','tighter','rope'},{"won't",'single','hold','thinner','wheel','few','inches'},{('eighteen','fifty-four,'):'1854,'})
