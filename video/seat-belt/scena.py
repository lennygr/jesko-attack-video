"""Cintura di sicurezza. Arrotolatore in decimetri attorno all'origine (asse bobina X); auto in metri attorno a (60,0,0), fronte verso -Y.
 python scena.py render INIZIO FINE CARTELLA [larghezza campioni] | lista f1,f2 CARTELLA larghezza campioni | ancore file.json"""
import sys,os;_q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_q,os.path.join(_q,'..','..','comune')]
__import__('bpy').ops.wm.read_factory_settings(use_empty=True)
from scena_base import *
from mathutils.bvhtree import BVHTree
import random
FPS=30;V=Voce(_q);T=[V.t(i) for i in range(len(V.V))];w=V.p;NF=int(round((V.V[-1]['t1']+.9)*FPS/60))*60;DUR=NF/FPS
CX=60.
# ================================================================= materiali
attivo('acciaio',(.58,.60,.63),1,.24);attivo('ruotad',(.55,.58,.62),1,.28);attivo('peso',(.80,.56,.26),1,.26);attivo('sfera',(.80,.82,.85),1,.07);attivo('leva',(.46,.49,.53),1,.30);attivo('barra',(.66,.68,.71),1,.22,.5)
nuovo_mat('piastra',(.20,.22,.25),.85,.40);nuovo_mat('bobina',(.13,.14,.16),0,.42,.3);attivo('denti',(.16,.17,.19),.9,.4);nuovo_mat('ghisaS',(.10,.11,.125),.7,.45);nuovo_mat('plast',(.05,.055,.065),0,.45,.3)
nuovo_mat('manichino',(.62,.60,.57),0,.5,.15);nuovo_mat('sedile',(.075,.082,.095),0,.62);nuovo_mat('gomma',(.018,.018,.02),0,.6);nuovo_mat('asfalto',(.030,.033,.039),0,.55);nuovo_mat('cabP',(.45,.47,.50),.9,.35)
raggiX('carX','cabP',1.,BLU,.42);raggiX('vetro','cabP',1.,BLU,.55);luce('riga',(.65,.80,1),.9);luce('lampo',(1,.72,.35),18);EG=luce('gas',(1,.33,.05),6.)
# cintura: trama e tacche che scorrono
attivo('cintura',(.30,.33,.37),0,.62,.42);OFFS=None
def _cint():
    global OFFS
    m=MAT['cintura'];t=m.node_tree;n=t.nodes;L=t.links.new;b=n['Principled BSDF'];pr=[q for q in n if q.type=='MIX'][0]
    uv=n.new('ShaderNodeUVMap');sp=n.new('ShaderNodeSeparateXYZ');L(uv.outputs[0],sp.inputs[0]);v=n.new('ShaderNodeValue');OFFS=v.outputs[0]
    def mt(op,a,b_=None):
        q=n.new('ShaderNodeMath');q.operation=op
        for i,x in enumerate((a,b_)):
            if x is None: continue
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: L(x,q.inputs[i])
        return q.outputs[0]
    u=mt('SUBTRACT',sp.outputs[0],v.outputs[0]);fr=mt('FRACT',mt('DIVIDE',u,.6));ta=mt('MULTIPLY',mt('LESS_THAN',fr,.07),.85)
    ri=mt('MULTIPLY',mt('ADD',mt('SINE',mt('MULTIPLY',sp.outputs[1],88.)),1.),.5);tr=mt('MULTIPLY',mt('ADD',mt('SINE',mt('MULTIPLY',mt('ADD',u,mt('MULTIPLY',mt('ABSOLUTE',mt('SUBTRACT',mt('FRACT',mt('MULTIPLY',sp.outputs[1],7.)),.5)),.05)),260.)),1.),.5)
    x=n.new('ShaderNodeMix');x.data_type='RGBA';x.inputs['A'].default_value=(.30,.33,.37,1);x.inputs['B'].default_value=(.85,.88,.92,1);L(ta,x.inputs['Factor'])
    y=n.new('ShaderNodeMix');y.data_type='RGBA';y.blend_type='MULTIPLY';y.inputs['B'].default_value=(.45,.45,.47,1);L(x.outputs['Result'],y.inputs['A']);L(mt('MULTIPLY',mt('ADD',ri,tr),.5),y.inputs['Factor']);L(y.outputs['Result'],pr.inputs['A'])
_cint()
# ================================================================= geometria di servizio
_obj=obj
def obj(n,me,mat,*a,**k):
    if mat and len(me.materials) and not any(me.materials): me.materials.clear()     # le booleane lasciano uno spazio vuoto
    return _obj(n,me,mat,*a,**k)
