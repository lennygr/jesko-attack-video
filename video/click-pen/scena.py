"""Penna a scatto. Centimetri, asse Z, punta in basso; z=0 = bordo inferiore delle nervature. Vista srotolata attorno a (60,0,0), foglio attorno a (120,0,0).
 python scena.py render INIZIO FINE CARTELLA [larghezza campioni] | lista f1,f2 CARTELLA larghezza campioni | ancore file.json"""
import sys,os;_q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_q,os.path.join(_q,'..','..','comune')]
__import__('bpy').ops.wm.read_factory_settings(use_empty=True)
from scena_base import *
from clic import w,T,NF,DUR,FPS,V,SL,HF,ZP0,ZR,LA,GR0,stato,A,B,SHO,LIFT,FIN
rad=math.radians
# ================================================================= materiali
attivo('nerv',(.50,.55,.62),1,.30,.5);attivo('rot',(.78,.60,.36),1,.28,.75);attivo('puls',(.62,.65,.69),.7,.34,.5);attivo('molla',(.62,.65,.70),1,.25,.7);attivo('refill',(.50,.53,.57),1,.30,.5);attivo('ottone',(.85,.60,.25),.35,.34,.5);attivo('sferaS',(.80,.82,.85),1,.10,.8)
nuovo_mat('barI',(.72,.70,.65),0,.33,.6);nuovo_mat('barA',(.50,.53,.57),.45,.36,.4);nuovo_mat('carta',(.022,.026,.034),0,.7);luce('inch',(.10,.55,1),1.5)
XN=raggi(MAT['nerv'],0.,(.45,.62,.85),.75);XI=raggi(MAT['barI'],0.,BLU,.42);XA=raggi(MAT['barA'],0.,BLU,.42)
luce('segA',(1,.20,.012),1.7);luce('segB',(.02,.62,1),1.3)
# ================================================================= geometria a settori, in tondo o srotolata
RM=.36
def settore(a0,a1,basso,alto,r0,r1,piano=False,n=None,w_=.008):
    """solido fra due raggi; basso e alto = funzioni dell'angolo (gradi, rispetto all'inizio)"""
    n=n or max(3,int((a1-a0)/2.)+1);N=[]
    for a in np.linspace(a0,a1,n):
        for r in (r0,r1):
            for g in (basso,alto):
                z=g(a);N.append((RM*rad(a),-(r-RM),z) if piano else (r*sin(rad(a)),-r*cos(rad(a)),z))
    f=[(0,1,3,2),((n-1)*4,(n-1)*4+2,(n-1)*4+3,(n-1)*4+1)]
    for i in range(n-1):
        p,q=i*4,i*4+4;f+=[(p,q,q+1,p+1),(p+2,p+3,q+3,q+2),(p,p+2,q+2,q),(p+1,q+1,q+3,p+3)]
    return smussa(mesh(N,f),w_,2,38)
k_=lambda c:(lambda a:c)
def nervature(ks,piano=False,z1=1.15):
    L=[]
    for k in ks:
        o=90*k;L+=[settore(o+.4,o+45,lambda a,o=o:SL*(a-o),k_(z1),.345,.455,piano),settore(o+45,o+GR0,lambda a,o=o:SL*(a-o-45),k_(z1),.345,.455,piano)]
    return unisci(L)
def rotella(ks,piano=False):
    """denti inclinati (in alto) su un corpo; bordo avanti a 90k, quota 0 = punta del dente"""
    L=[]
    for k in ks:
        o=90*k;L.append(settore(o-LA+.6,o-.6,k_(-.50),lambda a,o=o:SL*(a-o),.20,.440,piano))
    for k in range(ks[0]*2,ks[-1]*2+2): o=45*k;L.append(settore(o-45,o,k_(-.55),lambda a,o=o:SL*(a-o),.20,.330,piano,w_=.006))
    return unisci(L)
def corona(ks,piano=False):
    """pulsante: otto denti (punta a 22.5+45k) e quattro guide nelle scanalature; quota 0 = punta"""
    L=[settore(22.5+45*(k-1),22.5+45*k,lambda a,k=k:SL*(a-22.5-45*k),k_(.50),.20,.330,piano,w_=.006) for k in range(ks[0]*2,ks[-1]*2+2)]
    for k in ks: o=90*k;L.append(settore(o-LA+1.5,o-1.5,lambda a,o=o:SL*(a-22.5-o),k_(.50),.330,.440,piano))
    return unisci(L)
