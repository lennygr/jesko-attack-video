"""Serratura a perni: modello in misure reali (mm, scala .02) e regia. Uso:
 python scena.py render INIZIO FINE CARTELLA [larghezza campioni] | lista f1,f2 CARTELLA larghezza campioni | ancore file.json
Misure tipo Schlage SC1: spina 12,98 mm, passo perni 3,96 mm, perni 2,92 mm, scatto di profondita 0,381 mm."""
import sys,os,json,time;_q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_q,os.path.join(_q,'..','..','comune')]
from base import *
FPS=30;NF=1020;U=.02;VO=json.load(open(os.path.join(_q,'tempi.json')));fr=lambda i,k='t0':VO[i][k]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
# ================================================================= materiali
def attivo(n,col,met,ruv):
    """rosso del colore oggetto = arancione (blocca), verde = azzurro (libero)"""
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ruv
    o=t.nodes.new('ShaderNodeObjectInfo');s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(o.outputs['Color'],s.inputs[0]);pr=None
    for ch,c in ((0,(1,.20,.012,1)),(1,(.02,.62,1,1))):
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs['B'].default_value=c
        if pr: t.links.new(pr,x.inputs['A'])
        else: x.inputs['A'].default_value=(*col,1)
        t.links.new(s.outputs[ch],x.inputs['Factor']);pr=x.outputs['Result']
    t.links.new(pr,b.inputs['Base Color']);t.links.new(pr,b.inputs['Emission Color'])
    a=t.nodes.new('ShaderNodeMath');a.operation='ADD';t.links.new(s.outputs[0],a.inputs[0]);t.links.new(s.outputs[1],a.inputs[1]);k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=.55;t.links.new(a.outputs[0],k.inputs[0]);t.links.new(k.outputs[0],b.inputs['Emission Strength'])
    MAT[n]=m
attivo('ottone',(.83,.56,.22),1,.24);attivo('acciaio',(.60,.62,.65),1,.20);attivo('molla',(.50,.52,.55),1,.28)
nuovo_mat('nichel',(.66,.64,.60),1,.27);nuovo_mat('zinco',(.34,.36,.39),1,.42);nuovo_mat('taglio',(.075,.105,.15),.2,.5);nuovo_mat('foro',(.12,.13,.15),1,.45);nuovo_mat('porta',(.050,.060,.078),0,.5);nuovo_mat('nero',(.01,.01,.012),0,.6)
def luce(n,c,k):
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=k;t.links.new(e.outputs[0],o.inputs[0]);MAT[n]=m;return e
LA=luce('linea',(1,.24,.02),5.)
def raggi(m,val_,tinta,forza):
    """passaggio da pieno a raggi X: bordo luminoso, centro trasparente"""
    m.use_nodes=True;t=m.node_tree;n=t.nodes;out=[q for q in n if q.type=='OUTPUT_MATERIAL'][0];src=out.inputs[0].links[0].from_socket
    lw=n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.32;p=n.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=2.2;t.links.new(lw.outputs['Facing'],p.inputs[0])
    k=n.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=forza;t.links.new(p.outputs[0],k.inputs[0])
    e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*tinta,1);tr=n.new('ShaderNodeBsdfTransparent');a=n.new('ShaderNodeMixShader');t.links.new(k.outputs[0],a.inputs[0]);t.links.new(tr.outputs[0],a.inputs[1]);t.links.new(e.outputs[0],a.inputs[2])
    b=n.new('ShaderNodeMixShader');v=n.new('ShaderNodeValue');t.links.new(v.outputs[0],b.inputs[0]);t.links.new(src,b.inputs[1]);t.links.new(a.outputs[0],b.inputs[2]);t.links.new(b.outputs[0],out.inputs[0]);v.outputs[0].default_value=val_;return v.outputs[0]