def sc(a,b,mat,gr,par=None,w_=.004): return obj(gr,scatola(a,b,w_,2),mat,gr,par)
class Nastro:
    """nastro con sezione piatta, ricalcolabile a ogni fotogramma; u della UV = lunghezza in decimetri"""
    def __init__(s,n,larg,sp,gr,par,dm):
        s.n=n;s.l=larg/2;s.s=sp/2;s.dm=dm;v=[(0,0,0)]*(n*4);f=[]
        for i in range(n-1):
            for j in range(4): f.append((i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j))
        f+=[(0,1,2,3),((n-1)*4+3,(n-1)*4+2,(n-1)*4+1,(n-1)*4)];s.me=D.meshes.new('nastro');s.me.from_pydata(v,[],f);s.uv=s.me.uv_layers.new(name='UVMap');s.me.materials.append(MAT['cintura']);s.me['ok']=1;s.me.shade_smooth()
        s.o=obj('nastro',s.me,None,gr,par,liscio=0);s.li=np.zeros(len(s.me.loops),int);s.me.loops.foreach_get('vertex_index',s.li);s.att=None
    def metti(s,P,N,fine0=True):
        """fine0: u=0 all'ultimo punto"""
        P=np.array(P,float);N=np.array(N,float);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];N=N-t*(N*t).sum(1)[:,None];N/=np.linalg.norm(N,axis=1)[:,None];W=np.cross(t,N)
        v=np.stack([P+W*s.l+N*s.s,P-W*s.l+N*s.s,P-W*s.l-N*s.s,P+W*s.l-N*s.s],1).reshape(-1,3);s.me.vertices.foreach_set('co',v.ravel())
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]*s.dm;d=d-(d[-1] if fine0 else 0);U=np.repeat(d,4);Z=np.tile([0,1,1,0],s.n)*1.;uv=np.stack([U[s.li],Z[s.li]],1);s.uv.data.foreach_set('uv',uv.ravel());s.me.update()
def smooth(P,n):
    """Catmull-Rom su punti e normali, campionata a n punti equidistanti"""
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(len(P)-1):
        a,b,c,d=Q[i:i+4]
        for k in np.linspace(0,1,14,endpoint=False): o.append(.5*((2*b)+(c-a)*k+(2*a-5*b+4*c-d)*k*k+(3*b-a-3*c+d)*k**3))
    o.append(P[-1]);o=np.array(o);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o[:,:3],axis=0),axis=1))];x=np.linspace(0,L[-1],n);return np.stack([np.interp(x,L,o[:,j]) for j in range(o.shape[1])],1)
# ================================================================= arrotolatore
RET=vuoto('RET');BOB=vuoto('BOB',RET);RUO=vuoto('RUO',RET);PIN=vuoto('PIN',RET)
RB=.34;XR=-.47;NE=28;RT,RR=.415,.345
for s in (-1,1):   # piastre del telaio, con foro
    pl=bool_(scatola((s*.315-.018,-.50,-.52),(s*.315+.018,.50,.58),.012,2),[cil(.455,s*.315-.1,s*.315+.1,72,0)]);obj('pia',pl,'piastra','telaio',RET,liscio=30)
sc((-.333,.50,-.52),(.333,.536,.58),'piastra','telaio',RET,.01);sc((-.333,-.44,-.56),(.333,.50,-.52),'piastra','telaio',RET,.01)
for p in ((.36,-.40),(-.36,-.40)):
    for x in (-.25,.25): bullone('b','telaio',RET,(x,.536,p[1]),(0,1,0),9.)
# bobina: nucleo cavo e flange, piu versione tagliata
def bob(): return unisci([tubo_cil(.15,.085,-.27,.27,72,.004),tornio([(-.285,.085),(-.285,.43),(-.262,.43),(-.262,.085)],72,True),tornio([(.262,.085),(.262,.43),(.285,.43),(.285,.085)],72,True)])
obj('bob',bob(),'bobina','bobI',BOB);tg=scatola((-1,-1.,-1),(1,0.0,1),0,0)
FIS=vuoto('FIS',RET);obj('bobT',bool_(tubo_cil(.15,.085,-.262,.262,72,.004),[tg]),'bobina','bobC',FIS,liscio=25)
fl=lambda x0,x1:bool_(tornio([(x0,.085),(x0,.43),(x1,.43),(x1,.085)],72,True),[cil(.052,x0-.1,x1+.1,28,0).copy() if 0 else tf(cil(.052,x0-.1,x1+.1,28,0),Tr(0,.29*cos(a),.29*sin(a))) for a in [2*pi*k/6 for k in range(6)]])
for a_,b_ in ((-.285,-.262),(.262,.285)): obj('flT',fl(a_,b_),'bobina','bobC',BOB,liscio=25)
def spira(r0,r1,n,x0,x1,th=.008):
    a=np.linspace(0,2*pi*n,int(n*60));r=r0+(r1-r0)*a/a[-1];P=[(R*cos(q),R*sin(q)) for q,R in zip(a,r)]+[(( R-th)*cos(q),(R-th)*sin(q)) for q,R in list(zip(a,r))[::-1]];m=anelli([[(x0,*p) for p in P],[(x1,*p) for p in P]],False,False)
    n_=len(P)//2;f=[(i,i+1,2*n_-2-i,2*n_-1-i) for i in range(n_-1)];v=[tuple(q.co) for q in m.vertices];b=bmesh.new();b.from_mesh(m);b.verts.ensure_lookup_table();K=len(P)
    idx={tuple(round(c,5) for c in q.co):q for q in b.verts}
    for x in (x0,x1):
        for g in f:
            try: b.faces.new([idx[tuple(round(c,5) for c in (x,*P[k]))] for k in g])
            except (ValueError,KeyError): pass
    bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(m);b.free();return m
def con_uv(m,l):
    u=m.uv_layers.new(name='UVMap')
    for f in m.polygons:
        for li in f.loop_indices: c=m.vertices[m.loops[li].vertex_index].co;u.data[li].uv=(math.atan2(c.z,c.y)*RB,(c.x+l)/(2*l))
    return m
# rotolo di cintura: gira con la bobina; la UV resta ferma nel rotolo
ROT=obj('rotolo',con_uv(spira(.155,RB,13,-.235,.235,.011),.235),'cintura','rot',BOB,liscio=40)
ROTT=obj('rotoloT',con_uv(bool_(spira(.155,RB,13,-.235,.235,.011),[scatola((-1,-1,-1),(1,.02,1),0,0)]),.235),'cintura','rotC',FIS,liscio=40)
# barra di torsione scanalata
NB=40;NA=36
def barra_co(tw): return np.array([((-.47+.95*i/(NB-1)),(.055 if 3<i<NB-4 else .078)*(1+(.10*cos(6*(2*pi*j/NA)) if 3<i<NB-4 else 0))*cos(2*pi*j/NA+tw*i/(NB-1)),(.055 if 3<i<NB-4 else .078)*(1+(.10*cos(6*(2*pi*j/NA)) if 3<i<NB-4 else 0))*sin(2*pi*j/NA+tw*i/(NB-1))) for i in range(NB) for j in range(NA)])
def _b():
    f=[(i*NA+j,i*NA+(j+1)%NA,(i+1)*NA+(j+1)%NA,(i+1)*NA+j) for i in range(NB-1) for j in range(NA)]+[tuple(range(NA))[::-1],tuple((NB-1)*NA+j for j in range(NA))]
    m=D.meshes.new('barra');m.from_pydata([tuple(p) for p in barra_co(0)],[],f);b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(m);b.free();m.materials.append(MAT['barra']);return m
