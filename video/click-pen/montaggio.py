"""python montaggio.py en out.mp4 | python montaggio.py en --prova f1,f2 out.jpg cartella_png"""
import sys,os;Q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[Q,os.path.join(Q,'..','..','comune')]
import monta as M
from clic import w,T,CL,stato,FPS,FIN,SHO
fuori=lambda t:stato(t*FPS)[1]<.5
def conta(t):
    n=sum(c[1]<=t for c in CL if c[0]>=T[11]-.2);return (max(1,n),'CLICK' if n<2 else 'CLICKS',M.AR)
def eti(V):
    return [(w(2,'wheel')-.05,w(2,'spring')-.1,'rotella','WHEEL',None,M.AR,(110,250)),
            (w(2,'spring')-.02,T[3]-.08,'molla','SPRING',None,M.AZ,(110,300)),
            (w(3,'button')-.05,w(3,'down')+.1,'puls','BUTTON',None,M.AZ,(70,215)),
            (w(3,'past')-.02,T[4]-.08,'nerv','RIBS',None,M.BI,(800,215)),
            (T[4]+.05,T[5]-.08,None,'SAME PARTS, UNROLLED FLAT',None,M.GR,(540,150)),
            (T[7]+.05,T[8]-.08,None,'SAME PARTS, UNROLLED FLAT',None,M.GR,(540,150)),
            (w(9,'ink')-.05,T[10]-.08,'refill','INK TUBE',None,M.AR,(90,235))]
# grande scritta OUT / IN nelle prime frasi, poi il contatore dei clic
def cont(V):
    f=lambda t:(('OUT' if fuori(t) else 'IN'),'',M.AR if fuori(t) else M.AZ)
    return [(T[1]+.1,T[2]-.05,f,850,760),(w(5,'so')+.1,T[6]-.05,f,850,760),(T[11]+.05,99,conta,235,150)]
M.monta(Q,eti,{'press','open','click','shoves','past','turns','catches','stuck','out','shoots','wheel','boredom','rotating','tires'},{'button','close','spring','up','ribs','grooves','ink','tube','side','evenly'},contatori=cont)