BLU=(.30,.52,.78);XV=[]
for a,b in (('nichelX','nichel'),('ottoneX','nichel'),('portaX','porta'),('neroX','nero')): m=MAT[b].copy();m.name=a;MAT[a]=m;XV.append(raggi(m,0.,BLU,.75 if a!='portaX' else .40))
m=MAT['ottone'].copy();MAT['spinaX']=m;SX=raggi(m,1.,(.85,.62,.30),.62)
m=MAT['zinco'].copy();MAT['piastraX']=m;raggi(m,1.,BLU,.55)
# ================================================================= geometria (coordinate in mm)
SC=Matrix.Scale(U,4);Zup=Matrix(((0,1,0,0),(0,0,1,0),(1,0,0,0),(0,0,0,1)))   # tornio: asse X -> asse Z
def mm(me,M=None): me.transform(SC@M if M else SC);return me
def torn(P,n=64,c=False): return tornio(P,n,c)
R=6.49;PASSO=3.96;X0=5.87;XP=[X0+PASSO*i for i in range(5)];BIT=[3,1,6,2,5];SCAT=.381;RAD=lambda d:2.30-SCAT*d;RP=1.46
LK=[R-RAD(d) for d in BIT];LD=5.1;RIP=-2.7;CAP=19.
def profilo(x,bit):
    h=2.30
    for xi,d in zip(XP,bit): h=min(h,RAD(d)+1.19*max(0,abs(x-xi)-.62))
    return min(h,-3.4+1.15*(27.4-x))
_dx=np.linspace(-1.46,1.46,41)
def fondo(i,key,bit):
    """quota della punta del perno i con la chiave spostata di key mm"""
    b=RIP
    for d in _dx:
        x=XP[i]+d-key
        if -1<x<27.4: b=max(b,profilo(x,bit)-max(0,abs(d)-.42))
    return b
def cilx(r,a,b,n=96,s=.25): return tornio([(a,r-s),(a+s,r),(b-s,r),(b,r-s)],n)
def forov(x,r,z0,z1,y=0): q=tornio([(z0,r),(z1,r)],48);q.transform(Matrix.Translation((x,y,0))@Zup);return q
def corpo(sez,mat):
    r=R+4.2;Q=[(r*cos(q),r*sin(q)) for q in np.linspace(math.radians(-90 if sez else -242),math.radians(62),70)]
    P=Q+[(4.6,CAP+1.6)]+([(0,CAP+1.6)] if sez else [(-4.6,CAP+1.6)])
    m=conm(prisma(P,0,29.5),mat)
    for c in [conm(cilx(R+.04,-2,40,96,.01),mat if not sez else 'foro')]+[conm(forov(x,RP+.07,0,CAP),mat if not sez else 'foro') for x in XP]:
        m=bool_(m,[c])
    if sez:
        k=len(m.materials);m.materials.append(MAT['taglio'])
        for p in m.polygons:
            if p.normal.y<-.99 and abs(p.center.y)<.02: p.material_index=k
    v=np.array([q.co for q in m.vertices]);print('CORPO',v.min(0).round(1),v.max(0).round(1),len(m.polygons))
    return mm(m)
LOCK=vuoto('LOCK')
obj('corpo',corpo(True,'zinco'),None,'sez',LOCK,liscio=30)
obj('corpoI',corpo(False,'nichelX'),None,'fuori',LOCK,liscio=30)
SP=vuoto('spina',LOCK)
def spina(mat,dentro='foro'):
    m=conm(tornio([(-1.6,R+1.2),(-1.3,R+1.5),(-.1,R+1.5),(0,R+1.3),(.02,R),(29.7,R),(30,R-.3)],96),mat)
    ch=conm(prisma([(-1.25,-7.5),(1.25,-7.5),(1.25,2.75),(-1.25,2.75)],-5,40),dentro)
    return mm(bool_(m,[ch]+[conm(forov(x,RP+.05,-2.9,9),dentro) for x in XP]))
obj('spinaX',spina('spinaX','spinaX'),None,'spinaX',SP,liscio=30);obj('spinaF',spina('ottoneX','neroX'),None,'fuori',SP,liscio=30)
# perni: di chiave (ottone, punta conica) e di blocco (acciaio), molle
KP=[];DP=[];ML=[];TP=[]
_ml=molla(1.18,.17,9,1.,10)
_ml=tubo([(q/220,1.18*cos(2*pi*9*q/220),1.18*sin(2*pi*9*q/220)) for q in range(221)],.0001,10,1)
def mollam(l):   # la sezione del filo resta tonda: la molla si ricostruisce per lunghezza
    k=170;return tubo([(l*q/k,1.18*cos(2*pi*8.5*q/k),1.18*sin(2*pi*8.5*q/k)) for q in range(k+1)],.17,8,1)