BAR=obj('barra',_b(),None,'barra',RET,liscio=35)
# riga colorata sulla barra per leggere la torsione
luce('linea',(1,.20,.012),1.5);LINE=[]
for k in range(3): LN=Nastro(40,.022,.006,'barraL',RET,1.);LN.me.materials.clear();LN.me.materials.append(MAT['linea']);LINE.append(LN)
# ruota dentata esterna (gira con la bobina)
P=[];b=2*pi/NE
for k in range(NE): a=b*k;P+=[(RR,a),(RR+(RT-RR)*.55,a+b*.5),(RT,a+b*.80),(RT,a+b*.90),(RR,a+b*.96)]
rd=anelli([[(x,r*cos(a),r*sin(a)) for r,a in P] if q else [(x,.075*cos(a),.075*sin(a)) for r,a in P] for x,q in ((XR-.022,1),(XR+.022,1),(XR+.022,0),(XR-.022,0))],True)
RDo=obj('ruotad',smussa(rd,.0025,1,50),'ruotad','ruotad',RUO,liscio=25);obj('mozzo',cil(.095,XR-.05,XR+.035,48,.006),'acciaio','ruotad',RUO);obj('mozzo2',cil(.05,XR-.065,XR-.045,6,.004),'ghisaS','ruotad',RUO)
# dentatura fissa interna (arco superiore)
R0,R1,R2=.478,.520,.575;A0,A1=math.radians(-12),math.radians(200);NI=18;q_=(A1-A0)/NI;I=[]
for k in range(NI): a=A0+q_*k;I+=[(R0,a),(R0+(R1-R0)*.5,a+q_*.22),(R1,a+q_*.40),(R1,a+q_*.84),(R0,a+q_*.90)]
I.append((R0,A1));pol=[(r*cos(a),r*sin(a)) for r,a in I]+[(R2*cos(a),R2*sin(a)) for a in np.linspace(A1,A0,70)]
CORO=obj('coro',prisma(pol,XR-.085,XR-.030,.0025,1),'denti','corona',RET,liscio=25)
for a in (A0+.12,pi/2,A1-.12): r=(R1+R2)/2+.008;obj('dist',tf(cil(.022,XR-.095,-.33,20,.004),Tr(0,r*cos(a),r*sin(a))),'ghisaS','corona',RET)
# peso oscillante sulla ruota
PV=(.20,0.);PES=vuoto('PES',RUO,(0,PV[0],PV[1]));A_=np.linspace(.10,2.05,28);ro,ri=.325,lambda a:.205-.05*sin(a*1.5)
ex=[(ro*cos(a)-PV[0],ro*sin(a)) for a in A_];it=[(ri(a)*cos(a)-PV[0],ri(a)*sin(a)) for a in A_[::-1]];c_=A_[-1];gg=[(ro*cos(c_)-PV[0],ro*sin(c_)),(.440*cos(c_+.07)-PV[0],.440*sin(c_+.07)),(.452*cos(c_+.12)-PV[0],.452*sin(c_+.12)),(.31*cos(c_+.17)-PV[0],.31*sin(c_+.17))]
PESo=obj('peso',prisma(ex[:-1]+gg+it,XR-.080,XR-.032,.006),'peso','peso',PES);obj('pern',cil(.020,XR-.092,XR,24,.003),'acciaio','peso',PES)
obj('molp',tf(tf(molla(.017,.0042,9,.16,8),Matrix.Rotation(pi/2,4,'Z')),Tr(XR-.055,-.27,-.03)),'acciaio','peso',RUO)
# sensore a sfera
SF=vuoto('SF',RET,(XR,-.02,-.80));RS=.088
obj('coppa',tornio([(-.14,.17),(-.135,.19),(-.02,.19),(-.02,.175),(-.085,.05),(-.085,1e-4)],64),None,'coppa_',SF) if 0 else None
cp=tornio([(-.135,1e-4),(-.135,.20),(-.030,.20),(-.030,.182),(-.098,.030),(-.100,1e-4)],72);cp=tf(cp,XaZ);cp=bool_(cp,[scatola((-1,-1,-1),(-.055,1,1),0,0)]);obj('coppa',cp,'ghisaS','coppa',SF,liscio=30);sc((-.02,-.22,-.20),(.12,.22,-.132),'ghisaS','coppa',SF,.006);sc((.10,-.16,-.20),(.13,.16,.28),'ghisaS','coppa',SF,.006)
SFE=vuoto('SFE',SF);SFEo=obj('sfera',tornio([(-RS*cos(a),RS*sin(a)) for a in np.linspace(0,pi,40)],64),'sfera','sfera',SFE,liscio=80)
ZB=-.098+.0+RS*1.03   # altezza della sfera a riposo nella coppa
LP=(.27,.135);LEV=vuoto('LEV',SF,(0,LP[0],LP[1]))
lv=prisma([(.03,-.02),(.03,.022),(-.20,.030),(-.44,.040),(-.462,.262),(-.478,.270),(-.505,.05),(-.485,.005),(-.36,-.004),(-.27,-.030),(-.18,-.004)],-.035,.035,.006);LEVo=obj('leva',lv,'leva','leva',LEV);obj('pernl',cil(.024,-.055,.12,24,.003),'acciaio','leva',LEV)
# pretensionatore: pignone e cremagliera nel tubo
XP=.47;NP=22;MO=.022;RPI=NP*MO/2
obj('pig',tf(ingranaggio(NP,MO,.07,.05,False),Tr(XP)),'ruotad','pig',PIN);obj('mozp',cil(.085,XP-.05,XP+.055,40,.005),'acciaio','pig',PIN)
YT=-(RPI+.064);PIS=vuoto('PIS',RET,(XP,YT,0))
cr=[(.052,-.62),(-.045,-.62),(-.045,.50)]+[(.052,.50)];den=[];p_=pi*MO
for k in range(11): z=.17-p_*k;den+=[(.034,z),(.064,z-p_*.20),(.064,z-p_*.50),(.034,z-p_*.72)]
obj('crem',prisma([(-.045,-.60),(-.045,.20),(.034,.20)]+den+[(.034,-.60)],-.034,.034,.002,1),'peso','crem',PIS,liscio=25);obj('pist',tf(cil(.062,-.66,-.57,48,.006),XaZ),'acciaio','crem',PIS)
tb=tubo_cil(.082,.066,-1.25,.62,64,.004);tb=tf(tb,XaZ);tb=bool_(tb,[scatola((-.045,.030,-.42),(.045,.2,.36),0,0)]);obj('tubo',tb,'vetro','tubo',RET,(XP,YT,0),liscio=30)
obj('fondo',tf(cil(.095,-1.33,-1.22,48,.008),XaZ,Tr(XP,YT)),'ghisaS','tuboF',RET);obj('tappo',tf(cil(.090,.60,.66,48,.008),XaZ,Tr(XP,YT)),'ghisaS','tuboF',RET);CART=obj('cart',tf(cil(.052,-1.23,-1.10,40,.006),XaZ,Tr(XP,YT)),'peso','tuboF',RET)
obj('cavo',tubo([(XP,YT,-1.33),(XP,YT-.02,-1.45),(XP-.10,YT-.16,-1.52),(XP-.5,YT-.3,-1.52)],.016,12,10),'plast','tuboF',RET)
for z in (-.50,.48): sc((.33,YT-.10,z-.04),(XP+.02,YT-.082,z+.04),'piastra','tuboF',RET,.005)
GAS=obj('gas',tf(cil(.064,0,1.,40,0),XaZ),'gas','gas',RET,(XP,YT,-1.10),liscio=40)
_r=random.Random(5);FAV=[(obj('fav',tf(cil(.004,-.03,.03,6,0),Matrix.Identity(4)),'lampo','fav',RET,liscio=0),_r.random(),_r.random(),_r.random()) for _ in range(40)]
# tratto di cintura che sale dalla bobina
STR=Nastro(60,.47,.011,'strap',RET,1.)
def strappo(zt,ya=RB,lasco=0):
    z=np.linspace(0,zt,60);y=ya-.0055+lasco*np.sin(z*2.2)*np.minimum(1,z/1.5);STR.metti([(0,q,p) for q,p in zip(y,z)],[(0,1,.0001)]*60,False)
