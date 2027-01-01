"""python montaggio.py en out.mp4 | python montaggio.py en --prova f1,f2 out.jpg cartella_png"""
import sys,os,re;Q=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(Q,'..','..','comune'))
import monta as M
def eti(V):
    T=[v['t0']-.06 for v in V];w=lambda i,p:[x for x in V[i]['parole'] if re.sub(r'[^a-z]','',x[0].lower())==p][0][1]
    return [(w(2,'next')-.05,T[3]-.1,'ruota','TOOTHED WHEEL',None,M.AZ,(120,235)),
            (w(4,'weight')-.05,w(4,'locks')+.2,None,'WEIGHT',None,M.AR,(540,235)),
            (w(6,'loose')-.05,T[7]-.1,'sfera','STEEL BALL',None,M.AZ,(640,960)),
            (w(9,'explosive')-.05,w(9,'yanks')+.1,'carica','EXPLOSIVE CHARGE',None,M.AR,(90,235)),
            (w(11,'bar')-.05,w(11,'lets')-.05,'barra','STEEL BAR',None,M.AR,(120,235))]
M.monta(Q,eti,{'yank','locks','fast','catches','brakes','lifts','crash','explosive','fires','yanks','tight','break','ribs','twists','pulls'},{'slowly','slides','know','spool','toothed','wheel','second','sensor','ball','go','save'})