_mc={}
def lung(o,l):
    l=round(l*10)/10
    if l not in _mc: q=mollam(l);q.materials.append(MAT['molla']);q.transform(SC@Zup);q.shade_smooth();q['ok']=1;q.use_fake_user=True;_mc[l]=q
    o.data=_mc[l]
for i,x in enumerate(XP):
    a=vuoto('kp',SP);obj('kp',mm(torn([(0,.40),(1.02,RP),(LK[i]-.22,RP),(LK[i]-.02,RP-.22),(LK[i],RP-.5)]),Zup),'ottone','perni',a);KP.append(a)
    b=vuoto('dp',LOCK);obj('dp',mm(torn([(0,RP-.5),(.02,RP-.22),(.24,RP),(1.6,RP),(1.75,RP-.28),(3.2,RP-.28),(3.35,RP),(LD-.24,RP),(LD,RP-.3)]),Zup),'acciaio','perni',b);DP.append(b)
    c=obj('molla',mollam(6.),'molla','perni',LOCK);ML.append(c);obj('tappo',mm(cil(RP+.02,CAP-.01,CAP+1.3,40,.1),Matrix.Translation((x,0,0))@Zup),'foro','sez',LOCK)
# chiave
def chiave(bit,mat='nichel'):
    xs=np.arange(-1,27.31,.12);P=[(x,profilo(x,bit)) for x in xs];P=[(-1,-6.2),(24.6,-6.2),(27.35,-3.9)]+P[::-1]
    lama=prisma([(p[0],p[1]) for p in P],-.98,.98,.09,1);FL=Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)));lama.transform(FL)
    sc=[prisma([(-3,z-.7),(29,z-.7),(29,z+.7),(-3,z+.7)],a,b) for z,a,b in ((-3.6,-2,-.42),(-1.2,.42,2))]
    for q in sc: q.transform(FL)
    lama=bool_(lama,sc);Q=[]
    for a in np.linspace(0,2*pi,72,endpoint=False): c,s=cos(a),sin(a);Q.append((-15+12.2*abs(c)**.72*np.sign(c),-1.9+12.2*abs(s)**.72*np.sign(s)))
    t=prisma(Q,-1.05,1.05,.35,2);f=cil(3.1,-5,5,48,.01);f.transform(Matrix.Translation((0,-21.6,-1.9)));t=bool_(t,[f]);t.transform(FL)
    r=prisma([(-15+8.4*cos(a)*(.8 if cos(a)<0 else 1),-1.9+8.4*sin(a)) for a in np.linspace(-1.15,1.15,24)]+[(-15+8.4*cos(a)-3.2,-1.9+8.4*sin(a)*.72) for a in np.linspace(1.15,-1.15,24)],-1.25,1.25,.15);r.transform(FL)
    g=prisma([(-4.5,-6.4),(-.6,-6.4),(0,-5.6),(0,2.4),(-.6,3.2),(-4.5,3.2)],-1.05,1.05,.25);g.transform(FL)
    b=bmesh.new()
    for q in (lama,t,g): b.from_mesh(q)
    m=D.meshes.new('chiave');b.to_mesh(m);b.free();return conm(mm(m),mat)