# ================================================================= auto e persona
CAR=vuoto('CAR',None,(CX,0,0));H=(0,.12,.50)
pro=[(-2.15,.34),(-2.18,.62),(-2.02,.80),(-1.15,.95),(-.35,1.40),(.25,1.47),(1.05,1.40),(1.75,1.02),(2.02,.96),(2.08,.60),(2.02,.34),(1.62,.30),(-1.60,.30)]
def tondo(P,r,n=6):
    o=[]
    for i,p in enumerate(P):
        p=Vector(p);a=(Vector(P[i-1])-p);b=(Vector(P[(i+1)%len(P)])-p);d=min(r,a.length*.45,b.length*.45);a=p+a.normalized()*d;b=p+b.normalized()*d
        for k in np.linspace(0,1,n): o.append(tuple(a*(1-k)**2+p*2*k*(1-k)+b*k*k))
    return o
pr=tondo(pro,.30);M0=len(pr);SEZ=[]
for x,sy,dz in ((-.88,.955,.11),(-.84,.985,.035),(-.74,1.,0.),(.74,1.,0.),(.84,.985,.035),(.88,.955,.11)): SEZ.append([(x*(1-.16*max(0,(z-.9))/.55),y*sy,z-(dz if z>.9 else dz*.25 if z>.5 else -dz*.5)) for y,z in pr])
obj('scocca',anelli(SEZ),'carX','scocca',CAR,liscio=40)
RUA=[]
for s in (-1,1):
    for y in (-1.35,1.32):
        R_=vuoto('R',CAR,(s*.80,y,.33));RUA.append(R_);obj('gom',tornio([(-.10,.20),(-.10,.30),(-.07,.325),(.07,.325),(.10,.30),(.10,.20)],64,True),'gomma','ruote',R_)
        obj('cer',unisci([tubo_cil(.215,.195,-.085,.085,64,.004),cil(.05,-.03,.03,32)]+[prisma([(.04*cos(a)-.018*sin(a)*q,.04*sin(a)+.018*cos(a)*q) for q in (-1,1)]+[(.20*cos(a)-.012*sin(a)*q,.20*sin(a)+.012*cos(a)*q) for q in (1,-1)],s*.045-.012,s*.045+.012,.003) for a in [2*pi*k/5 for k in range(5)]]),'acciaio','ruote',R_)
