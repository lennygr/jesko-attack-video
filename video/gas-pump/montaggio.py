"""python montaggio.py en out.mp4 | python montaggio.py en --prova f1,f2 out.jpg cartella_png"""
import sys,os;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.join(Q,'..','..','comune')]
import monta as M
from pistola import w,T,S1,S2,CH,SC,CM,ea
def galloni(t): u=min(1,max(0,(t-S1-.1)/(S2-S1-.1)));return ('%.2f'%(11.46+.58*u),'GAL',M.AR if t<S2 else M.BI)
def eti(V):
    return [(w(2,'tiny')-.05,T[3]-.08,'foro','TINY HOLE',None,M.AZ,(90,300)),
            (w(3,'narrow')-.05,T[4]-.08,'strett','SUCTION',None,M.AZ,(70,215)),
            (w(4,'thin')-.05,T[5]-.08,'tubo','AIR TUBE',None,M.AZ,(90,215)),
            (w(6,'rubber')-.05,w(6,'lifts')-.1,'membr','DIAPHRAGM',None,M.AZ,(560,215)),
            (w(6,'lifts'),T[7]-.08,'perno','PIN',None,M.AR,(90,215)),
            (w(7,'steel')-.05,w(7,'so')-.12,'sfera','STEEL BALLS',None,M.AR,(60,215)),
            (w(8,'still')-.05,w(8,'so')-.12,'leva','HANDLE',None,M.AR,(640,250)),
            (w(8,'spring')-.05,T[9]-.08,'molla','SPRING',None,M.AZ,(700,215)),
            (T[9]+.1,w(9,'gas',1)-.14,None,'GAS',64,M.BI,(385,1225)),(T[9]+.1,w(9,'gas',1)-.14,None,'DIESEL',64,M.BI,(705,1225)),
            (w(9,'gas',1),T[10]-.08,None,'GAS',64,M.AR,(325,235)),(w(9,'gas',1),T[10]-.08,None,'DIESEL',64,M.AZ,(755,235)),
            (w(10,'diesel')-.05,T[11]-.08,'dF','DIESEL','15/16 in',M.AR,(70,330)),(T[10]+.1,T[11]-.08,None,'GAS CAR',48,M.BI,(900,760)),
            (w(11,'gas')-.05,99,'gF','GAS','13/16 in',M.AR,(80,330)),(T[11]+.1,99,None,'DIESEL CAR',46,M.BI,(905,760))]
M.monta(Q,eti,{'stops','full','rushes','rises','covers','lifts','pin','balls','slip','loses','grip','slams','shut','spark','squeezed','wider','wide','mistake'},{'hole','suction','air','tube','narrow','diaphragm','spring','diesel'},contatori=lambda V:[(T[0],T[1]-.05,galloni,540,170)])