# ================================================================= penna
PEN=vuoto('PEN');PUL=vuoto('PUL',PEN);ROT=vuoto('ROT',PEN);REF=vuoto('REF',PEN)
NER=obj('nerv',nervature(range(4)),'nerv','mec',PEN,liscio=30)
ROo=obj('rot',rotella(range(4)),'rot','mec',ROT,liscio=30);ROb=obj('rotc',unisci([tf(tornio([(-.55,.20),(-.55,.345),(-.60,.36),(-.72,.36),(-.76,.33),(-.78,.20)],64,True),XaZ)]),'rot','mec',ROT)
PUo=obj('cor',corona(range(4)),'puls','mec',PUL,liscio=30)
obj('stelo',tf(unisci([tubo_cil(.325,.20,.48,3.0,64,.01),tubo_cil(.435,.30,1.58,1.68,64,.01)]),XaZ),'puls','mec',PUL)
CAP=obj('tappo',tf(tornio([(1.70,1e-4),(1.70,.36),(2.78,.36),(2.86,.345),(2.91,.30),(2.935,.20),(2.94,1e-4)],72),XaZ),'puls','tappo',PUL,liscio=40)
def molla_o(r,f,g,gr,z0): return obj(gr,tf(molla(r,f,g,1.,10),XaZ),'molla',gr,PEN,(0,0,z0),liscio=60)
MS=molla_o(.385,.026,7,'mec',1.17);MP=molla_o(.155,.022,17,'mpun',-9.13)
# refill: quota 0 = punta dei denti della rotella
ZT=-10.24
obj('tubo',tf(tornio([(-.80,1e-4),(-.80,.19),(-.82,.20),(-8.26,.20),(-8.30,.185),(-8.30,1e-4)][::-1],56),XaZ),'refill','refill',REF,liscio=40)
RFo=GR['refill'][0]
obj('ott',tf(tornio([(-8.28,1e-4),(-8.28,.105),(-9.70,.105),(-9.74,.095),(-10.16,.052),(-10.205,.047),(-10.205,1e-4)][::-1],56),XaZ),'ottone','refill',REF,liscio=30)
SFo=obj('sfera',tf(tornio([(.05*cos(a),max(1e-5,.05*sin(a))) for a in np.linspace(pi,0,24)],40),XaZ,Tr(0,0,ZT+.05)),'sferaS','refill',REF,liscio=80)
# segni sul refill: servono a leggere la rotazione
SEG=[]
for k in range(4):
    a0=90*k-9;m='segA' if k==0 else 'segB'
    SEG.append(obj('seg',settore(a0,a0+18,k_(-8.255),k_(-.90),.19,.207,False,6,.001),m,'segni',REF,liscio=40))
    SEG.append(obj('segp',settore(a0-8,a0+26,k_(-9.66),k_(-8.34),.10,.110,False,6,.0005),m,'segni',REF,liscio=40))
# fusto
def guscio(P,sp): return tf(tornio(P+[(z,r-sp) for z,r in P[::-1]],96,True),XaZ)
obj('fa',guscio([(-.88,.555),(-.86,.565),(1.0,.565),(2.4,.535),(2.70,.505),(2.75,.47)],.07),'barA','fusto',PEN,liscio=35)
obj('fan',guscio([(-1.06,.545),(-1.05,.585),(-.93,.585),(-.92,.545)],.06),'barA','fusto',PEN,liscio=35)
obj('fi',guscio([(-7.62,.475),(-7.60,.49),(-6.0,.555),(-3.5,.58),(-1.10,.565),(-1.08,.55)],.075),'barI','fusto',PEN,liscio=35)
obj('fc',tf(tornio([(-9.72,.125),(-9.72,.155),(-9.69,.18),(-8.9,.315),(-8.2,.425),(-7.66,.487),(-7.64,.475),(-7.64,.40),(-8.2,.345),(-8.9,.235),(-9.15,.19),(-9.17,.125)],96,True),XaZ),'barA','fusto',PEN,liscio=35)
# molletta, sul lato destro-posteriore
cl=unisci([scatola((-.17,.655,-1.9),(.17,.70,2.25),.018,3),scatola((-.15,.46,1.92),(.15,.69,2.24),.03,3),tf(scatola((-.15,-.05,-.13),(.15,.05,.13),.04,3),Tr(0,.645,-1.78))]);obj('clip',tf(cl,Matrix.Rotation(rad(-62),4,'Z')),'barA','clip',PEN,liscio=35)
# ================================================================= vista srotolata
FLX=60.;FL=vuoto('FL',None,(FLX,0,0));FR=vuoto('FR',FL);FP=vuoto('FP',FL)
NE2=obj('nervP',nervature(range(-2,16),True),'nerv','piano',FL,liscio=30);RO2=obj('rotP',rotella(range(-2,16),True),'rot','piano',FR,liscio=30);PU2=obj('corP',corona(range(-2,16),True),'puls','piano',FP,liscio=30)
# ================================================================= foglio e scrittura
CAX=120.;FOG=vuoto('FOG',None,(CAX,0,0));obj('carta',scatola((-30,-30,-.05),(30,30,0),0,0),'carta','carta',FOG,liscio=0)
TS=T[10]
def traccia(t):
    """posizione della sfera sul foglio"""
    s=(t-TS)*.95;return (-1.15+s*.80+.21*sin(s*7.5),.0+.25*cos(s*7.5))