PX=.0
def seat(dx,gr):
    sc((dx-.25,-.38,.30),(dx+.25,.16,.43),'sedile',gr,CAR,.045);m=scatola((-.24,-.06,0),(.24,.065,.62),.05,3);obj('sch',tf(m,Matrix.Rotation(-.20,4,'X'),Tr(dx,.255,.38)),'sedile',gr,CAR);m=scatola((-.13,-.045,0),(.13,.05,.17),.04,3);obj('pog',tf(m,Matrix.Rotation(-.12,4,'X'),Tr(dx,.405,1.045)),'sedile',gr,CAR)
    for s in (-1,1): obj('ast',tubo([(dx+s*.06,.385,.98),(dx+s*.06,.415,1.08)],.008,12,3),'acciaio',gr,CAR)
seat(0,'sed')
sc((-.60,-.95,.28),(.60,1.1,.30),'plast','sed',CAR,.01);obj('vol',tf(tornio([(.016*sin(a),.17+.016*cos(a)) for a in np.linspace(0,2*pi,17)[:-1]],64,True),Matrix.Rotation(pi/2-.35,4,'Z') if 0 else Matrix.Identity(4),XaY,Matrix.Rotation(.42,4,'X'),Tr(0,-.57,.86)),'plast','vol',CAR);obj('mozv',tf(unisci([cil(.05,-.03,.02,32),scatola((-.008,-.165,-.015),(.008,.165,.015),.004,1)]),Matrix.Rotation(pi/2,4,'X'),XaY,Matrix.Rotation(.42,4,'X'),Tr(0,-.57,.86)),'plast','vol',CAR);obj('pias',tubo([(0,-.58,.85),(0,-.86,.70)],.03,16,4),'plast','vol',CAR)
XM=.43;YM=.20;ZD=1.14   # montante e anello di rinvio
sc((XM+.05,YM-.05,.28),(XM+.085,YM+.07,1.36),'carX','mont',CAR,.01);obj('anello',tf(tubo([(0,.042*cos(a),.018*sin(a)) for a in np.linspace(0,2*pi,25)],.006,12,1),Tr(XM+.018,YM,ZD)),'acciaio','mont',CAR);obj('vite',tf(cil(.014,-.01,.04,6,.002),Tr(XM+.018,YM,ZD+.028)),'acciaio','mont',CAR)
sc((-.265,.075,.33),(-.225,.125,.545),'plast','sed',CAR,.006);sc((-.262,.083,.545),(-.228,.117,.60),'acciaio','sed',CAR,.003)
def metab(nome,f):
    mb=D.metaballs.new(nome);mb.resolution=.020;mb.render_resolution=.020;mb.threshold=.35
    def pt(p,r): e=mb.elements.new();e.co=p;e.radius=r
    def seg(a,b,r0,r1,n=9):
        for k in range(n): u=k/(n-1);pt([a[j]*(1-u)+b[j]*u for j in range(3)],(r0*(1-u)+r1*u)*1.55)
    f(pt,seg);o=D.objects.new(nome,mb);S.collection.objects.link(o);bpy.context.view_layer.update();me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));D.objects.remove(o);return me
def busto(pt,seg):   # origine all'anca
    pt((0,-.01,.70),.165);pt((0,-.030,.63),.13);pt((0,-.015,.77),.15);seg((0,0,.55),(0,0,.48),.05,.06,3);seg((-.13,0,.43),(.13,0,.43),.072,.072,7);seg((0,0,.38),(0,0,.08),.122,.105,8);seg((-.07,0,.02),(.07,0,.02),.10,.10,4)
def braccia(pt,seg):
    for s in (-1,1): seg((s*.19,0,.43),(s*.262,-.03,.20),.050,.040);seg((s*.262,-.03,.20),(s*.165,-.235,.115),.038,.030);pt((s*.150,-.285,.105),.060)
def gambe(pt,seg):
    seg((-.07,0,.0),(.07,0,.0),.10,.10,4)
    for s in (-1,1): seg((s*.085,-.02,.0),(s*.115,-.44,.055),.080,.058);seg((s*.115,-.44,.055),(s*.115,-.66,-.15),.055,.040);seg((s*.115,-.66,-.15),(s*.115,-.76,-.13),.040,.032,5)
TOR=vuoto('TOR',CAR,H);_mb=metab('busto',busto);obj('busto',_mb,'manichino','uomo',TOR,liscio=80);obj('bra',metab('braccia',braccia),'manichino','uomo',TOR,liscio=80);_mg=metab('gambe',gambe);obj('gambe',_mg,'manichino','uomo',CAR,H,liscio=80)
BV=BVHTree.FromPolygons([v.co.copy() for v in _mb.vertices],[tuple(p.vertices) for p in _mb.polygons])
# percorso della cintura sul petto, nel riferimento del busto
CH=[]
for k in np.linspace(0,1,15):
    x=.115*(1-k)-.165*k;z=.470*(1-k)+.10*k;h=BV.ray_cast(Vector((x,-1,z)),Vector((0,1,0)))
    y=h[0].y if h[0] else CH[-1][0][1];n=h[1] if h[0] else Vector((0,-1,0));CH.append(((x,y-.008,z),tuple(n)))
