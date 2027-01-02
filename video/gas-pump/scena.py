"""Pistola della benzina. Centimetri; X verso l'impugnatura, Z in alto, camera da -Y. Fulcro della leva in x=0, valvola in x=3.5, punta del beccuccio in TIP.
 Cilindri attorno a (60,0,0), bocchettoni attorno a (120,0,0).
 python scena.py render INIZIO FINE CARTELLA [larghezza campioni] | lista f1,f2 CARTELLA larghezza campioni | ancore file.json"""
import sys,os;_q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_q,os.path.join(_q,'..','..','comune')]
__import__('bpy').ops.wm.read_factory_settings(use_empty=True)
from scena_base import *
from pistola import w,T,NF,DUR,FPS,V,stato,flusso,aria,livello,FF,FA,ALZ,CAD,XS,XM,RP,RS,S1,S2,CO,ME,LI,SL,PE,CH,SC,CM,UR,EN
rad=math.radians;N3=np.array
# ================================================================= materiali
attivo('guida',(.13,.17,.23),.35,.48,.5);attivo('stant',(.60,.63,.67),.35,.40,.6);attivo('sfere',(.80,.82,.85),1,.10,.8);attivo('perno',(.78,.60,.34),1,.22,.7);attivo('gomma',(.035,.037,.042),0,.55,.6);attivo('valv',(.78,.58,.30),1,.25,.6);attivo('molla',(.62,.65,.70),1,.24,.7);attivo('leva',(.50,.52,.55),1,.30,.6);attivo('sede',(.50,.54,.60),1,.28,.7)
nuovo_mat('corpo',(.46,.48,.51),.55,.40,.25);nuovo_mat('plast',(.035,.05,.075),0,.38,.4);nuovo_mat('beccoM',(.62,.64,.67),1,.24);nuovo_mat('lamiera',(.035,.075,.13),.2,.5);nuovo_mat('nerog',(.02,.021,.024),0,.6);MAT['lamiera'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12
nuovo_mat('becB',(.60,.62,.65),.55,.36);nuovo_mat('colB',(.70,.69,.65),0,.35,.4);nuovo_mat('colD',(.03,.20,.10),0,.35,.4);attivo('piastra',(.50,.54,.60),1,.28,.7);attivo('collo',(.26,.30,.36),.35,.45,.5);attivo('pist',(.62,.64,.67),1,.30,.6);attivo('cili',(.34,.38,.44),.9,.36,.5);nuovo_mat('ceram',(.80,.79,.76),0,.25,.6)
XC=raggi(MAT['corpo'],0.,BLU,.34);XP=raggi(MAT['plast'],0.,BLU,.20);XB=raggi(MAT['beccoM'],0.,BLU,.42);XL=raggi(MAT['lamiera'],0.,BLU,.12)
m_=nuovo_mat('tubA',(.1,.3,.5),0,.3);raggi(m_,1.,(.10,.55,1.),.75)
def liquido(n,c,k,mix):
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();q=t.nodes.new;o=q('ShaderNodeOutputMaterial');e=q('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=k;tr=q('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(1,.80,.45,1);x=q('ShaderNodeMixShader');x.inputs[0].default_value=mix;L=t.links.new;L(tr.outputs[0],x.inputs[1]);L(e.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);MAT[n]=m
liquido('liq',(1.,.36,.02),.50,.34);liquido('pelo',(1.,.50,.08),.95,.55)
nuovo_mat('benz',(1.,.40,.03),0,.16,.8,emit=.42)
luce('ariaM',(.10,.60,1.),1.7);luce('anello',(.05,.60,1.),2.2);luce('scint',(.75,.88,1.),9.)
nuovo_mat('collX',(.3,.3,.3),0,.3);raggi(MAT['collX'],1.,BLU,.40)
def fiamma_mat(n,c,k):
    """sfera incandescente coi bordi morbidi"""
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;q=t.nodes;q.clear();o=q.new('ShaderNodeOutputMaterial');e=q.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=k;tr=q.new('ShaderNodeBsdfTransparent');l=q.new('ShaderNodeLayerWeight');l.inputs[0].default_value=.5;u=q.new('ShaderNodeMath');u.operation='SUBTRACT';u.inputs[0].default_value=1;p=q.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=1.6;oi=q.new('ShaderNodeObjectInfo');s=q.new('ShaderNodeSeparateColor');mu=q.new('ShaderNodeMath');mu.operation='MULTIPLY';x=q.new('ShaderNodeMixShader')
    L=t.links.new;L(l.outputs['Facing'],u.inputs[1]);L(u.outputs[0],p.inputs[0]);L(oi.outputs['Color'],s.inputs[0]);L(p.outputs[0],mu.inputs[0]);L(s.outputs[0],mu.inputs[1]);L(mu.outputs[0],x.inputs[0]);L(tr.outputs[0],x.inputs[1]);L(e.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);MAT[n]=m
fiamma_mat('fiam',(1.,.32,.04),3.2);fiamma_mat('fiam2',(1.,.72,.30),5.);fiamma_mat('gasB',(.15,.50,1.),.55);fiamma_mat('gasC',(1.,.28,.04),.9)
# ================================================================= forme
_bool=bool_
def bool_(a,b,pul=0):
    m=_bool(a,b);m.materials.clear();return m
def mezzo(P,a0=0.,a1=180.,n=None,wb=.012):
    """profilo chiuso (z,r) girato attorno a Z fra due angoli: 0-180 = meta' posteriore, col taglio verso la camera"""
    n=n or max(8,int((a1-a0)/5)+1);k=len(P);v=[];f=[]
    for a in np.linspace(rad(a0),rad(a1),n): v+=[(r*cos(a),r*sin(a),z) for z,r in P]
    for i in range(n-1):
        for j in range(k): q=(j+1)%k;f.append((i*k+j,i*k+q,(i+1)*k+q,(i+1)*k+j))
    f+=[tuple(range(k)),tuple((n-1)*k+j for j in range(k))];return smussa(mesh(v,f),wb,2,38)
def giro(P,n=64): return tf(tornio(P,n),XaZ)
def giroc(P,n=64): return tf(tornio(P,n,True),XaZ)
def curva(P,m=24):
    P=[Vector(p) for p in P];Q_=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];C=[]
    for i in range(len(P)-1):
        a,b,c,d=Q_[i:i+4]
        for k in range(m+(i==len(P)-2)): t=k/m;C.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return C
def sfera(r,n=40): return giro([(r*cos(a),max(1e-5,r*sin(a))) for a in np.linspace(pi,0,n//2+1)],n)
def sezioni(L,e=2.6,n=72):
    """superficie lungo X da (x, cz, ry, rz) con sezione a superellisse"""
    L=N3(L,float);x=np.linspace(0,1,len(L));X=np.linspace(0,1,(len(L)-1)*8+1);from scipy.interpolate import PchipInterpolator as PI;S_=np.stack([PI(x,L[:,j])(X) for j in range(4)],1);R=[]
    for q in S_: R.append([(q[0],q[2]*np.sign(cos(a))*abs(cos(a))**(2/e),q[1]+q[3]*np.sign(sin(a))*abs(sin(a))**(2/e)) for a in np.linspace(0,2*pi,n,endpoint=False)])
    return anelli(R)
# ================================================================= pistola
NOZ=vuoto('NOZ')
BEC=[(-1.6,0,-.9),(-3.0,0,-.9),(-5.0,0,-1.0),(-7.1,0,-1.75),(-8.9,0,-3.25),(-10.4,0,-4.85),(-12.0,0,-6.57)];CB=curva(BEC)
TIP=CB[-1].copy();dT=(CB[-1]-CB[-8]).normalized();SU=-dT;DX=Vector((0,1,0)).cross(SU).normalized()     # base della punta: destra, avanti, su
tp=lambda a,b,c:TIP+DX*a+Vector((0,1,0))*b+SU*c
BT=Matrix(((DX.x,0,SU.x,0),(DX.y,1,SU.y,0),(DX.z,0,SU.z,0),(0,0,0,1)));FO_=1.35      # quota del foro sopra la punta
def tubo_(C,r,ri=None,n=64):
    u=Vector((0,1,0));L=[];K=len(C)
    def an(r,i):
        t=(C[min(i+1,K-1)]-C[max(i-1,0)]).normalized();v=t.cross(u).normalized();return [C[i]+(u*cos(2*pi*j/n)+v*sin(2*pi*j/n))*r for j in range(n)]
    L=[an(r,i) for i in range(K)]
    return anelli(L) if ri is None else anelli(L+[an(ri,i) for i in range(K-1,-1,-1)],True)
obj('becco',tubo_(CB,1.03,.90),'beccoM','guscio',NOZ,liscio=35)
# molla di tenuta alla radice del beccuccio
obj('bmol',tubo([ (CB[int(20+k*.33)]+Vector((0,1,0))*1.13*cos(k*.7)+((CB[int(20+k*.33)+1]-CB[int(20+k*.33)]).normalized().cross(Vector((0,1,0))))*1.13*sin(k*.7)) for k in range(150)],.075,8,2),'beccoM','guscio',NOZ,liscio=60)
obj('corpo',sezioni([(-2.55,-.9,1.12,1.12),(-2.35,-.9,1.32,1.32),(-1.5,-.75,1.45,1.5),(0,-.55,1.5,1.62),(1.8,-.35,1.5,1.7),(3.5,-.15,1.62,1.95),(5.1,-.05,1.5,1.7),(6.6,-.35,1.22,1.25),(9,-1.05,1.1,1.1),(12,-2.0,1.08,1.08),(14.6,-2.85,1.2,1.2),(15.4,-3.1,1.25,1.25),(15.5,-3.14,1.05,1.05)]),'corpo','guscio',NOZ,liscio=45)
obj('camera_',tf(giro([(.6,1.35),(1.0,1.62),(1.55,1.66),(1.60,1.58),(1.66,1.66),(2.15,1.60),(2.42,1.30),(2.5,.9),(2.5,1e-4)]),Tr()),'corpo','guscio',NOZ,liscio=35)
obj('tappoV',tf(giro([(1.2,1.25),(2.2,1.22),(2.3,1.12),(2.85,1.05),(3.0,.90),(3.02,1e-4)]),Tr(XS,0,0)),'corpo','guscio',NOZ,liscio=35)
obj('tuboG',tubo([(15.3,0,-3.1),(17.5,0,-3.8),(21,0,-5.4),(25,0,-9),(28,0,-15)],1.15,40,12),'nerog','guscio',NOZ,liscio=60)
def nastro(P,la,sp,n=14):
    """barra a sezione ovale lungo una curva nel piano XZ"""
    C=curva(P,n);K=len(C);L=[]
    for i in range(K):
        t=(C[min(i+1,K-1)]-C[max(i-1,0)]).normalized();v=Vector((0,1,0)).cross(t);L.append([C[i]+Vector((0,1,0))*(la*np.sign(cos(a))*abs(cos(a))**.6)+v*(sp*np.sign(sin(a))*abs(sin(a))**.6) for a in np.linspace(0,2*pi,28,endpoint=False)])
    return anelli(L)
obj('guardia',nastro([(-1.7,0,-1.9),(-1.9,0,-3.6),(-1.2,0,-5.4),(1.2,0,-6.7),(5,0,-7.5),(9,0,-7.9),(12.2,0,-7.5),(13.8,0,-5.9),(14.3,0,-3.6)],.95,.26),'plast','guscio',NOZ,liscio=50)
# leva: fulcro nell'origine dell'oggetto, a riposo
ZF=-3.15;LEV=vuoto('LEV',NOZ,(0,0,ZF));LEo=obj('leva',nastro([(-.35,0,0),(1.2,0,.02),(2.6,0,.18),(3.5,0,.20),(4.6,0,-.05),(6.5,0,-1.0),(8.6,0,-1.85),(10.8,0,-2.3),(12.6,0,-2.35)],.62,.17),'leva','mec',LEV,liscio=50)
# guida fissa e stantuffo in sezione
GUo=obj('guida',mezzo([(-2.15,.62),(-2.15,1.0),(.95,1.0),(.95,.84),(-.08,.84),(-.30,.62)]),'guida','mec',NOZ,liscio=35)
obj('guidaf',mezzo([(-2.45,.62),(-2.45,1.22),(-2.15,1.22),(-2.15,.62)],0,360),'guida','mec',NOZ,liscio=35)
ZS0=-.30+.211;STA=vuoto('STA',NOZ)
# stantuffo: mezza canna, aperta in corrispondenza delle sfere
def stantuffo():
    c=mezzo([(-3.05,.34),(-3.05,.60),(.55,.60),(.55,.34),(-1.9,.34),(-1.9,.30)],0,180);return bool_(c,[tf(cil(RS+.025,-1,1,32),Tr(0,0,ZS0)),tf(cil(RS+.025,0,1,32),Matrix.Rotation(rad(90),4,'Z'),Tr(0,0,ZS0))],pul=1)
STo=obj('stant',stantuffo(),'stant','mec',STA,liscio=35);obj('stantp',unisci([mezzo([(-3.35,1e-3),(-3.35,.34),(-2.4,.34),(-2.4,1e-3)],0,360)]),'stant','mec',STA,liscio=35);obj('spina',tf(cil(.16,-.80,.80,32),Matrix.Rotation(rad(90),4,'Z'),Tr(0,0,-3.15)),'sede','mec',STA,liscio=35)
SFE=[];
for k,a in enumerate((0,180,90)): SFE.append((obj('sf',sfera(RS),'sfere','mec',NOZ,liscio=80),rad(a)))
PER=vuoto('PER',NOZ);ZB=ZS0-.07
PEo=obj('perno',giro([(-1.35,1e-4),(-1.35,.07),(-1.30,.12),(ZB-.30,.12),(ZB,RP),(1.22,RP),(1.22,.52),(1.30,.55),(1.36,.52),(1.36,1e-4)]),'perno','mec',PER,liscio=30)
# membrana di gomma: profilo ricalcolato a ogni fotogramma
RM=1.55;_nr,_na=44,72
def membr(h):
    r=np.linspace(.0,RM,_nr);u=np.clip((r-.5)/(RM-.5-.12),0,1);z=1.33+h*(1-u*u*(3-2*u))+.085*np.sin(np.clip((r-.62)/(.78),0,1)*2*pi)*(1-.6*h/.45)
    a=np.linspace(0,pi,_na);A=[];
    for s_ in (.045,-.045): A.append(np.stack([np.outer(r,np.cos(a)),np.outer(r,np.sin(a)),np.outer(z+s_,np.ones(_na))],-1).reshape(-1,3))
    return np.concatenate(A)
def _mf():
    f=[];o=_nr*_na
    for i in range(_nr-1):
        for j in range(_na-1): p=i*_na+j;f+=[(p,p+_na,p+_na+1,p+1),(o+p,o+p+1,o+p+_na+1,o+p+_na)]
        for j in (0,_na-1): p=i*_na+j;f.append((p,o+p,o+p+_na,p+_na))
    m=D.meshes.new('mem');m.from_pydata(membr(0).tolist(),[],f);m.update();b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(m);b.free();return m
MEo=obj('membrana',_mf(),'gomma','mec',NOZ,liscio=40)
obj('anelloM',mezzo([(1.12,1.38),(1.12,1.60),(1.55,1.60),(1.55,1.38),(1.40,1.38),(1.40,1.50),(1.26,1.50),(1.26,1.38)]),'guida','mec',NOZ,liscio=35)
MMo=obj('mollaM',tf(molla(.40,.035,5,1.,10),XaZ),'molla','mec',NOZ,(0,0,1.4),liscio=60)
# valvola principale
SEo=obj('sedeV',mezzo([(-.42,.84),(-.42,1.50),(-.02,1.50),(-.02,1.02),(-.16,.84)]),'sede','mec',NOZ,(XS,0,0),liscio=35)
VAL=vuoto('VAL',NOZ,(XS,0,0))
VAo=obj('valv',unisci([giro([(-2.92,1e-4),(-2.95,.10),(-2.90,.15),(-.55,.15),(-.42,.30),(-.14,.80),(-.02,1.0),(.06,1.06),(.22,1.06),(.28,1.0),(.28,.32),(.9,.30),(.92,1e-4)])]),'valv','mec',VAL,liscio=30);obj('guarn',giroc([(-.03,.93),(-.03,1.03),(.05,1.09),(.10,1.09),(.10,.93)]),'nerog','mec',VAL,liscio=35)
VMo=obj('mollaV',tf(molla(.62,.075,5,1.,10),XaZ),'molla','mec',NOZ,(XS,0,.28),liscio=60)
# ================================================================= aria: foro vicino alla punta, tubicino, camera, strettoia della valvola
FOR=tp(0,-.97,FO_)
def sulb(i,y,k=0.): return CB[i]+Vector((0,y,0))
TA=[tp(0,-.72,FO_),tp(0,-.60,FO_+.5)]+[sulb(i,-.58) for i in range(len(CB)-26,10,-14)]+[Vector((-2.2,-.75,-.75)),Vector((-1.75,-1.05,.1)),Vector((-1.45,-.95,1.1)),Vector((-1.15,-.55,1.85))]
TB=[Vector((1.15,-.5,1.85)),Vector((1.55,-.8,1.5)),Vector((1.95,-1.0,.7)),Vector((2.25,-.95,.0)),Vector((2.62,-.55,-.10))]
CA=curva([tuple(p) for p in TA],12);CBb=curva([tuple(p) for p in TB],12)
obj('tubA1',tubo_(CA,.17,None,20),'tubA','tubi',NOZ,liscio=60);obj('tubA2',tubo_(CBb,.15,None,20),'tubA','tubi',NOZ,liscio=60)
_Rf=Matrix(((DX.x,SU.x,0,0),(0,0,-1,0),(DX.z,SU.z,0,0),(0,0,0,1)))
ANE=obj('foro',tf(tf(tornio([(0,.20),(.03,.30),(.06,.30),(.06,.20)],48,True),XaZ),_Rf,Tr(*(tp(0,-1.03,FO_)))),'anello','foro',NOZ,liscio=40);obj('foroN',tf(tf(tornio([(.0,1e-4),(.0,.2),(.035,.2),(.035,1e-4)],32),XaZ),_Rf,Tr(*(tp(0,-1.02,FO_)))),'nerog','foro0',NOZ,liscio=40)
# ================================================================= gocce di carburante e bolle d'aria in moto lungo percorsi
rg=np.random.default_rng(5)
_b=bmesh.new();bmesh.ops.create_icosphere(_b,subdivisions=2,radius=1);IV=N3([v.co[:] for v in _b.verts]);IF=N3([[v.index for v in f.verts] for f in _b.faces]);_b.free()
class Flusso:
    """C: lista di percorsi (punti, raggio relativo della sezione); le gocce accelerano dove la sezione e' stretta"""
    def __init__(s,n,mat,gr,PP,per,r,all_):
        s.P=[];s.n=n;s.per=per;s.r=r;s.all=all_;s.ph=rg.random(n);s.k=rg.integers(0,len(PP),n);s.rr=r*(.7+.6*rg.random(n))
        for C,A_ in PP:
            C=N3([list(p) for p in C],float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];a=np.interp(d/d[-1],np.linspace(0,1,len(A_)),A_);tt=np.r_[0,np.cumsum(np.diff(d)*(a[1:]+a[:-1])/2)];s.P.append((C,tt/tt[-1]))
        m=D.meshes.new(gr);m.from_pydata(np.zeros((n*len(IV),3)).tolist(),[],(IF[None]+np.arange(n)[:,None,None]*len(IV)).reshape(-1,3).tolist());m.materials.append(MAT[mat]);m['ok']=1;m.shade_smooth();s.m=m;s.o=obj(gr,m,None,gr,NOZ,liscio=0)
    def posa(s,fase,vis_=1.,taglio=None):
        u=(s.ph+fase/s.per)%1.;X=np.zeros((s.n,3));Y=np.zeros((s.n,3))
        for k,(C,tt) in enumerate(s.P):
            q=s.k==k
            for j in range(3): X[q,j]=np.interp(u[q],tt,C[:,j]);Y[q,j]=np.interp(np.minimum(1,u[q]+.006),tt,C[:,j])
        d=Y-X;l=np.linalg.norm(d,axis=1,keepdims=True);d=d/np.maximum(l,1e-6);a=np.cross(d,np.where(np.abs(d[:,1:2])<.9,N3([[0,1,0]]),N3([[1,0,0]])));a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(d,a)
        g=s.rr*vis_*np.clip(np.minimum(u,1-u)/.015,0,1)
        if taglio is not None: g=g*(taglio(X)>0)
        al=s.all*np.clip(l[:,0]/np.median(l),.6,1.7)
        co=X[:,None]+g[:,None,None]*(IV[None,:,0:1]*a[:,None]+IV[None,:,1:2]*b[:,None]+IV[None,:,2:3]*d[:,None]*al[:,None,None]);s.m.vertices.foreach_set('co',co.ravel());s.m.update()
def perc():
    PP=[]
    for k in range(40):
        f=2*pi*k/40+.05;c,s_=cos(f),sin(f);ro=.25+.5*rg.random();fi=2*pi*rg.random();oy,oz=ro*cos(fi),ro*sin(fi);sg=1 if s_>=0 else -1;yb=sg*(1.08+.22*rg.random())
        P=[(15,oy,-2.95+oz),(11,oy,-1.7+oz),(7.5,oy,-.6+oz),(5.9,oy*1.2,.55+oz*.6),(XS+1.3*c,1.25*s_,.95),(XS+1.16*c,1.14*s_,.30),(XS+.98*c,.98*s_,.07),(XS+.80*c,.80*s_,-.22),(XS+.72*c-.2,.72*s_,-.75),(1.7,yb*.9,-1.0+oz*.5),(0,yb,-1.0+oz*.7),(-1.7,yb*.6,-.9+oz*.6)]
        for i in range(14,len(CB),8): P.append(tuple(CB[i]+Vector((0,1,0))*oy*.82+((CB[min(i+1,len(CB)-1)]-CB[i-1]).normalized().cross(Vector((0,1,0))))*oz*.82))
        P.append(tuple(tp(oz*.8,oy*.8,-3.2)));P.append(tuple(tp(oz*.9,oy*.9,-8)))
        C=curva(P,10);n=len(P);A_=[1,1,1,1,.95,.5,.34,.42,.8,1.]+[1.]*(n-10);PP.append((C,A_))
    return PP
BZ=Flusso(1500,'benz','benzina',perc(),2.3,.058,2.1)
def perca():
    PP=[]
    for k in range(10):
        a=2*pi*k/10;o=Vector((.05*cos(a),.05*sin(a),.05*cos(a+1)));ing=[tp(1.5*cos(a),-2.6+.5*sin(2*a),FO_+1.3*sin(a)),tp(.45*cos(a),-1.55,FO_+.4*sin(a)),tp(0,-1.03,FO_)]
        C=curva([tuple(p) for p in ing],8)+[p+o for p in CA]+curva([(-1.1,-.5,1.85),(-.4,-.45+.3*sin(a),2.0+.1*cos(a)),(.5,-.5+.3*sin(a),1.95),(1.15,-.5,1.85)],6)+[p+o for p in CBb];PP.append((C,[1.,.9,.8]+[.8]*8))
    return PP
AR_=Flusso(150,'ariaM','aria',perca(),3.1,.062,1.3)
# ================================================================= carrozzeria e bocchettone dell'auto, lungo l'asse della punta
AUT=vuoto('AUT',NOZ);AUT.matrix_local=Tr(*TIP)@BT
obj('collo',giroc([(-13,1.62),(-13,1.75),(4.3,1.75),(4.3,1.62)]),'collX','autoX',AUT,liscio=35)
def pannello():
    p=scatola((-60,-14,4.25),(70,90,4.45),.05,3);return bool_(p,[giro([(3,1.9),(6,1.9)])],pul=1)
obj('pannello',pannello(),'lamiera','auto',AUT,liscio=35);obj('bordo',giroc([(4.1,1.62),(4.1,1.92),(4.55,1.98),(4.62,1.90),(4.62,1.62)]),'nerog','auto',AUT,liscio=35)
LIV=vuoto('LIV',AUT);LIo=obj('liquido',giro([(0,1.60),(1,1.60)],64),'liq','liqu',LIV,liscio=35);LPo=obj('pelo',giro([(.985,1e-4),(.985,1.58),(1.,1.58),(1.,1e-4)],64),'pelo','liqu',LIV,liscio=35)
# ================================================================= cilindri: benzina a sinistra, diesel a destra
CIX=60.;CIL=vuoto('CIL',None,(CIX,0,0));PIS=[];DI=1.32;FL=[];GA=[]
for k,x in enumerate((-DI,DI)):
    G_=vuoto('g',CIL,(x,0,0));obj('canna',mezzo([(-3.4,1.0),(-3.4,1.2),(1.55,1.2),(1.55,.22),(1.0,.22),(1.0,1.0)]),'cili','cil',G_,liscio=35)
    p=vuoto('p',G_);PIS.append(p);obj('pist',unisci([mezzo([(-1.35,.70),(-1.35,.97),(-.50,.97),(-.50,.93),(-.43,.93),(-.43,.97),(-.33,.97),(-.33,.93),(-.26,.93),(-.26,.97),(0,.97),(0,1e-3),(-.3,1e-3),(-.3,.70)]),tf(scatola((-.16,-.10,-3.6),(.16,.10,-.75),.03,3),Tr()),tf(cil(.24,-.6,.6,32),Tr(0,0,-.85))]),'pist','cil',p,liscio=35)
    if k==0: obj('cand',giro([(1.02,1e-4),(1.02,.05),(1.08,.19),(1.6,.19),(1.62,.30),(1.95,.30),(1.97,.2)]),'sede','cil',G_,liscio=35);obj('candc',giro([(1.97,1e-4),(1.97,.19),(2.75,.13),(2.8,1e-4)]),'ceram','cil',G_,liscio=35);obj('elett',unisci([giro([(.88,1e-4),(.88,.035),(1.04,.035),(1.04,1e-4)]),tf(scatola((-.03,-.04,.70),(.17,.04,.745),.01,2),Tr()),scatola((.12,-.04,.70),(.17,.04,1.04),.01,2)]),'sede','cil',G_,liscio=35)
    else: obj('iniet',giro([(.90,1e-4),(.90,.05),(.97,.09),(1.05,.19),(1.9,.19),(1.92,.30),(2.5,.30),(2.52,.16),(2.9,.16),(2.9,1e-4)]),'sede','cil',G_,liscio=35)
    GA.append([obj('gas',giro([(-1,1e-4),(-1,.86),(-.97,.96),(-.9,1.),(.9,1.),(.97,.96),(1,.86),(1,1e-4)]),m,'gas',G_,liscio=50) for m in ('gasB','gasC')]);FL.append([obj('fl',giro([(-1,1e-4),(-1,.80),(-.93,.94),(-.8,1.),(.8,1.),(.93,.94),(1,.80),(1,1e-4)]) if m=='fiam' else sfera(1.),m,'fiamma',G_,liscio=50) for m in ('fiam','fiam2')])
SPK=obj('spark',unisci([tubo([(0,0,.88),(.04,-.03,.84),(-.03,-.02,.80),(.03,0,.745)],.014,8,3),sfera(.045)]),'scint','scint',None);SPK.parent=PIS[0].parent
# ================================================================= beccucci a confronto: gas car (foro 1.10) e diesel (foro 1.36)
NKX=120.;NK=vuoto('NK',None,(NKX,0,0))
def collo_(rf,par):
    a=obj('pias',mezzo([(-.16,rf),(-.16,1.80),(.0,1.80),(.0,rf)]),'piastra','nk',par,liscio=35);b=obj('coll',mezzo([(-7,1.78),(-7,1.95),(2.1,1.95),(2.1,2.25),(2.3,2.25),(2.3,1.78)]),'collo','nk',par,liscio=35);return a,b
NG=vuoto('NG',NK);ND=vuoto('ND',NK);PG=collo_(1.11,NG);PD=collo_(1.37,ND)
def becc(r,mc,par,gr):
    obj('b',giroc([(0,r-.13),(0,r-.03),(.03,r),(9,r),(9,r-.13)]),'becB',gr,par,liscio=35);obj('bc',giro([(6.2,r),(6.25,r+.28),(6.5,r+.36),(11.5,r+.55),(12,r+.5),(12,1e-4)]),mc,gr,par,liscio=35);obj('bi',giro([(.25,1e-4),(.25,r-.14),(.3,r-.14),(.3,1e-4)]),'nerog',gr,par,liscio=35)
    obj('bf',tf(tf(tornio([(0,1e-4),(0,.15),(.03,.15),(.03,1e-4)],32),XaZ),Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))),Tr(0,-r+.005,1.35)),'nerog',gr,par,liscio=40)
BG=vuoto('BG',NK);BD=vuoto('BD',NK);becc(1.03,'colB',BG,'bg');becc(1.19,'colD',BD,'bd')
GET=obj('getto',giro([(-9,.72),(-4,.80),(0,.84),(0,1e-4)]),'benz','getto',BG,(0,0,.1),liscio=40)
# ================================================================= luci e camera (con inclinazione: "su" puo' essere l'asse del beccuccio)
mondo(.9)
FAR=[((-2.4,-3.0,2.2),1.5,190,(1,1,1)),((2.6,-2.4,.4),1.3,100,(.8,.89,1)),((-1.4,1.6,3.0),.9,90,(1,.95,.88)),((1.8,2.2,-.6),.9,80,(.7,.85,1))]
LUX=faretti(FAR);CAM=camera(.05);LUX.rotation_mode='QUATERNION'
def mira(P,Q_,su,fo,fs):
    P=Vector(P);Q_=Vector(Q_);z=(P-Q_).normalized();x=Vector(su).cross(z).normalized();y=z.cross(x);q=Matrix((x,y,z)).transposed().to_quaternion()
    if q.dot(CAM.rotation_quaternion)<0: q.negate()
    CAM.location=P;CAM.rotation_quaternion=q;CAM.data.lens=fo;CAM.data.dof.focus_distance=(Q_-P).length;CAM.data.dof.aperture_fstop=fs
t_=lambda a,b,c:tuple(tp(a,b,c));UT=tuple(SU);UZ=(0,0,1);UM=tuple((SU*.35+Vector((0,0,1))*.65).normalized())
NB=w(7,'so')-.06;DI_=w(9,'gas',1)-.08;PNT=w(6,'so')-.05;HO=w(2,'just')-.06
SH=[ # inizio, a (da, verso, su), b, obiettivo, diaframma, luce (centro, scala)
 (0,(t_(1,-40,20),t_(6.9,0,6.8),UT),(t_(2,-36,17.5),t_(7.0,0,7.2),UT),50,11,(t_(4,-3,10),9.)),                                    # 0 pistola intera nell'auto
 (T[1],(t_(4,-30,8),t_(.8,0,-.6),UT),(t_(1.5,-21,3),t_(.2,0,-1.2),UT),50,8,(t_(0,-2,1),6.)),                                   # 1 raggi X: il serbatoio e' pieno
 (T[2],(t_(7,-27,16),t_(4,0,7.5),UT),(t_(5,-21,12),t_(3.,0,6.0),UT),50,8,(t_(4,-2,8),6.)),                                       # 2 niente elettronica
 (HO,(t_(2.5,-11,4),t_(.3,0,1.9),UT),(t_(1.2,-6.4,2.3),t_(.1,0,1.25),UT),50,5,(t_(0,-1,1.5),2.6)),                                # 3 il forellino
 (T[3],((1.2,-9.5,3.6),(3.3,0,.35),UZ),((2.4,-6.3,1.5),(3.45,0,-.1),UZ),50,5,((3.5,-.5,.6),2.3)),                               # 4 la strettoia
 (T[4],(t_(2.0,-7.0,3.2),t_(.2,0,1.3),UT),((-2.0,-9.0,2.6),(-.5,0,.75),UZ),50,5,None),                                           # 5 dal foro alla camera
 (T[5],(t_(2.4,-11.5,3.6),t_(.1,0,-.5),UT),(t_(1.0,-8.6,2.2),t_(.0,0,.55),UT),50,6,(t_(0,-1,1),2.8)),                             # 6 il carburante copre il foro
 (T[6],((-.6,-9.0,3.4),(.3,0,.8),UZ),((-.4,-8.2,2.9),(.2,0,.75),UZ),50,5,((0,-.5,1.1),2.1)),                                    # 7 aspira ancora
 (PNT,((-.9,-7.4,2.7),(.05,0,.90),UZ),((-.5,-5.6,1.7),(.0,0,.45),UZ),50,5,((0,-.5,1.0),1.9)),                                  # 8 la membrana alza il perno
 (T[7],((.6,-4.6,.7),(0,0,-.02),UZ),((.35,-3.7,.35),(0,0,-.08),UZ),50,5,((0,-.3,.2),1.5)),                                     # 9 le sfere
 (NB,((.3,-3.6,.45),(0,0,-.08),UZ),((-.4,-4.9,.2),(.0,0,-.45),UZ),50,5,((0,-.3,.1),1.5)),                                    # 10 rientrano
 (T[8],((3.2,-18.5,-.2),(4.2,0,-2.2),UZ),((2.9,-16.5,.2),(3.6,0,-1.7),UZ),50,7,((3,-1,-1),4.6)),                               # 11 leva senza appoggio
 (w(8,'so')-.06,((2.2,-9.5,2.0),(2.6,0,-.05),UZ),((2.9,-7.4,1.4),(3.1,0,.1),UZ),50,5,((2.8,-.5,.6),2.6)),                          # 12 la molla chiude
 (T[9],((NKX-1.5,-19,3.2),(NKX,0,3.2),UZ),((NKX+1.,-17.5,2.6),(NKX,0,3.0),UZ),50,8,((NKX,-1,3),4.6)),                            # 13 due beccucci
 (DI_,((CIX-.8,-10.2,1.1),(CIX,0,-.50),UZ),((CIX+.5,-9.2,.8),(CIX,0,-.45),UZ),50,8,((CIX,-.5,0),2.9)),                          # 14 scintilla e compressione
 (T[10],((NKX-3.,-17.5,4.6),(NKX,0,1.5),UZ),((NKX-1.2,-13.5,3.2),(NKX,0,.9),UZ),50,7,((NKX,-1,2),3.8)),                          # 15 il diesel non entra
 (T[11],((NKX+3.,-17.5,4.6),(NKX,0,1.3),UZ),((NKX+.9,-13.0,2.6),(NKX,0,-.1),UZ),50,7,((NKX,-1,1.5),3.8))]                        # 16 la benzina entra nel diesel
TC=[s[0] for s in SH];quale=lambda t:max(k for k,s in enumerate(SH) if s[0]<=t+1e-6)
Q2=BT.to_quaternion()
def posa(f):
    t=max(0,f/FPS);i=quale(t);t0,a,b,fo,fs,lu=SH[i];t1=SH[i+1][0] if i+1<len(SH) else DUR;u=min(1,(t-t0)/(t1-t0));q=u;u=.8*u+.2*(1-(1-u)**2.2)
    noz=i<13
    m,p,d,al,rb=stato(t);fl=flusso(t)
    for g in ('guscio','mec','tubi','foro','foro0','benzina','aria','auto','autoX','liqu'): vis(g,noz)
    for g in ('nk','bg','bd'): vis(g,i in (13,15,16))
    for g in ('cil','gas','fiamma','scint'): vis(g,i==14)
    vis('getto',False)
    P,M=[N3(a[k])*(1-u)+N3(b[k])*u for k in (0,1)];su=N3(a[2])*(1-u)+N3(b[2])*u
    lk=lu[1] if lu else 2.5;lc=N3(lu[0]) if lu else None
    if noz:
        x=0. if i==0 else ease(t,t0-.05,t0+.6) if i==1 else 1.
        for s_ in (XC,XP,XB,XL): val(s_,x)
        vis('auto',i<2);vis('autoX',i in (1,6));vis('liqu',i in (1,6));vis('mec',i not in (1,3,6) or True);vis('tubi',i>=2);vis('foro0',i in (0,1,2));vis('foro',i>=3)
        vis('benzina',i in (2,3,4,5,6,11,12) and fl>0);vis('aria',i>=3 and i<7 and aria(t)>0 or i==7)
        if i==0: vis('mec',False);[setattr(o,'hide_render',False) for o in (LEo,)]
        # leva: il punto della mano resta dov'e', il fulcro scende con lo stantuffo
        zm=m*ALZ*XM/XS;an=math.atan2(zm+d,XM);LEV.location=(0,0,ZF-d);LEV.rotation_euler=(0,-an,0);STA.location=(0,0,-d);VAL.location=(XS,0,al)
        VMo.location=(XS,0,.30+al);VMo.scale=(1,1,2.80-.30-al);h=.45*p;PER.location=(0,0,h);MEo.data.vertices.foreach_set('co',membr(h).ravel());MEo.data.update();MMo.location=(0,0,1.37+h);MMo.scale=(1,1,2.38-1.37-h)
        for o,k in SFE: o.location=(rb*cos(k),rb*sin(k),ZS0-d)
        # carburante e aria
        k_=min(len(FF)-1,int(f));u_=f-int(f);ph=FF[k_]+(FF[min(k_+1,len(FF)-1)]-FF[k_])*u_;pa=FA[k_]+(FA[min(k_+1,len(FA)-1)]-FA[k_])*u_
        lv=livello(t)
        if not D.objects['benzina'].hide_render:
            tg=None
            if i==6: tg=lambda X:(X-N3(TIP))@N3(SU)-min(lv+FO_,-.02)
            BZ.posa(ph,min(1,fl*3),tg)
        if not D.objects['aria'].hide_render: AR_.posa(pa,1. if i<7 else 1-ease(t,t0,t0+.4))
        zl=lv+FO_;LIV.location=(0,0,-13);LIV.scale=(1,1,max(.01,zl+13))
        # accensioni
        cs=cp=cm=cv=cb=cl=cst=cg=0.;csp=0.
        if i==4: cg=.0;cv=.55*ease(t,w(3,'narrow')-.1,w(3,'narrow')+.15);cse=.9*ease(t,w(3,'narrow')-.1,w(3,'narrow')+.15)
        else: cse=0.
        if i==7: cm=.55
        if i==8: cm=.55+.3*ease(t,ME,ME+.3);cp=.9*ease(t,w(6,'lifts')-.1,w(6,'lifts')+.2)
        if i in (9,10): cp=.75 if i==9 else .25;cs=.9*ease(t,w(7,'balls')-.15,w(7,'balls')+.1)
        if i==10: cst=.45*ease(t,PE-.05,PE+.2)
        if i==11: cl=.35;cst=.9
        if i==12: csp=.95;cv=.85*ease(t,CH-.05,CH+.1);cst=.3
        for o in GR['mec']:
            if o.name.startswith('stant'): colo(o,cst)
        colo(MEo,0,cm);colo(PEo,cp);colo(VAo,cv if i==12 else 0,cv if i==4 else 0);colo(SEo,0,cse);colo(VMo,0,csp);colo(LEo,cl)
        for o,_ in SFE: colo(o,cs)
        if i==5:    # dal foro, lungo il tubicino, fino alla camera della membrana
            e=ease(t,t0+.45,t1+.15);L_=CA;j=e*(len(L_)-1);c=L_[int(j)].lerp(L_[min(len(L_)-1,int(j)+1)],j-int(j));su_=SU.lerp(Vector((0,0,1)),ease(e,.35,.85)).normalized();r_=su_.cross(Vector((0,-1,0)))
            di=6.6+1.8*sin(pi*e);M=N3(c)+N3((0,.5,0));P=M+N3((0,-di,0))+N3(su_)*1.5+N3(Vector((0,1,0)).cross(su_))*.9;su=N3(su_);lc=M+N3((0,-.5,0));lk=2.6
    elif i==14:
        # benzina: la miscela aspetta la scintilla; diesel: basta comprimere
        zt=.42;zb=-1.5
        za=zb+(zt-.14-zb)*ease(t,DI_-.5,SC-.02);za=za-(za-(-1.35))*ease(t,SC+.06,SC+.75)
        zd=zb+(zt-zb)*ease(t,w(9,'diesel',1)-.05,CM);zd=zd-(zd-(-1.35))*ease(t,CM+.05,CM+.6)
        for pz,z in zip(PIS,(za,zd)): pz.location=(0,0,z)
        for k,(z,ts) in enumerate(((za,SC),(zd,CM))):
            hz=(1.0-z)/2;cz=(1.0+z)/2;acc=ease(t,ts,ts+.10);co=1-(z-zb)/(zt-zb)
            for o,c_ in zip(GA[k],(( .55+.3*(1-co))*(1-acc)*(1 if k==0 else max(0,co)),0 if k==0 else (1-co)**2*(1-acc)*1.0)): o.location=(0,.15,cz);q_=.985 if o is GA[k][0] else .965;o.scale=(.965*q_,.73*q_,max(.05,hz*q_));colo(o,c_)
            for o,g_,n_ in zip(FL[k],(1.,.55),(1.,.9)): e=acc;o.location=(0,.10,cz+.02);o.scale=(max(.01,.95*g_*(.3+.7*e)),.70*g_,max(.01,hz*.985*g_*(.45+.55*e)));colo(o,(1-.55*ease(t,ts+.3,ts+1.))*acc*n_)
        SPK.hide_render=not(SC-.06<=t<SC+.22 and int(f*2)%3<2)
    else:
        for g,o_ in (('NG',NG),('ND',ND)): pass
        sh=lambda o,x,z: setattr(o,'location',(x,0,z))
        for o in PG: o.hide_render=i!=15
        for o in PD: o.hide_render=i!=16
        vis('bg',i in (13,16));vis('bd',i in (13,15))
        if i==13: sh(BG,-1.75,.2);sh(BD,1.75,.2)
        if i==15:
            z=4.6-4.6*sc_(t,T[10]+.1,w(10,'wider'));z+=.22*abs(sin(pi*(t-w(10,'wider'))/.28))*math.exp(-(t-w(10,'wider'))*5) if t>w(10,'wider') else 0
            k=ease(t,UR-.18,UR-.02)-ease(t,UR-.02,UR+.05) if t>w(10,'wider') else 0;z+=.9*k;sh(BD,0,z)
            e=ease(t,w(10,'wider')-.03,w(10,'wider')+.06);colo(PG[0],.9*e)
        if i==16: sh(BG,0,4.6-8.3*ease(t,T[11]+.15,w(11,'into')+.35));colo(PD[0],0,.75*ease(t,w(11,'slides'),w(11,'slides')+.3));e=ease(t,w(11,'mistake')-.1,w(11,'mistake')+.45);vis('getto',e>0);GET.scale=(1,1,max(.001,e))
    mira(P,M,su,fo,fs);LUX.location=lc;LUX.scale=(lk,)*3;LUX.rotation_quaternion=Q2 if (noz and a[2]==UT and i!=5) else (1,0,0,0)
    e_={0:.85,13:.62,14:.55,15:.62,16:.62}.get(i,.72)
    for o,(p_,s_,en,c) in zip(LUX.children,FAR): o.data.energy=en*e_*lk*lk
def sc_(t,a,b): x=max(0,min(1,(t-a)/(b-a)));return x*x
def mossi(f):
    t=f/FPS;i=quale(t)
    if f<1 or any(abs(t-s)<.045 for s in TC[1:]): return []
    a,b=stato(t-.5/FPS),stato(t+.5/FPS)
    if i<13: return [LEV,STA,VAL] if max(abs(a[2]-b[2]),abs(a[3]-b[3]))>.03 else []
    if i==15: return [BD] if t<w(10,'wider')-.05 else []
    return []
def ancore(f):
    t=f/FPS;i=quale(t);m,p,d,al,rb=stato(t);v=Vector
    return {'foro':tp(0,-1.05,FO_),'strett':v((XS-.95,-.1,.05)),'tubo':CA[-12],'membr':v((.95,-.05,1.35+.1*p)),'perno':v((.0,-.3,.75+.45*p)),'sfera':v((-rb,-RS*.8,ZS0-d)),'molla':v((XS+.45,-.5,1.5)),'leva':v((7.5,-.5,ZF-1.5+m*.8)),'valv':v((XS-.5,-.9,al+.15)),
            'bG':v((NKX-2.3,-1.,3.5)),'bD':v((NKX+2.3,-1.,3.5)),'dF':v((NKX-1.0,-.5,max(.5,BD.location.z+.6))),'gF':v((NKX-.9,-.5,2.6)),'cand':v((CIX-DI,-.2,1.5)),'iniet':v((CIX+DI,-.2,1.5))}
if __name__=='__main__': principale(globals(),NF,mossi)