PT=[traccia(TS-1.2+k/150) for k in range(int((T[11]-TS+1.3)*150))]
def _tr():
    v=[];f=[]
    for i,(x,y) in enumerate(PT):
        a=PT[max(0,i-1)];b=PT[min(len(PT)-1,i+1)];d=Vector((b[0]-a[0],b[1]-a[1])).normalized();nx,ny=-d.y*.024,d.x*.024
        v+=[(x+nx,y+ny,.004),(x-nx,y-ny,.004)]
        if i: f.append((2*i-2,2*i-1,2*i+1,2*i))
    m=D.meshes.new('tr');m.from_pydata(v,[],f);m.materials.append(MAT['inch']);m['ok']=1;return m
TRA=obj('traccia',_tr(),None,'traccia',FOG,liscio=0);TCO=np.zeros(len(TRA.data.vertices)*3);TRA.data.vertices.foreach_get('co',TCO);TCO=TCO.reshape(-1,3)
# ================================================================= luci, camera
mondo(.85)
FAR=[((-2.4,-3.0,2.2),1.5,190,(1,1,1)),((2.6,-2.4,.4),1.3,100,(.8,.89,1)),((-1.4,1.6,3.0),.9,90,(1,.95,.88)),((1.8,2.2,-.6),.9,80,(.7,.85,1))]
LUX=faretti(FAR);CAM=camera(.02)
# ================================================================= regia
SPR=w(2,'spring')-.06;TIP=w(5,'so')-.05;WHE=w(8,'the',1)-.05;ON=w(1,'so')
SH=[ # inizio, camera a (da, verso, focale), camera b, diaframma, luce (centro, scala)
 (0,((-2.4,-7.6,5.6),(.55,0,1.35),50),((-1.6,-5.6,5.2),(.62,0,1.85),50),6,((.5,0,2.0),2.)),                      # 0 pollice e pulsante
 (T[1],((-2.3,-6.2,-7.6),(0,0,-9.25),50),((-1.6,-4.6,-8.4),(0,0,-9.45),50),5,((0,0,-9),1.6)),                     # 1 punta che esce
 (T[2],((-3.2,-8.6,3.4),(0,0,.8),50),((-1.3,-3.0,1.25),(0,0,.28),50),5,((0,0,.5),1.15)),                          # 2 raggi X sulla rotella
 (SPR,((-1.9,-3.9,-8.0),(0,0,-8.75),50),((-1.4,-3.3,-8.3),(0,0,-8.65),50),5,((0,0,-8.6),1.1)),                     # 3 molla
 (T[3],((-1.25,-3.2,1.35),(0,0,.20),50),((-.75,-2.7,.55),(0,0,-.02),50),5,((0,0,.3),1.)),                         # 4 clic lento
 (T[4],((.25,-2.9,.35),(0,0,.03),50),((.05,-2.5,.10),(0,0,.0),50),8,((0,0,.1),1.)),                                # 5 srotolato
 (T[5],((-.9,-2.7,-.75),(0,0,.02),50),((-.35,-2.35,-.45),(0,0,.02),50),5,((0,0,0),1.)),                            # 6 incastrata
 (TIP,((-1.8,-4.6,-8.6),(0,0,-9.35),50),((-1.3,-3.6,-9.0),(0,0,-9.55),50),5,((0,0,-9.4),1.3)),                     # 7 punta fuori
 (T[6],((.9,-3.1,.95),(0,0,.12),50),((.5,-2.6,.35),(0,0,-.02),50),5,((0,0,.2),1.)),                               # 8 secondo clic
 (T[7],((.05,-2.6,.15),(0,0,.05),50),((.0,-3.0,.25),(0,0,.24),50),8,((0,0,.1),1.)),                                # 9 srotolato, scatta su
 (T[8],((-1.6,-4.6,2.7),(0,0,1.55),50),((-1.2,-3.9,2.2),(0,0,1.35),50),5,((0,0,1.4),1.4)),                         # 10 il pulsante
 (WHE,((-.9,-2.7,.85),(0,0,.16),50),((-.6,-2.4,.6),(0,0,.12),50),5,((0,0,.2),1.)),                                # 11 la rotella
 (T[9],((-1.6,-4.4,.3),(0,0,-.95),50),((-1.5,-4.2,-7.0),(0,0,-7.95),50),5,((0,0,-1),1.4)),                         # 12 gira anche il refill
 (T[10],((-1.5,-3.0,2.5),(-.38,0,.42),50),((-.15,-2.9,2.35),(.66,0,.42),50),5,((0,0,1.2),1.7)),                       # 13 scrive
 (T[11],((-4.6,-16.,2.6),(-.9,0,-4.2),50),((-3.2,-13.8,1.8),(-.8,0,-4.0),50),9,((-.8,0,-3),4.6)),                    # 14 penna intera
 (FIN,((-1.7,-2.2,-2.3),(0,0,-.62),50),((.55,-1.75,-2.75),(0,0,-.60),50),6,((0,0,-.8),1.15))]                     # 15 come una gomma