CH=[(CH[i][0],tuple((Vector(CH[max(0,i-1)][1])+Vector(CH[i][1])+Vector(CH[min(14,i+1)][1])+Vector((0,-1.2,0))).normalized())) for i in range(15)]
CIN=Nastro(110,.047,.0016,'cint',CAR,10.);LAP=Nastro(50,.047,.0016,'cint',CAR,10.);VER=Nastro(40,.047,.0016,'cint',CAR,10.)
LAP.metti(*[q[:, a:b] for q in [smooth([(-.245,.10-.0,.585,-.6,-.6,.5),(-.17,-.035,.625,-.4,-.7,.6),(-.08,-.075,.645,-.1,-.6,.8),(.08,-.075,.645,.1,-.6,.8),(.17,-.035,.625,.4,-.7,.6),(.275,.16,.50,.8,-.5,.3),(.30,.22,.34,.9,-.3,.1)],50)] for a,b in ((0,3),(3,6))])
def cintura(lean,lasco,press,t):
    """ricalcola il tratto diagonale; lasco 0-1 = gioco, press = schiacciata"""
    M=Matrix.Translation(H)@Matrix.Rotation(lean,4,'X');P=[];TOR.rotation_euler=(lean,0,0)
    for i,(p,n) in enumerate(CH):
        k=i/14;off=.055*lasco*sin(pi*min(1,k*1.02))*(1+.25*sin(k*9+t*2))+.009-.003*press*sin(pi*k);q=M@(Vector(p)+Vector(n)*off+Vector((.016*lasco*sin(k*7+t*1.5),0,0)));m=(M.to_3x3()@Vector(n)).normalized();P.append((*q,*m))
    s=Vector(P[0][:3]);d=Vector((XM+.006,YM,ZD-.012));so=s+Vector((.030,.085,.030+.02*lasco));mid=(so+d)/2+Vector((0,0,-.05*lasco+.006))
    P=[(*d,-.25,-.35,.9),(*mid,-.1,-.45,.9),(*so,0,-.5,.87)]+P+[(-.245,.095,.60,-.75,-.6,.1)];R_=smooth(P,110);CIN.metti(R_[:,:3],R_[:,3:])
    L=sum((Vector(R_[i+1,:3])-Vector(R_[i,:3])).length for i in range(109))*10.;z=np.linspace(.50,ZD-.012,40);VER.metti([(XM+.006+.0*q,YM+.0*q+.0,q) for q in z],[(-1,0,0)]*40);return L
L0=cintura(0,0,0,0)
# strada
sc((-40,-60,-.06),(40,60,0),'asfalto','strada',vuoto('STRA',None,(CX,0,0)),0);RIG=vuoto('RIG',None,(CX,0,0))
for k in range(-12,13):
    for x in (-1.9,1.9): sc((x-.06,k*3.,.002),(x+.06,k*3.+1.5,.006),'riga','righe',RIG,0)
SCIA=[(obj('scia',scatola((-.004,-.7,-.004),(.004,.7,.004),0,0),'riga','scie',RIG,liscio=0),_r.uniform(-1.9,1.9),_r.uniform(0,30),_r.uniform(.2,2.0)) for _ in range(46)]
# ================================================================= luci, camera
mondo(.8)
FAR=[((-2.4,-3.0,2.6),1.6,190,(1,1,1)),((2.4,-2.6,.6),1.4,95,(.8,.89,1)),((-1.2,.4,3.6),.8,60,(1,.95,.88)),((1.3,2.2,2.2),.9,70,(.7,.85,1))]
LUX=faretti(FAR);SLA=[((-3.0,-1.3,1.4),1.3,150,(1,1,1)),((-2.0,1.6,.6),.9,70,(.75,.87,1)),((-1.4,-1.2,-2.0),.9,45,(1,.95,.88)),((3.0,-1.5,1.2),1.3,140,(1,1,1)),((2.0,1.5,.4),.9,55,(.75,.87,1))];LUS=faretti(SLA);CAM=camera(.02)
# ================================================================= regia
YANK=w(1,'yank')+.06;LK=YANK+.17
DIVE=w(1,'so')-.04;RUH=w(2,'next')-.06;FAST=w(4,'fast');SWI=w(4,'swings');CAT=w(4,'catches');LKS=w(4,'locks')
BRA=w(7,'brakes');ROL=w(7,'rolls')-.05;LIF=w(7,'lifts');WLK=w(7,'locks')
FIR=w(9,'fires');YNK=w(9,'yanks');TWI=w(11,'twists');OUT=w(11,'lets')
R1_,R2_,R3_,R4_=w(12,'locks')-.28,w(12,'pulls')-.30,w(12,'and')-.03,w(12,'just')-.05
SH=[ # inizio, a, b, diaframma, scena (A auto, R arrotolatore)
 (0,((1.25,-1.75,1.28),(.09,.02,.80),58),((1.10,-1.55,1.22),(.09,.02,.79),58),5,'A'),
 (T[1],((.75,-1.55,1.20),(.06,0,.82),54),((.85,-1.45,1.12),(.08,0,.81),54),5,'A'),
 (DIVE,((1.55,-1.15,.85),(.40,.14,.55),44),((.86,-.40,.56),(.43,.17,.46),50),5,'A'),
 (T[2],((-1.55,-1.95,.80),(0,0,-.02),48),((-2.05,-1.15,.55),(-.10,0,-.04),48),5,'R'),
 (T[3],((-2.45,-.62,.36),(-.40,0,-.03),52),((-2.35,-.38,.25),(-.42,0,-.03),54),5,'R'),
 (T[4],((-2.35,-.34,.22),(-.47,0,-.03),54),((-2.05,-.12,.13),(-.47,0,-.02),54),5,'R'),
 (T[5],((3.9,-3.7,1.0),(0,-.10,.50),48),((3.2,-4.0,1.2),(0,-.20,.50),48),9,'A'),
 (T[6],((-2.15,-.95,-.30),(-.45,-.03,-.74),52),((-1.85,-.60,-.48),(-.46,-.03,-.76),54),5,'R'),
 (T[7],((-2.35,-.55,-.28),(-.46,-.04,-.55),50),((-2.05,-.28,-.42),(-.46,-.06,-.52),50),5,'R'),
 (T[8],((.80,-1.35,1.18),(.02,0,.80),50),((.45,-1.30,1.10),(0,0,.79),52),5,'A'),
 (T[9],((2.15,-1.15,.15),(.42,-.15,-.34),44),((1.95,-.72,.0),(.44,-.14,-.33),44),5,'R'),
 (T[10],((-.55,-1.35,1.10),(0,0,.80),50),((-.25,-1.15,1.02),(0,0,.80),52),4,'A'),
 (T[11],((.55,-1.95,.50),(0,0,-.07),48),((.10,-1.55,.28),(0,0,-.05),48),5,'R'),
 (R1_,((-2.0,-.30,-.12),(-.46,-.02,-.36),48),((-1.9,-.25,-.12),(-.46,-.02,-.36),48),5,'R'),
 (R2_,((1.95,-.95,.10),(.44,-.14,-.34),44),((1.90,-.85,.05),(.44,-.14,-.34),44),5,'R'),
 (R3_,((.30,-1.62,.34),(0,0,-.05),48),((.18,-1.55,.28),(0,0,-.05),48),5,'R'),
 (R4_,((.95,-1.55,1.15),(.05,0,.80),52),((2.6,-3.6,1.55),(.02,-.05,.52),48),6,'A')]
