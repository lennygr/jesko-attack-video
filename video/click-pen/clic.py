"""Meccanismo della penna a scatto: clic nel tempo e moto della rotella (senza Blender). Usato da scena, montaggio e musica.
Angoli in gradi, quote in centimetri; z=0 e' il bordo inferiore delle nervature fisse.
La molla spinge sempre la rotella verso l'alto: dove trova un piano inclinato scivola e quindi gira."""
import json,os,re,numpy as np
Q=os.path.dirname(os.path.abspath(__file__));V=json.load(open(os.path.join(Q,'tempi.json')));FPS=30
def w(i,p,n=0): return [x for x in V[i]['parole'] if re.sub(r'[^a-z]','',x[0].lower())==p][n][1]
T=[v['t0']-.06 for v in V];NF=int(round((V[-1]['t1']+.9)*FPS/60))*60;DUR=NF/FPS
SL=.26/45;HF=.26;ZR=.86;ZP0=ZR+22.5*SL;DM=.95;LA=26.    # pendenza, appoggio, quota a riposo, pulsante, corsa, larghezza dente
GR0=62.   # la nervatura va da 0 a 62 gradi, poi 28 gradi di scanalatura
CL=[];RT=[]   # clic: (giu0, giu1, su0, su1); ritmi: (t0,t1,velocita,gradi al secondo)
def clic(a,p=.12,h=.05,r=.15): CL.append((a,a+p,a+p+h,a+p+h+r));return CL[-1]
# prime due frasi: fuori, dentro, fuori, dentro
clic(w(0,'press'));clic(w(0,'way')-.1);clic(w(1,'open')-.05);clic(w(1,'close')-.05)
# clic lento 1 (frasi 3 e 4)
A=(w(3,'button')-.05,w(3,'ribs')+.12,w(4,'clear')+.15,w(4,'turns')-.05);CL.append(A);RT.append((A[0],w(4,'turns')-.25,1.4,36.));RT.append((w(4,'turns')-.25,T[5],3.,110.))
# clic lento 2 (frasi 6 e 7)
B=(w(6,'click')-.05,w(6,'turns')+.10,T[7]-.55,w(7,'line')+.25);CL.append(B);SHO=w(7,'shoots');RT.append((B[0],T[7]-.1,3.,60.));RT.append((T[7]-.1,SHO-.05,1.,22.));RT.append((SHO-.05,SHO+1.,5.,400.))
for a in (w(8,'button')-.05,w(8,'wheel')-.08): clic(a,.2,.06,.26);RT.append((a,a+.8,5.,330.))
for a in (w(9,'in'),w(9,'wheel')-.1,w(9,'ink')-.05): clic(a,.18,.05,.24);RT.append((a,a+.7,5.,330.))
LIFT=w(10,'writes')+.16;clic(LIFT,.09,.02,.10);clic(LIFT+.24,.09,.02,.10)
FIN=w(11,'your')-.05
_t=w(11,'every')-.05
while _t<V[-1]['t1']+.1: clic(_t,.10,.03,.13);_t+=.34
def premuto(t):
    for a,b,c,d in CL:
        if a<=t<=d:
            e=lambda x:x*x*(3-2*x)
            return DM*(e((t-a)/(b-a)) if t<b else 1. if t<c else 1-e((t-c)/(d-c)))
    return 0.
def _sim():
    N=40;dt=1/FPS/N;z=ZR;L=0.;R=[];EV=[];n=0
    for k in range((NF+2)*N):
        t=k*dt;zp=ZP0-premuto(t);v,o=14.,900.
        for a,b,v_,o_ in RT:
            if a<=t<b: v,o=v_,o_
        ap=(np.floor((L-22.5-1e-6)/45)+1)*45+22.5;limP=zp-SL*(ap-L);x=L%90.
        if x<1e-6 or x>90-1e-6: limR=9. if z>0 or True else 0.
        elif x<=45+1e-6: limR=SL*x
        elif x<LA+GR0-1e-6: limR=SL*(x-45)
        else: limR=9.
        su=z+v*dt;nz=min(su,limP,limR,ZR);frena=nz<su-1e-9 and nz<ZR-1e-9
        if frena:
            # parete successiva: nervatura (a 45k) e dente del pulsante (a 22.5+45k)
            m=L+o*dt;w_=(np.floor((L+1e-6)/45))*45
            if abs(L-w_)<1e-5:
                if nz>-.004: m=L          # ancora dentro la scanalatura o contro il fermo
            else: m=min(m,w_+45)
            if abs(L-ap)<1e-5:
                if nz>zp-45*SL+1e-3: m=min(m,ap)
            elif L<ap: m=min(m,ap)
            if m!=L: L=m;ap=(np.floor((L-22.5-1e-6)/45)+1)*45+22.5 if abs(L-ap)>1e-5 else ap;nz=min(nz,zp-SL*(ap-L))
        elif 1e-6<x and x>=LA+GR0-1e-6: L=min(L+o*dt,np.ceil(L/90)*90)
        z=nz
        if k%N==0: R.append((zp,z,L))
    return np.array(R)
ST=_sim()
def stato(f):
    """pulsante, rotella, gradi (anche a fotogrammi frazionari)"""
    f=max(0,min(len(ST)-1.001,f));i=int(f);u=f-i;return tuple(ST[i]*(1-u)+ST[i+1]*u)
if __name__=='__main__':
    print('fotogrammi',NF,'clic',len(CL))
    for c in CL:
        q=stato(c[3]*FPS+4);print([round(x,2) for x in c],'->',[round(float(x),3) for x in q],'FUORI' if q[1]<.5 else 'dentro')
    for f in range(int(A[0]*30),int((A[3]+.3)*30),4): print(f,round(f/30,2),[round(float(x),3) for x in stato(f)])
    print('---')
    for f in range(int(B[0]*30),int((B[3]+.4)*30),3): print(f,round(f/30,2),[round(float(x),3) for x in stato(f)])