CH=vuoto('chiave',SP);obj('chiave',chiave(BIT),None,'chiave',CH,liscio=30);BIT2=[3,1,5,2,5];obj('chiaveE',chiave(BIT2),None,'chiaveE',CH,liscio=30)
# differenza sulla tacca sbagliata, in arancione
dl=prisma([(x,profilo(x,BIT2)+.03) for x in np.arange(XP[2]-2.2,XP[2]+2.21,.1)]+[(x,profilo(x,BIT)-.02) for x in np.arange(XP[2]+2.2,XP[2]-2.21,-.1)],-1.0,1.0);dl.transform(Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))));DL=obj('scarto',mm(dl),'linea','scarto',CH)
LN=vuoto('lin',LOCK,(0,0,0));obj('linea',mm(cil(.09,0,1,16,.01),Matrix.Scale(29.5,4,(1,0,0))),'linea','linea',LN,(0,-1.75*U,(R+.02)*U))
# facciata: porta e rosetta
obj('porta',mm(bool_(conm(scatola((3.2,-90,-150),(28,90,150),1.2),'portaX'),[conm(cilx(13.5,-5,60,96,.01),'neroX')])),None,'fuori',LOCK)
obj('rosetta',mm(tornio([(3.1,25.5),(1.6,25.2),(-.4,23.4),(-1.5,20.5),(-1.9,16.),(-1.9,9.2),(-1.4,8.4),(3.1,8.4)],128,True)),'nichelX','fuori',LOCK)
obj('fondoF',mm(cilx(1.24,-1.2,0,4,.01)),'neroX','x_',LOCK)
# catenaccio: codolo, leva sotto l'asse, barra che scorre in Y
obj('codolo',mm(scatola((29,-1.1,-3.2),(47.5,1.1,3.2),.3)),'acciaio','bolt',SP)
LV=vuoto('leva',SP);LV.rotation_euler=(math.radians(225),0,0)
obj('leva',mm(bool_(prisma([(5*cos(a),5*sin(a)) for a in np.linspace(pi/2,3*pi/2,24)]+[(15.5+2.6*cos(a),2.6*sin(a)) for a in np.linspace(-pi/2,pi/2,20)],42.5,45.5,.3),[scatola((40,-1.1,-3.3),(50,1.1,3.3),0)])),'ottone','bolt',LV);obj('piolo',mm(cil(1.7,42.6,51.5,32,.2),Matrix.Translation((0,15.5,0))),'acciaio','bolt',LV)
BO=vuoto('catenaccio',LOCK)
cor=prisma([(-9.5,-6.5),(9.5,-6.5),(9.5,6.5),(-9.5,6.5)],-66,-24,2.2,4);q=prisma([(-7.5,-15),(7.5,-15),(7.5,3),(-7.5,3)],-26,7,.8);q=bool_(q,[scatola((-3.6,-20,-18.5),(3.6,20,0),0)]) if 0 else q
TY=Matrix(((0,1,0,48.5),(1,0,0,0),(0,0,1,-6),(0,0,0,1)))
sl=scatola((-2.1,-9,-10.5),(2.1,9,7.5),0);bar=mm(cor,TY);obj('barra',bar,'nichel','bolt',BO)
pl=prisma([(-1.6,-13),(1.6,-13),(1.6,8),(-1.6,8)],-26,6,.5);cv=scatola((-2,-20,-10.8),(2.0,20,6.8),0);pl=bool_(pl,[scatola((-2.05,-20,-11),(2.05,20,6.6),0)]);pl.transform(Matrix(((0,1,0,48.6),(1,0,0,0),(0,0,1,-6),(0,0,0,1))));obj('forcella',mm(pl),'acciaio','bolt',BO)
st=bool_(conm(prisma([(48.5-15,-6-24),(48.5+15,-6-24),(48.5+15,-6+24),(48.5-15,-6+24)],-50,-46.6,1.),'nichel'),[conm(prisma([(48.5-10.2,-13.2),(48.5+10.2,-13.2),(48.5+10.2,1.2),(48.5-10.2,1.2)],-60,-40),'foro')]);st.transform(Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))));obj('riscontro',mm(st),None,'bolt',LOCK)
# schema del difetto: piastra bassa (cilindro), piastra alta (corpo), fori disallineati (esagerati)
SK=vuoto('schema');PB=vuoto('bassa',SK);PA=vuoto('alta',SK);XQ=[-16+8*i for i in range(5)];ORD=[3,1,4,0,2];GIO=.42;OFF=[0]*5
for k,i in enumerate(ORD): OFF[i]=-.62+.34*k     # scarto Y del foro alto: chi ha il piu piccolo tocca per primo
RQ=2.3
obj('pb',mm(bool_(conm(scatola((-23,-8,-9),(23,8,0),.5),'ottone'),[conm(forov(x,RQ+GIO,-12,3),'foro') for x in XQ])),None,'schema',PB,liscio=30)
obj('pa',mm(bool_(conm(scatola((-23,-8,.15),(23,8,9),.5),'piastraX'),[conm(forov(x,RQ+GIO,-3,12,OFF[i]),'piastraX') for i,x in enumerate(XQ)])),None,'schema',PA,liscio=30)
SQ=[];SKP=[]
for i,x in enumerate(XQ):
    a=vuoto('sd',SK);obj('sd',mm(torn([(0,RQ-.5),(.25,RQ),(10.75,RQ),(11,RQ-.3)]),Zup),'acciaio','schema',a);SQ.append(a)
    b=vuoto('sk',PB);obj('sk',mm(torn([(-8.8,RQ-.6),(-8,RQ),(-.25,RQ),(0,RQ-.35)]),Zup),'ottone','schema',b);SKP.append(b)
    g=tubo_cil(RQ+GIO+.16,RQ+GIO,9.0,9.14,64,.03);g.transform(Matrix.Translation((x,OFF[i],0))@Zup);obj('orlo',mm(g),'orloB' if 'orloB' in MAT else 'nichel','schema',PA)
