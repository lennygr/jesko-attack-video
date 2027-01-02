"""Pistola della benzina: eventi e cinematica nel tempo, senza Blender. Centimetri.
Catena (brevetto US 3946773): membrana -> perno -> sfere -> stantuffo (fulcro della leva) -> valvola principale chiusa dalla molla."""
import json,os,re,numpy as np
Q=os.path.dirname(os.path.abspath(__file__));V=json.load(open(os.path.join(Q,'tempi.json')));FPS=30
def w(i,p,n=0): return [x for x in V[i]['parole'] if re.sub(r"[^a-z]",'',x[0].lower())==p][n][1]
T=[v['t0']-.06 for v in V];NF=int(round((V[-1]['t1']+.9)*FPS/60))*60;DUR=NF/FPS
def ea(t,a,b): x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def sc(t,a,b): x=min(1,max(0,(t-a)/(b-a)));return x*x          # scatto: accelera e sbatte
ALZ=.40;CAD=.70;XS=3.5;XM=10.5    # alzata valvola, corsa stantuffo, asse stelo, appoggio mano
RP=.30;RS=.22                      # raggio perno, raggio sfere
S1=w(0,'squeeze')-.02;S2=w(0,'stops')-.02
CO=w(5,'covers')-.02;ME=w(6,'pulls')+.05;LI=w(6,'lifts');SL=w(7,'slip')-.02;PE=w(7,'loses')-.02;CH=w(8,'slams')+.02
def stato(t):
    """mano 0-1, perno 0-1 (alzata), caduta stantuffo, alzata valvola, sfere (raggio del centro)"""
    if t<T[2]: m=ea(t,S1,S1+.25);p=ea(t,S2-.06,S2);d=CAD*sc(t,S2-.01,S2+.10)
    else: m=1.;p=.45*ea(t,ME,ME+.9)+.55*ea(t,LI-.05,LI+.55);d=.12*ea(t,SL,SL+.45)+.20*ea(t,PE,PE+.55)+(CAD-.32)*sc(t,CH,CH+.13)
    r=RP+RS-min(.12,d)
    # la mano tiene fermo il punto XM: la leva ruota attorno a quel punto quando il fulcro cade
    alz=max(0.,m*ALZ-d*(1-XS/XM));return m,p,d,alz,r
flusso=lambda t:stato(t)[3]/ALZ
def aria(t): return flusso(t)*(1-ea(t,CO,CO+.12) if t>T[2] else 1-ea(t,S2-.15,S2-.05))
_f=np.array([flusso(k/FPS) for k in range(NF+2)]);_a=np.array([aria(k/FPS) for k in range(NF+2)]);FF=np.cumsum(_f)/FPS;FA=np.cumsum(_a)/FPS
def livello(t):
    """quota del carburante nel bocchettone rispetto al foro (cm, lungo il beccuccio)"""
    if t<T[1]: return -7+6.9*ea(t,S1,S2)+.1
    if t<T[2]: return .35
    return -5.5+5.5*(.35*ea(t,T[5]-.1,w(5,'rises'))+.65*ea(t,w(5,'rises')-.15,CO+.02))+.45*ea(t,CO,CO+.5)
# ultime scene
SC=w(9,'spark')-.02;CM=w(9,'squeezed')+.22;UR=w(10,'wide')-.02;EN=w(11,'slides')-.05
if __name__=='__main__':
    print('NF',NF,DUR,[round(x,2) for x in T]);print(dict(S1=S1,S2=S2,CO=CO,ME=ME,LI=LI,SL=SL,PE=PE,CH=CH,SC=SC,CM=CM,UR=UR,EN=EN))