TC=[s[0] for s in SH];quale=lambda t:max(k for k,s in enumerate(SH) if s[0]<=t+1e-6)
PIA=(5,9);SCR=13
def posa(f):
    t=max(0,f/FPS);i=quale(t);t0,a,b,fs,(lc,lk)=SH[i];t1=SH[i+1][0] if i+1<len(SH) else DUR;u=min(1,(t-t0)/(t1-t0));q=t-t0;u=.75*u+.25*(1-(1-u)**2.2)
    if i==2: u=ease(t,t0-.5,t1-.5)
    if i==12: u=ease(t,t0+.35,t1+.25)
    if i==15: u=ease(t,t0-.3,DUR+.6)
    P,M=[np.array(a[k],float)*(1-u)+np.array(b[k],float)*u for k in (0,1)];fo=a[2]
    zp,z,g=stato(f);piano=i in PIA
    for gr in ('mec','fusto','refill'): vis(gr,not piano)
    vis('tappo',not piano);vis('mpun',not piano);vis('clip',i in (0,1,14));vis('piano',piano);vis('carta',i==SCR);vis('traccia',i==SCR);vis('segni',i>=12)
    PUL.location=(0,0,zp);ROT.location=(0,0,z);ROT.rotation_euler=(0,0,rad(g));REF.location=(0,0,z);REF.rotation_euler=(0,0,rad(g-(147. if i==SCR else 0)) if i>=12 else 0)
    MS.scale=(1,1,zp+1.58-1.19);MP.scale=(1,1,z-8.31+9.13)
    # da pieno a raggi X
    x=0. if i<2 else ease(t,t0+.05,t0+.75) if i==2 else 1.
    val(XI,x);val(XA,x);val(XN,.93*ease(t,t0+.1,t0+.7) if i==2 else .93*(1-ease(t,w(3,'past')-.35,w(3,'past')+.1)) if i==4 else .8 if i in (12,15) else 0.)
    # accensioni
    cr=cp=cm=cn=0;cb=0
    if i==2: cr=.9*ease(t,w(2,'wheel')-.1,w(2,'wheel')+.15)
    elif i==3: cm=.9*ease(t,t0,t0+.25)
    elif i==4: cp=.8*(1-ease(t,w(3,'past'),w(3,'past')+.3));cr=.9;cn=.6*ease(t,w(3,'ribs')-.1,w(3,'ribs')+.1)
    elif i in (5,8,9): cr=.9;cp=.45;cn=.15
    elif i==6: cr=.9;cn=.7*ease(t,w(5,'ribs')-.1,w(5,'ribs')+.1)
    elif i==7: cb=.8
    elif i==10: cp=.9
    elif i==11: cr=.95
    elif i==12: cr=.9
    elif i==14: cr=.9
    elif i==15: cr=.9
    for o in (ROo,ROb,RO2): colo(o,cr)
    for o in (PUo,PU2): colo(o,0,cp)
    colo(CAP,.85*min(1,premi(t)/.5) if i in (0,14) else 0,.8 if i==10 else 0);colo(GR['mec'][4],0,cp if i!=4 else .4*cp)
    for o in (NER,NE2): colo(o,0,0)
    colo(MP,0,cm);colo(MS,0,0);colo(SFo,cb)
    for o in (NER,NE2): o.color=(0,cn*.55,0,1)
    PEN.location=(0,0,0);PEN.rotation_euler=(0,0,0)
    if piano:
        # la finestra segue il dente che lavora: si parte da un dente e lo si tiene al centro
        g0=225. if i==5 else 270.;x0=RM*rad(g0-28);FR.location=(RM*rad(g),.0,z);FP.location=(0,0,zp);P=P+np.array((FLX+x0,0,0));M=M+np.array((FLX+x0,0,0));LC=(FLX+x0,0,0)
        LC=(LC[0]+lc[0],lc[1],lc[2])
    elif i==SCR:
        x_,y_=traccia(t);al=ease(t,LIFT-.10,LIFT+.05)-ease(t,LIFT+.40,LIFT+.55)
        R_=Matrix.Rotation(rad(24),4,'Y')@Matrix.Rotation(rad(-20),4,'X');PEN.rotation_euler=R_.to_euler();c=R_@Vector((0,0,ZT+HF))
        PEN.location=(CAX+x_-c.x,y_-c.y,.006-c.z+.35*al);co=TCO.copy();n=max(2,min(len(PT),int((min(t,LIFT-.08)-TS+1.2)*150)));
        n2=max(0,int((t-TS+1.2)*150));n3=int((LIFT+.50-TS+1.2)*150)
        # due tratti: il secondo parte quando la punta torna giu; i punti non ancora scritti stanno sull'ultimo scritto
        co[2*n:2*n3]=co[2*n-1];k3=max(n3,min(len(PT)-1,n2));
        if t<LIFT+.50: co[2*n:]=co[2*n-1]
        else: co[2*n3-2:2*n3]=co[2*n3];co[2*k3+2:]=co[2*k3+1]
        TRA.data.vertices.foreach_set('co',co.ravel());TRA.data.update();P=P+np.array((CAX,0,0));M=M+np.array((CAX,0,0));LC=(CAX+lc[0],lc[1],lc[2])
    else: LC=lc
    if i in (0,14): PEN.rotation_euler=(0,rad(16),0);PEN.location=(0,0,-.03*premi(t))
    if i==12: LC=(0,0,M[2])
    guarda(CAM,P,M,fo,fs)
    LUX.location=LC;LUX.scale=(lk,)*3
    e_={0:.62,1:.62,13:.50,5:.80,9:.80,15:.8}.get(i,.72)
    for o,(p,s_,e,c) in zip(LUX.children,FAR): o.data.energy=e*e_*lk*lk;o.hide_render=i==SCR and p[2]<0
from clic import premuto as premi
def mossi(f):
    t=f/FPS;i=quale(t)
    if f<1 or any(abs(t-s)<.045 for s in TC[1:]): return []
    a,b=stato(f-.5),stato(f+.5)
    if max(abs(a[0]-b[0]),abs(a[1]-b[1]))<.02 and abs(a[2]-b[2])<1.5: return []
    return [FR,FP] if i in PIA else [PUL,ROT,REF] if i!=SCR else []
def ancore(f):
    t=f/FPS;i=quale(t);zp,z,g=stato(f);v=Vector;x0=FLX+RM*rad((225. if i==5 else 270.)-28)
    return {'rotella':v((-.30,-.33,z-.35)),'molla':v((-.12,-.12,-8.55)),'puls':v((-.25,-.22,zp+.22)),'nerv':v((.25,-.37,.75)),'Ppuls':v((x0-.05,.0,zp+.30)),'Pnerv':v((x0-.28,-.10,.62)),'Prot':v((x0+.02,-.10,z-.42)),'refill':v((-.12,-.17,-4.2))}
if __name__=='__main__': principale(globals(),NF,mossi)