# ================================================================= luci e camera
W=D.worlds.new('w');S.world=W;W.use_nodes=True;t=W.node_tree;n=t.nodes;Ln=t.links.new;bg=n['Background'];bg.inputs[0].default_value=(.0105,.0125,.0165,1)
b2=n.new('ShaderNodeBackground');lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');rp=n.new('ShaderNodeValToRGB')
Ln(tc.outputs['Generated'],sp.inputs[0]);Ln(sp.outputs[2],rp.inputs[0]);r=rp.color_ramp;r.elements[0].color=(.008,.009,.011,1);r.elements[1].color=(.9,.92,.95,1)
for p,v in ((.30,.012),(.37,.55),(.50,.45),(.60,.03),(.80,.05),(.9,.8)): e=r.elements.new(p);e.color=(v,v,v*1.04,1)
Ln(rp.outputs[0],b2.inputs[0]);Ln(lp.outputs['Is Glossy Ray'],mx.inputs[0]);Ln(bg.outputs[0],mx.inputs[1]);Ln(b2.outputs[0],mx.inputs[2]);Ln(mx.outputs[0],[q for q in n if q.type=='OUTPUT_WORLD'][0].inputs[0])
LUX=vuoto('LUX')
for p,sx,en,c in (((.2,-.5,1.5),.9,17,(1,1,1)),((-1.3,-1.1,.5),.6,11,(.85,.92,1)),((1.4,.5,.9),.7,20,(1,.95,.88)),((.3,-1.6,-.35),.8,5,(1,1,1)),((-.6,1.4,.9),.8,14,(.8,.9,1))):
    l=D.lights.new('a','AREA');l.size=sx;l.energy=en;l.color=c;o=D.objects.new('a',l);S.collection.objects.link(o);o.parent=LUX;o.location=p;o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
CAM=D.objects.new('camera',D.cameras.new('c'));S.collection.objects.link(CAM);S.camera=CAM;CAM.data.sensor_fit='HORIZONTAL';CAM.rotation_mode='QUATERNION';CAM.data.clip_start=.01;CAM.data.dof.use_dof=True
# ================================================================= regia
T1,T2,T3,T4,T5,T6,T7,T8,T9=[fr(i)-.06 for i in range(1,10)]
INI=((-78,-50,24),(2,0,1),44)
RIPR=[ # inizio, camera iniziale, camera finale (posizione mm, mira mm, focale), diaframma
 (0,INI,((-50,-44,20),(8,0,5),46),6),
 (2.42,((-6,-34,15),(9,0,6),50),((26,-36,12),(19,0,6),50),3.2),
 (T1,((20,-27,13),(13.8,0,7.2),50),((8,-26,11),(13.8,0,7.6),52),4),
 (T2,((2,-50,16),(13.8,0,8.2),46),((13,-44,12),(13.8,0,8),46),7),
 (7.35,((-22,-36,19),(12.5,0,6),46),((-18,-37,17),(12.5,0,6),48),6),
 (T3,((-22,-56,19),(3,0,4.5),44),((-6,-52,14),(8,0,5),44),7),
 (10.95,((12,-44,11),(13.8,0,5.2),46),((16,-42,9),(13.8,0,5.2),46),6),
 (T4,((3,-30,9.5),(9,0,6.3),50),((24,-30,9),(17,0,6.3),50),4),
 (13.75,((112,-92,58),(28,-17,-1),44),((104,-104,50),(28,-15,-2),44),14),
 (T5,((-4,-62,20),(8,0,-1.5),40),((6,-56,16),(10,0,-1),42),8),
 (17.1,((18,-23,9),(13.8,0,.2),50),((13,-20,7.5),(13.8,0,.3),54),4),
 (T6,((17,-25,8.5),(13.8,0,6.4),52),((13,-20,7.6),(13.8,0,6.5),56),4),
 (20.25,((-20,-38,18),(11,0,5.5),46),((-17,-39,16),(11,0,5.5),48),7),
 (T7,((46,-52,26),(13,0,6),44),((14,-62,20),(13,0,6),44),9),
 (23.05,((-22,-46,58),(0,0,2),44),((0,-20,72),(0,0,2),46),12),
 (T8,((30,-50,40),(1,0,1.5),44),((14,-56,34),(1,0,1.5),46),10),
 (T9,((-30,-54,30),(0,0,2.5),44),((-8,-62,26),(0,0,3),44),12),
 (33.3,((-90,-58,28),(2,0,1),44),INI,8)]