quale=lambda t: max(k for k,s in enumerate(SH) if s[0]<=t+1e-6)
TC=[s[0] for s in SH]
PN=.30   # apertura del peso
def fermo(th,b_,f0): return round((th-f0)/b_)*b_+f0
_v=Vector((.452*cos(c_+.12)-PV[0],.452*sin(c_+.12)));_v=Vector((_v.x*cos(PN)+_v.y*sin(PN)+PV[0],-_v.x*sin(PN)+_v.y*cos(PN)));FI=A0+q_*.87-math.atan2(_v.y,_v.x)  # angolo della ruota a cui il gancio tocca un dente fisso (regolato a vista)
def posa(f):
    t=max(0,f/FPS);i=quale(t);t0,a,b_,fs,sce=SH[i];t1=SH[i+1][0] if i+1<len(SH) else DUR;u=min(1,(t-t0)/(t1-t0));u=.80*u+.20*(1-(1-u)**2.2);q=t-t0
    L=lambda p,r:np.array(p,float)*(1-u)+np.array(r,float)*u
    P=L(a[0],b_[0]);M=L(a[1],b_[1]);fo=a[2]*(1-u)+b_[2]*u;A=sce=='A'
    th=0;ap=0;ba=0.;le=0;pi_=0;gas=0;tw=0;lean=0;lasco=0;press=0;pz=0;car=0;ob=0;gb=0;gr_=0
    if i==0: lean=-.0+.30*ease(t,.15,t1+.15);gb=.55*ease(t,.1,.5);lasco=.05
    elif i==1:
        lean=.02+.25*ease(t,YANK-.02,LK)-.09*ease(t,LK,LK+.5);ob=ease(t,LK-.05,LK+.06);press=ob;lasco=.05*(1-ob);k=.010*max(0,1-abs(t-LK)/.16);P=P+np.array((sin(t*77),0,cos(t*91)))*k
    elif i==2: lean=.18;ob=1-ease(t,t0,t0+.5);gb=ease(t,t0+.3,t1-.1)*.8
    elif i==3: th=.35+q*.55;gr_=ease(t,RUH,RUH+.25);gb=0
    elif i==4: th=2.2+q*.8;gb=.5
    elif i==5:
        d=CAT+.10-t0;qq=min(q,d);vel=.8+(4.6)*(qq/d)**2;th_=lambda x:.8*x+4.6*x**3/(3*d*d);fin=fermo(th_(d),q_,FI);th=th_(qq)*fin/th_(d);ap=ease(t,SWI-.10,CAT+.04);gr_=0
    elif i==6: pz=0;car=1;gb=.3
    elif i==7: ba=.10*sin(q*2.6)
    elif i==8:
        ba=ease(t,ROL-.12,ROL+.30);le=ease(t,LIF-.16,LIF+.16);d=WLK-t0;th=.9*min(q,d);car=0
        th=th*fermo(.9*d,b,FL)/(.9*d)
        k=.018*max(0,1-abs(t-BRA)/.25);P=P+np.array((0,sin(t*70),cos(t*83)))*k
    elif i==9: lean=.11;lasco=.55+.45*ease(t,t0,t0+.7);ob=.0
    elif i==10:
        pi_=ease(t,FIR,YNK+.18);gas=ease(t,FIR-.02,FIR+.05);th=-pi_*.90/RPI*.44;k=.03*max(0,1-abs(t-FIR-.05)/.2);P=P+np.array((0,sin(t*70),cos(t*83)))*k;ba=le=1
    elif i==11: lean=.11-.10*ease(t,t0-.1,t0+.25);press=1;ob=.35+.65*ease(t,w(10,'tight')-.2,w(10,'tight'));k=.006*(1-min(1,q/.5));P=P+np.array((sin(t*77),0,cos(t*91)))*k
    elif i==12: tw=2.6*ease(t,TWI-.15,t1+.2);th=tw;ba=le=1
    elif i==13: ba=le=1;d=.30;th=fermo(.9*d,b,FL)*min(1,q/d);le=ease(t,t0+.05,t0+.25);ba=ease(t,t0,t0+.2)
    elif i==14: pi_=ease(t,t0+.08,t0+.34);gas=ease(t,t0+.05,t0+.1);th=-pi_*.90/RPI*.44;ba=le=1
    elif i==15: tw=2.2*ease(t,t0+.05,t1);th=tw;ba=le=1
    elif i==16: lean=.12*(1-ease(t,t0,t0+.9));press=.4;gb=.35;ob=.0;lasco=0
    if A: P=P+np.array((CX,0,0));M=M+np.array((CX,0,0))
    guarda(CAM,P,M,fo,fs)
    # visibilita
    wide=i in (6,16);tagl=i in (12,15)
    for g in ('scocca','ruote'): vis(g,A and (i==6 or (i==16 and t>t0+.0)))
    vis('vol',i in (6,16));vis('strada',A);vis('righe',i in (6,16));vis('scie',i==6);[vis(g,A) for g in ('sed','mont','uomo','cint')]
    RET.location=(CX+XM+.0,YM-.033,.47) if A else (0,0,0);RET.scale=(.1,)*3 if A else (1,1,1)
    RET.rotation_euler=(0,0,pi/2) if 0 else (0,0,0)
    vis('strap',not A);vis('bobI',not tagl);vis('bobC',tagl);vis('rot',not tagl);vis('rotC',tagl);vis('barra',tagl);vis('barraL',tagl);vis('telaio',True)
    vis('gas',(not A) and gas>.02);vis('fav',False)
    # arrotolatore
    BOB.rotation_euler=(th,0,0);RUO.rotation_euler=(th if not tagl else 0,0,0);PIN.rotation_euler=(th,0,0);PES.rotation_euler=(-PN*ap*SG,0,0)
    val(OFFS,th*RB if not A else 0)
    colo(RDo,0,.85*gr_);colo(PESo,.95*ease(t,SWI-.15,SWI+.1) if i==5 else 0);colo(CORO,.55*ease(t,CAT-.03,CAT+.06) if i==5 else 0)
    SFE.location=(0,-.105*ba,ZB+.042*abs(ba)**1.4);SFE.rotation_euler=(1.2*ba,0,0);LEV.rotation_euler=(-.155*le,0,0) if SL>0 else (.155*le,0,0)
    colo(SFEo,0,(.55*ease(t,T[6]+.2,T[6]+.6) if i==7 else .45*(1-ease(t,ROL,ROL+.3)) if i==8 else 0));
    if i==8: colo(LEVo,.95*ease(t,LIF-.1,LIF+.12));colo(RDo,.75*ease(t,WLK-.04,WLK+.08),0)
    elif i==13: colo(LEVo,.95);colo(RDo,.75*ease(t,t0+.22,t0+.32),0)
    else: colo(LEVo,0)
    PIS.location=(XP,YT,.0+.40*pi_);GAS.scale=(1,1,max(.01,(-.66+.40*pi_+1.10)));fl=max(0,1-max(0,t-(FIR if i==10 else t0+.05))/.35);EG.inputs[1].default_value=1.0+7*fl*gas;EG.inputs[0].default_value=(1,.17+.25*fl,.012+.10*fl,1)
    if not A: strappo(6.,RB,(.05*(1-pi_) if i in (10,14) else 0));colo(STR.o,0,gb)
    if tagl: colo(STR.o,0,.5*ease(t,OUT-.1,OUT+.3) if i==12 else .6)
    tw_=tw;e_=w(9,'explosive')-.05;colo(CART,(.55+.45*sin((t-e_)*16))*ease(t,e_,e_+.15) if i==10 else 0)
    BAR.data.vertices.foreach_set('co',barra_co(tw_).ravel());BAR.data.update();colo(BAR,.30*ease(t,TWI-.2,TWI+.2) if i==12 else .30 if i==15 else 0)
    if tagl:
        x=np.linspace(-.30,.30,40);r=.066
        for k,LN in enumerate(LINE): an=-pi/2-.9+k*2*pi/3+tw_*((x+.47)/.95);LN.metti([(p,r*cos(g),r*sin(g)) for p,g in zip(x,an)],[(0,cos(g),sin(g)) for g in an])
    # persona
    if A:
        L1=cintura(lean,lasco,press,t);d=L1-L0;val(OFFS,d if i in (0,1,2) else 0)
        if i in (0,1,2): BOB.rotation_euler=RUO.rotation_euler=PIN.rotation_euler=(d/RB,0,0)
        for o in (CIN.o,VER.o): colo(o,ob,gb)
        colo(LAP.o,ob*.9,gb)
    sp=13.;y=0
    if i==6: y=q*sp;RIG.location=(CX,(y%3.),0)
    for R_ in RUA: R_.rotation_euler=(y/.325,0,0)
    if i==6:
        for o,x,y0,z in SCIA: o.location=(x*1.6,((y0+y*1.5)%30)-15,z)
    CAR.rotation_euler=(.0,0,0)
    # luci
    LUX.location=(CX,-.1,.85) if A else (0,0,0);k=1.9 if i==6 else 1.55 if i==16 else .72;k=k if A else .80
    if i==16: k=.72+1.1*ease(t,t0,t1)
    LUX.scale=(k,)*3;en=(2.4 if i==6 else .72+2.0*ease(t,t0,t1) if i==16 else .62) if A else .55
    for o,(p,s_,e,c) in zip(LUX.children,FAR): o.data.energy=e*en
    LUS.location=(0,0,-.1)
    for n_,(o,(p,s_,e,c)) in enumerate(zip(LUS.children,SLA)): lato=(n_<3)==(i not in (10,14));o.hide_render=A or not lato;o.data.energy=e*(.8 if i not in (7,8,13) else 1.15)
SG=1.;SL=1.;FL=math.atan2(-.317,-.215)-.05-.93*b
def mossi(f):
    t=f/FPS;i=quale(t)
    if f<1 or any(abs(t-s)<.045 for s in TC[1:]): return []
    if i==5: return [RUO,BOB,PES]
    if i==6: return [RIG]+RUA
    if i in (10,14): return [PIS,PIN,BOB]
    return []
def ancore(f):
    v=Vector;return {'ruota':v((XR,-.27,.27)),'peso':v((XR-.07,.05,.20)),'sfera':v((XR-.08,-.02,-.72)),'carica':v((XP,YT,-1.16)),'barra':v((.0,-.07,0.)),'gioco':v((CX-.06,-.05,.78))}
if __name__=='__main__': principale(globals(),NF,mossi)