def sm(u): return u*u*(3-2*u)
def camera(t):
    i=max(k for k,s in enumerate(RIPR) if s[0]<=t+1e-6);t0,a,b,fs=RIPR[i];t1=RIPR[i+1][0] if i+1<len(RIPR) else NF/FPS;u=(t-t0)/(t1-t0);u=.35*u+.65*(1-(1-u)**2.2)
    if i in (0,17): u=(t-t0)/(t1-t0);u=u*u if i==0 else 1-(1-u)**2
    L=lambda p,q:np.array(p,float)*(1-u)+np.array(q,float)*u
    return L(a[0],b[0]),L(a[1],b[1]),a[2]*(1-u)+b[2]*u,fs,i
def colo(o,r=0,g=0): 
    for q in o.children: q.color=(max(0,min(1,r)),max(0,min(1,g)),0,1)
ACO=[T9+.10+.50*k for k in range(5)]   # istanti in cui ogni perno viene sistemato
def posa(f):
    t=f/FPS;p,m,fo,fs,i=camera(t);P=Vector(p)*U;Q=Vector(m)*U;CAM.location=P;CAM.rotation_quaternion=(Q-P).to_track_quat('-Z','Y');CAM.data.lens=fo;CAM.data.dof.focus_distance=(Q-P).length-.02;CAM.data.dof.aperture_fstop=fs*.42
    fu=i in (0,17);sch=i in (14,15,16);key=i in (5,6,7,8,9,10,11,12);solo=i in (9,10);boltv=i==8
    vis('fuori',fu);vis('x_',False);vis('sez',not fu and not sch and not solo);vis('spinaX',not fu and not sch and not solo);vis('spinaP',False);vis('perni',not sch and not solo);vis('chiave',key and t<17.2);vis('chiaveE',key and t>=17.2);vis('scarto',i==10);vis('linea',i in (3,4,6,7,11,12));vis('bolt',boltv);vis('schema',sch)
    xr=ease(t,.55,1.55) if i==0 else (1-ease(t,33.35,33.9) if i==17 else 0)
    for v in XV: v.default_value=xr
    # chiave e cilindro
    k=-40.
    if key: k=-34*(1-ease(t,T3+.05,11.75)) if t<11.8 else 0.
    bit=BIT2 if i in (11,12) else BIT;gi=0
    if i==8: gi=pi/2*ease(t,13.95,14.95)
    tr=lambda a,b:.020*abs(sin((t-a)*pi*5.2))*(1 if a<t<b else 0)
    if i==4: gi=tr(7.55,8.9)
    if i==12: gi=tr(20.45,21.5)
    SP.rotation_euler=(gi,0,0);CH.location=(k*U,0,0)
    if solo: CH.rotation_euler=(0,0,0);CH.location=(0,0,0)
    ap=3.0*ease(t,T1+.25,T1+.8)*(1-ease(t,T2-.02,T2+.35)) if i in (2,3) else 0       # perno tagliato in due
    su=6.2*(1-ease(t,T2+.05,T2+.75)) if i==3 else 0
    for j in range(5):
        b=fondo(j,k,bit) if key else RIP;top=b+LK[j]
        if i==3: d_=6.2*(1-ease(t,T2+.05+.09*j,T2+.55+.09*j));b+=d_;top+=d_
        g=ap if j==2 else ap*.0;KP[j].location=(XP[j]*U,0,(b-g*.35)*U);z=top+g*.65
        if gi>.3 or i==8: z=R+.02
        DP[j].location=(XP[j]*U,0,z*U);l=CAP-z-LD;ML[j].location=(XP[j]*U,0,(z+LD)*U);lung(ML[j],max(2.4,l))
        r=g_=0
        if i in (0,17): r=.55*xr
        if i==2 and j==2: r=.0
        if i==4: r=.9*ease(t,7.4,7.8)
        if i==5 or i==6: e=abs(top-R);g_=.75*(1-min(1,e/.12)) if t>11.45 else 0
        if i==7: g_=.75
        if i in (11,12): r=1. if j==2 else 0
        colo(DP[j],r,g_);colo(KP[j],r if i!=4 else 0,g_)
        ML[j].color=(0,0,0,1)
    LK_=(1,.22,.015) if i in (3,4,10,11,12) else (.03,.62,1.);LA.inputs[0].default_value=(*LK_,1)
    LN.scale=(max(.001,ease(t,T2+1.,T2+1.6)) if i==3 else 1,1,1)
    if i==6: vis('linea',t>11.5)
    if boltv: BO.location=(0,(-15.5*cos(math.radians(45)))*U*0+(15.5*(cos(math.radians(225)+gi)+cos(math.radians(45))))*U,0)
    # schema: la piastra bassa scorre finche un perno tocca
    if sch:
        if i==14: s_=.0;n_=0
        else:
            n_=sum(1 for a in ACO if t>a+.22);liv=[2*GIO+OFF[ORD[q]]+.62*0 for q in range(5)]
            L_=[max(0,2*GIO+OFF[q]) for q in ORD];s_=L_[0]*ease(t,T8+.35,T8+.95)
            for q in range(1,5): s_+=(L_[q]-L_[q-1])*ease(t,ACO[q-1]+.20,ACO[q-1]+.36)
            s_+=9*ease(t,ACO[4]+.22,ACO[4]+.62)
        PB.location=(0,-s_*U,0)
        for q in range(5):
            o_=ORD.index(q);su=ease(t,ACO[o_]-.02,ACO[o_]+.18) if i==16 else 0
            y=OFF[q]*.5 if i==14 else max(-GIO+OFF[q],min(OFF[q]*.5,GIO-s_ if su<.9 else 9))
            z=-4.2*(1-su)+.12*su;SQ[q].location=(XQ[q]*U,y*U,z*U);SKP[q].location=(XQ[q]*U,0,(-4.25*(1-su)-.0*su)*U)
            tocca=i==15 and o_==0 and t>T8+.9 or i==16 and (t>T9 and o_==0 or o_>0 and t>ACO[o_-1]+.34)
            colo(SQ[q],1 if tocca and su<.5 else 0,1 if su>=.5 else 0)
    lx=1.0 if not boltv else 1.6
    LUX.location=Q if not fu else (0,0,0);LUX.scale=(lx,)*3
    for o in LUX.children: pass
def ancore():
    v=lambda x,y,z:Vector((x,y,z))*U
    return {'linea':v(26,-1.75,R),'tacca':v(XP[2],-1,RAD(BIT[2])+.19),'perno3':v(XP[2],-1.4,R+.2),'schema':v(XQ[3],OFF[3],9)}
def proietta():
    from bpy_extras.object_utils import world_to_camera_view as w
    bpy.context.view_layer.update();return {k:[round(w(S,CAM,p).x,5),round(1-w(S,CAM,p).y,5)] for k,p in ancore().items()}
def imposta(larg=720,camp=28):
    r=S.render;r.engine='CYCLES';y=S.cycles;y.device='CPU';y.samples=camp;y.use_adaptive_sampling=True;y.adaptive_threshold=.03;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE'
    y.max_bounces=6;y.diffuse_bounces=2;y.glossy_bounces=4;y.transmission_bounces=2;y.transparent_max_bounces=16;y.caustics_reflective=False;y.caustics_refractive=False;y.sample_clamp_indirect=4
    r.resolution_x=larg;r.resolution_y=larg*16//9;r.resolution_percentage=100;r.use_persistent_data=True;r.fps=FPS;r.image_settings.file_format='PNG';r.image_settings.compression=20
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.2
def scatta(F,dest):
    os.makedirs(dest,exist_ok=True)
    for f in F: t=time.time();posa(f);S.render.filepath=f'{dest}/f{f:04d}.png';bpy.ops.render.render(write_still=True);print('FOTOGRAMMA',f,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='render': imposta(*[int(x) for x in a[4:6]]);scatta(range(int(a[1]),int(a[2])),a[3])
    if a[0]=='lista': imposta(int(a[3]),int(a[4]));scatta([int(x) for x in a[1].split(',')],a[2])
    if a[0]=='ancore':
        imposta();R_=[]
        for f in range(NF): posa(f);R_.append(proietta())
        json.dump(R_,open(a[1],'w'))
