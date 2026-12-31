"""Ascensore: cosa succede se si spezzano i cavi. Misure in metri. Uso:
 python scena.py render INIZIO FINE CARTELLA [larghezza campioni] | lista f1,f2 CARTELLA larghezza campioni | ancore file.json
Guide a T da 89x62x16 mm; cuneo e gioco dalla guida esagerati (angolo reale piu piccolo, gioco reale 2-3 mm)."""
import sys,os;_q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_q,os.path.join(_q,'..','..','comune')]
bpy_vuoto=__import__('bpy');bpy_vuoto.ops.wm.read_factory_settings(use_empty=True)
from scena_base import *
FPS=30;V=Voce(_q);T=[V.t(i) for i in range(len(V.V))];w=V.p;DUR=V.V[-1]['t1']+.9;NF=int(round(DUR*FPS/60))*60;DUR=NF/FPS
# ================================================================= materiali
attivo('acciaio',(.58,.60,.63),1,.24);attivo('fune',(.50,.52,.55),1,.34);attivo('cuneo',(.80,.56,.26),1,.26);attivo('leva',(.46,.49,.53),1,.3);attivo('peso',(.80,.56,.26),1,.26)
nuovo_mat('guida',(.42,.44,.47),1,.30);nuovo_mat('telaio',(.10,.115,.14),.6,.42);nuovo_mat('blocco',(.30,.33,.38),.75,.40);nuovo_mat('muro',(.040,.046,.056),0,.8);nuovo_mat('solaio',(.075,.083,.098),0,.7)
nuovo_mat('ghisaS',(.12,.13,.15),.7,.45);nuovo_mat('manichino',(.62,.60,.57),0,.5,.15);nuovo_mat('legno',(.30,.175,.085),0,.55);nuovo_mat('legnoS',(.17,.098,.05),0,.6);nuovo_mat('ferro',(.10,.105,.115),.9,.45);attivo('denti',(.14,.145,.155),.9,.4);nuovo_mat('nerol',(.02,.02,.023),0,.4,.4);nuovo_mat('corda',(.45,.34,.20),0,.8)
nuovo_mat('cabP',(.45,.47,.50),.9,.35);raggiX('cabX','cabP',1.,BLU,.55);raggiX('porteX','cabP',1.,BLU,.22)
luce('led',(.75,.88,1),3.2);luce('piano',(.55,.75,1),1.1);luce('scintilla',(1,.42,.08),14);luce('lampo',(1,.72,.35),18)
# ================================================================= geometria
def sc(a,b,mat,gr,par=None,w_=.004): return obj(gr,scatola(a,b,w_,2),mat,gr,par)
def cz(r,z0,z1,x=0,y=0,n=40,s=.002): return tf(cil(r,z0,z1,n,s),XaZ,Tr(x,y))
def cy(r,y0,y1,x=0,z=0,n=64,s=.002): return tf(cil(r,y0,y1,n,s),XaY,Tr(x,0,z))
def fune(r,l,passo=.10,n=24,dz=.006):
    """fune a 6 trefoli dal punto 0 verso +Z"""
    k=max(2,int(l/dz));return anelli([[( (r*(1+.13*cos(6*(2*pi*j/n-2*pi*z/passo))))*cos(2*pi*j/n),(r*(1+.13*cos(6*(2*pi*j/n-2*pi*z/passo))))*sin(2*pi*j/n),z) for j in range(n)] for z in np.linspace(0,l,k)])
ZF,ZT=-26.,13.
# vano: muro di fondo e laterali, solai, luci di piano
G0='vano'
sc((-1.75,1.62,ZF),(1.75,1.72,ZT),'muro',G0);sc((-1.75,-.95,ZF),(-1.65,1.62,ZT),'muro',G0);sc((1.65,-.95,ZF),(1.75,1.62,ZT),'muro',G0)
for k in range(13):
    z=ZF+1.6+3.2*k
    sc((-1.65,1.50,z-.16),(1.65,1.62,z+.16),'solaio',G0,None,.01)
    for s in (-1,1): a,b=sorted((s*1.65,s*1.58));sc((a,-.95,z-.16),(b,1.5,z+.16),'solaio',G0,None,.01);a,b=sorted((s*1.58,s*1.570));sc((a,-.80,z-.012),(b,1.35,z+.012),'piano',G0,None,0)
# guide a T con staffe
def guidaT(s):
    P=[(.926,-.008),(.984,-.008),(.984,-.0445),(.995,-.0445),(.995,.0445),(.984,.0445),(.984,.008),(.926,.008)]
    m=prisma([(x*s,y) for x,y in P],ZF,ZT);return tf(m,XaZ)
for s in (-1,1):
    obj('guida',guidaT(s),'guida','guide',None,liscio=20)
    for k in range(24):
        z=ZF+.8+1.6*k;a,b=sorted((s*.995,s*1.66));sc((a,-.075,z-.05),(b,.075,z+.05),'telaio','guide',None,.004)
# cabina e arcata
CAR=vuoto('CAR');Wc,Dc,Hc=.78,.70,2.25
for a,b in (((-Wc,Dc-.03,0),(Wc,Dc,Hc)),((-Wc,-Dc,0),(-Wc+.03,Dc-.03,Hc)),((Wc-.03,-Dc,0),(Wc,Dc-.03,Hc)),((-Wc,-Dc,Hc),(Wc,Dc,Hc+.06))): sc(a,b,'cabX','cab',CAR,.012)
sc((-.45,-Dc-.025,.02),(-.004,-Dc,2.1),'porteX','cab',CAR,.006);sc((.004,-Dc-.025,.02),(.45,-Dc,2.1),'porteX','cab',CAR,.006)
sc((-Wc,-Dc,-.05),(Wc,Dc,0),'telaio','cabF',CAR,.008);obj('corr',tf(cil(.018,-.6,.6,24),Tr(0,Dc-.09,.95)),'acciaio','cabF',CAR)
for y in (-.35,.35): sc((-.5,y-.03,Hc-.012),(.5,y+.03,Hc-.002),'led','cabF',CAR,0)
for s in (-1,1):
    a,b=sorted((s*.80,s*.86))
    for y in (-.09,.05): sc((a,y,-.18),(b,y+.04,2.72),'telaio','arcata',CAR,.006)
    for z in (-.10,2.62):
        for y in (-.055,.055): obj('rullo',tf(cil(.045,-.018,.018,40,.004),Matrix.Rotation(pi/2,4,'Z')@Matrix.Rotation(0,4,'X'),Tr(s*.952,y*1.0+(.0 if y>0 else 0),z)) if 0 else tf(cil(.046,-.02,.02,40,.004),Tr(s*.955,y,z)),'nerol','arcata',CAR)
        a2,b2=sorted((s*.85,s*.93));sc((a2,-.11,z-.012),(b2,.11,z+.0),'telaio','arcata',CAR,.002)
for y in (-.10,.045): sc((-.88,y,2.56),(.88,y+.055,2.72),'telaio','arcata',CAR,.006)
sc((-.88,-.16,-.20),(.88,.16,-.055),'telaio','arcata',CAR,.008)
sc((-.24,-.085,2.70),(.24,.085,2.735),'acciaio','attacco',CAR,.004)
NX=5;XF=[-.17+.085*i for i in range(NX)];RF=.0085;ATT=2.96     # attacco delle funi
for x in XF:
    obj('tir',cz(.010,2.70,2.93,x),'acciaio','attacco',CAR);obj('dado',cz(.021,2.735,2.755,x,0,6),'acciaio','attacco',CAR);obj('bus',tf(tornio([(2.86,.010),(2.875,.020),(2.94,.017),(ATT,.010)],32),XaZ,Tr(x)),'acciaio','attacco',CAR)
    mo=tubo([(.019*cos(q*pi/9),.019*sin(q*pi/9),2.757+.085*q/126) for q in range(127)],.0036,8,1);tf(mo,Tr(x));obj('mol',mo,'acciaio','attacco',CAR)
# funi: tratto vicino (dettaglio) sulla cabina, tratto lontano fisso al mondo
_fn=fune(RF,3.);FV=[obj('fv',_fn.copy(),'fune','funi',CAR,(x,0,ATT)) for x in XF];_fl=fune(RF,1.,.10,12,.05);FL=[obj('fl',_fl.copy(),'fune','funiL',None,(x,0,0)) for x in XF]
import random;rr=random.Random(4);MZ=[];ALTO=[]
for i,x in enumerate(XF):  # moncone che si arriccia e capo superiore sfrangiato
    a=rr.random()*6.28;d=(cos(a),sin(a)*.6);P=[(0,0,0),(0,0,.22),(d[0]*.05,d[1]*.05,.42),(d[0]*.17,d[1]*.17,.56+.06*rr.random()),(d[0]*.33,d[1]*.33,.55),(d[0]*.44,d[1]*.40,.44)]
    L=[tubo(P,RF,12,10)];e=Vector(P[-1]);t_=(e-Vector(P[-2])).normalized()
    for k in range(6): q=t_+Vector((rr.uniform(-.5,.5),rr.uniform(-.5,.5),rr.uniform(-.5,.5)));L.append(tubo([e-t_*.01,e+q*.03,e+q*.055+Vector((0,0,-.012))],.0024,6,4))
    MZ.append(obj('monc',unisci(L),'fune','monconi',CAR,(x,0,ATT)))
    L=[tf(_fn.copy(),Tr(0,0,.05))]
    for k in range(6): q=Vector((rr.uniform(-.6,.6),rr.uniform(-.6,.6),-1));L.append(tubo([(0,0,.06),tuple(q*.03+Vector((0,0,.03))),tuple(q*.06+Vector((0,0,.02)))],.0024,6,4))
    ALTO.append(obj('capo',unisci(L),'fune','capi',None,(x,0,0)))
# limitatore di velocita: ruota, masse centrifughe, corona dentata fissa
ZG=11.;RG=.16;XG=.90+RG;YG=-.30;REG=vuoto('REG',None,(XG,YG,ZG));RUO=vuoto('RUO',REG)
def raggera(r0,r1,n,larg): return [prisma([(r0*cos(a)-larg*sin(a)*q,r0*sin(a)+larg*cos(a)*q) for q in (-1,1)]+[(r1*cos(a)-larg*.6*sin(a)*q,r1*sin(a)+larg*.6*cos(a)*q) for q in (1,-1)],-.007,.007,.002) for a in [2*pi*k/n for k in range(n)]]
ru=tornio([(-.016,.140),(-.016,RG+.012),(-.012,RG+.013),(-.004,RG-.002),(.004,RG-.002),(.012,RG+.013),(.016,RG+.012),(.016,.140)],128,True)
obj('ruota',tf(unisci([ru]+raggera(.03,.143,5,.013)+[cil(.034,-.018,.018,48)]),XaY),'acciaio','reg',RUO);obj('perno',cy(.014,-.075,.09),'ghisaS','reg',REG)
NT=24;R0,R1=.122,.136
P=[];
for k in range(NT): a=2*pi*k/NT;b=2*pi/NT;P+=[(R0,a),(R0,a+b*.10),(R1,a+b*.16),(R1,a+b*.55),(R1-.004,a+b*.75)]
den=anelli([[(x,r*cos(a),r*sin(a)) for r,a in P] if q else [(x,.152*cos(a),.152*sin(a)) for r,a in P] for x,q in ((-.012,1),(.012,1),(.012,0),(-.012,0))],True)
COR=obj('corona',tf(den,XaY,Tr(0,-.036,0)),'denti','reg',REG,liscio=20)
MAS=[]
for k in range(2):  # massa: arco incernierato con dente che aggancia la corona
    B=vuoto('B',RUO);B.rotation_euler=(0,pi*k,0);piv=vuoto('piv',B,(.078,-.036,0));A_=np.linspace(0.16,2.35,26)
    ex=[(.104*cos(a)-.078,.104*sin(a)) for a in A_];it=[((.060-.012*sin(a*1.3))*cos(a)-.078,(.060-.012*sin(a*1.3))*sin(a)) for a in A_[::-1]]
    c=A_[-1];g=[(.104*cos(c)-.078,.104*sin(c)),(.1175*cos(c+.02)-.078,.1175*sin(c+.02)),(.1165*cos(c+.13)-.078,.1165*sin(c+.13)),(.096*cos(c+.16)-.078,.096*sin(c+.16))]
    m=prisma([(z,x) for x,z in ex+g+it],-.010,.010,.0025);MAS.append(piv);obj('massa',tf(m,XaY),'peso','reg',piv);obj('per',cy(.0085,-.016,.016,.012,.012,24),'acciaio','reg',piv)
MOL=obj('molR',tf(tf(molla(.007,.0016,11,.07,8),Tr(-.035)),XaY@Matrix.Identity(4)) if 0 else tf(molla(.007,.0016,11,.07,8),Tr(-.035,-.036,.0)),'acciaio','reg',RUO)
sc((XG-.19,YG+.05,ZG-.30),(XG+.19,YG+.075,ZG+.02),'ghisaS','regB',None,.01);
_zs=(ZG-.36,ZG-.30)
for x0,x1,y0,y1 in ((-1.6,1.9,YG+.035,1.6),(-1.6,1.9,-1.2,YG-.035),(-1.6,.90-.035,YG-.035,YG+.035),(.90+.035,.90+2*RG-.035,YG-.035,YG+.035),(.90+2*RG+.035,1.9,YG-.035,YG+.035)): sc((x0,y0,_zs[0]),(x1,y1,_zs[1]),'solaio','regP',None,0)
for s in (-1,1): sc((XG+s*.150-.012,YG-.044,ZG-.30),(XG+s*.150+.012,YG+.06,ZG-.05),'ghisaS','regB',None,.004)
# fune del limitatore (dettaglio a passi di 1 m: scorre con la cabina)
RS=.0055;GF=vuoto('GF');_g=fune(RS,1.,.10,16,.008);GL=[]
for k in range(int(ZF),int(ZG)+16): GL.append(obj('gl',_g if k>int(ZF) else _g,'fune','gfune',GF,(.90,YG,k)))
GR_=vuoto('GR');GRL=[obj('gr',_g,'fune','gfuneR',GR_,(.90+2*RG,YG,k)) for k in range(int(ZF)-16,int(ZG)+2)]
SEG=obj('arco',tubo([(.90+RG-RG*cos(a),YG,ZG+RG*sin(a)) for a in np.linspace(0,pi,40)],RS,12,1),'fune','gfuneA')
# paracadute: blocco rastremato, cunei, leva, tiranti (lato +X e copia -X)
TAG=.17;H0,H1=-.47,-.205;GIOCO=.0085;LCU=.155;SPC=.030
def paraca(s):
    x0,x1=sorted((s*.862,s*.982));yb=lambda z:.008+GIOCO+SPC-(z-H0)*TAG*1.0+.0
    # faccia interna inclinata: si stringe verso l'alto
    pr=[];zt=H1
    for q in (-1,1): pr.append(prisma([(q*(yb(H0)+.004),H0),(q*.092,H0),(q*.092,zt),(q*(yb(zt)+.004),zt)],x0,x1,.003))
    obj('blocco',unisci(pr),'blocco','parac',CAR,liscio=25);sc((x0,-.092,zt),(x1 if s<0 else .922,.092,zt+.022),'blocco','parac',CAR,.003) if s>0 else sc((-.922,-.092,zt),(x1,.092,zt+.022),'blocco','parac',CAR,.003)
    C=[]
    for q in (-1,1):
        f=lambda z:.008+GIOCO+SPC-(z-H0)*TAG
        z0=H0-.012;m=prisma([(q*(.008+GIOCO),z0),(q*(f(z0)-.0002),z0),(q*(f(z0+LCU)-.0002),z0+LCU),(q*(.008+GIOCO),z0+LCU)],x0+.008*(1 if s>0 else 0)+.004,x1-.004,.0022)
        # righe zigrinate sulla faccia che morde
        o=obj('cuneo',m,'cuneo','cunei',CAR);C.append((o,q))
    return C
CUN=paraca(1)+paraca(-1)
YP=.24;ZL=-.545;LEV=[]
for s in (-1,1):
    L=vuoto('L',CAR,(0,YP,ZL));LEV.append(L);x=s*.895
    m=prisma([(-.56,-.013),(-.56,.013),(-.30,.019),(0,.026),(.03,.02),(.03,-.02),(0,-.026),(-.30,-.019)],x-.007,x+.007,.003);obj('leva',m,'leva','leve',L)
    if s>0: obj('mors',tf(cil(.012,-.020,.020,24),Tr(.898,-.54,0)),'leva','leve',L);obj('mors2',tf(cz(.0125,-.045,.045),Tr(.90,-.54,0)),'leva','leve',L)
    sc((x-.03,YP-.03,ZL-.03),(x+.03,YP+.03,-.19),'telaio','leveF',CAR,.004) if 0 else sc((x-.012-.03*0,YP-.022,ZL+.03),(x+.012,YP+.022,-.19),'telaio','leveF',CAR,.003)
obj('albero',tf(cil(.013,-.93,.93,32),Tr(0,YP,ZL)),'leva','leve',CAR)
TIR=[]
for s in (-1,1):
    B=vuoto('tz',CAR);TIR.append(B);x=s*.895;obj('trav',tf(cil(.007,-.055,.055,20),Matrix.Rotation(pi/2,4,'Z'),Tr(x,0,ZL)),'leva','leve',B)
    for q in (-1,1): obj('tir',cz(.0055,ZL,H0-.006,x,q*.034),'leva','leve',B)
# contrappeso, macchina
CW=vuoto('CW')
sc((-.62,1.10,0),(-.55,1.24,2.8),'telaio','cw',CW);sc((.55,1.10,0),(.62,1.24,2.8),'telaio','cw',CW);sc((-.62,1.10,2.8),(.62,1.24,2.95),'telaio','cw',CW)
for k in range(15): sc((-.54,1.09,.08+.15*k),(.54,1.25,.08+.15*k+.142),'blocco','cw',CW,.006)
# manichino (metaball)
def persona(nome,cap=False):
    mb=D.metaballs.new(nome);mb.resolution=.022;mb.render_resolution=.022;mb.threshold=.35
    def pt(p,r): e=mb.elements.new();e.co=p;e.radius=r
    def seg(a,b,r0,r1,n=9):
        for k in range(n): u=k/(n-1);pt([a[j]*(1-u)+b[j]*u for j in range(3)],(r0*(1-u)+r1*u)*1.55)
    pt((0,0,1.62),.165);pt((0,-.012,1.55),.13);pt((0,-.005,1.69),.15);seg((0,0,1.47),(0,0,1.40),.05,.06,3)
    seg((-.13,0,1.36),(.13,0,1.36),.075,.075,7);seg((0,0,1.30),(0,0,1.02),.125,.105,7);seg((-.07,0,.96),(.07,0,.96),.10,.10,4)
    for s in (-1,1):
        seg((s*.085,0,.90),(s*.095,-.01,.50),.078,.055);seg((s*.095,-.01,.50),(s*.10,.01,.09),.054,.036);seg((s*.10,.0,.045),(s*.11,-.13,.035),.040,.032,5)
        if cap and s>0: seg((s*.20,0,1.36),(s*.40,-.05,1.52),.050,.040);seg((s*.40,-.05,1.52),(s*.44,-.10,1.80),.038,.028);pt((s*.445,-.11,1.86),.062)
        else: seg((s*.20,0,1.36),(s*.255,.02,1.10),.050,.040);seg((s*.255,.02,1.10),(s*.25,-.06,.86),.038,.028);pt((s*.25,-.075,.80),.062)
    o=D.objects.new(nome,mb);S.collection.objects.link(o);bpy.context.view_layer.update();me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));D.objects.remove(o);return me
OM=obj('uomo',persona('u1'),'manichino','uomo',CAR,(.10,.12,0),liscio=80);OM.rotation_euler=(0,0,.35)
# ----------------------------------------------------------------- Otis 1854
OX=40.;OT=vuoto('OT',None,(OX,0,0));PL=vuoto('PL',OT)
def tavola(a,b,mat='legno',par=OT,w_=.008): return sc((a[0],a[1],a[2]),(b[0],b[1],b[2]),mat,'otis',par,w_)
for s in (-1,1):   # montanti con cremagliera
    a,b=sorted((s*1.02,s*1.20));tavola((a,-.10,-3),(b,.10,6),'legnoS')
    P=[];p_=.12
    for k in range(75): z=-3+p_*k;P+=[(s*1.018,z+.001),(s*.965,z+.106),(s*1.02,z+.1185)]
    obj('crem',tf(prisma([(1.03*s,-3)]+P+[(1.03*s,6)],-.035,.035),Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))),'denti','otisC',OT,liscio=20)
for k in range(9): tavola((-.86,-.62+.140*k,-.045),(.86,-.62+.140*k+.134,0),par=PL)
for y in (-.45,.40): tavola((-.86,y,-.14),(.86,y+.09,-.045),'legnoS',PL)
for s in (-1,1): a,b=sorted((s*.86,s*.93));tavola((a,-.06,-.14),(b,.06,2.42),'legnoS',PL)
tavola((-.93,-.07,2.42),(.93,.07,2.54),'legnoS',PL)
FOG=[]
arco=[]
BAL=vuoto('BAL',PL,(0,0,2.60))
for k in range(4):  # balestra da carro
    l=.80-.17*k;arco.append(prisma([(x,.16*(1-(x/.80)**2)+.013*(k)+(0)) for x in np.linspace(-l,l,31)]+[(x,.16*(1-(x/.80)**2)+.013*k+.011) for x in np.linspace(l,-l,31)],-.032,.032,.0015))
BALo=obj('bal',tf(unisci(arco),Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))),'acciaio','otis',BAL)
DENT=[]
for s in (-1,1):
    d=vuoto('d',PL,(0,0,2.60));m=prisma([(s*.72,-.022),(s*.93,-.022),(s*.985,-.018),(s*.93,.026),(s*.72,.022)],-.03,.03,.003);obj('nott',tf(m,Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))),'cuneo','otisN',d);DENT.append((d,s))
obj('cordaS',tf(fune(.017,3.6,.13,20,.012),Tr(0,0,0)),'corda','otisF',OT);CSU=GR['otisF'][0];obj('cordaG',tubo([(0,0,0),(0,0,.14),(.03,0,.26),(.10,.02,.33),(.17,.03,.27)],.017,14,8),'corda','otisG',BAL,(0,0,.17))
OT1=obj('elisha',persona('u2',True),'manichino','otis',PL,(-.10,-.05,0),liscio=80);OT1.rotation_euler=(0,0,-.15)
cil_=[tf(tornio([(0,.175),(.012,.178),(.018,.108),(.20,.112),(.205,.105)],56),XaZ)];h=obj('cilindro',cil_[0],'nerol','otis',OT1,(0,-.005,1.755));h.rotation_euler=(.06,0,0)
for a,b in (((.38,.10,0),(.74,.46,.34)),((.42,.13,.34),(.68,.39,.58))): tavola(a,b,'legno',PL,.012)
nuovo_mat('folla',(.035,.040,.050),0,.6);_f=persona('folla')
for x,y,z,a in ((-1.05,-1.75,-1.86,.1),(-.55,-2.05,-1.72,-.1),(-.02,-1.80,-1.90,.2),(.50,-2.05,-1.75,0),(1.02,-1.80,-1.84,-.2),(-.30,-2.45,-1.95,.1),(.78,-2.50,-1.97,-.1),(-.85,-2.60,-1.93,.15)):
    o=obj('folla',_f,'folla','otis',OT,(x,y,z),liscio=80);o.rotation_euler=(0,0,pi+a)
# citta di vetro: grattacieli ai raggi X con gli ascensori accesi
CX=90.
nuovo_mat('vetroc',(.10,.13,.17),.5,.25);raggiX('torre','vetroc',1.,BLU,.55);nuovo_mat('pianoc',(.16,.19,.24),.3,.5);luce('vano_l',(.02,.62,1),1.3);luce('cabL',(1,.30,.03),7);rc=random.Random(12);ASC=[]
for ix in range(-4,5):
    for iy in range(4):
        x=CX+ix*2.25+rc.uniform(-.3,.3)+(iy%2)*.9;y=iy*2.6+rc.uniform(-.3,.3);l=rc.uniform(1.15,1.75);h=rc.uniform(4.5,9)+iy*2.2+4.5*math.exp(-(ix/1.6)**2)*(iy>0)
        if iy==0: h*=.55
        sc((x-l/2,y-l/2,-3),(x+l/2,y+l/2,h),'torre','citta',None,.02);n=int((h+3)/.42)
        obj('pian',unisci([scatola((x-l*.47,y-l*.47,-3+.42*k),(x+l*.47,y+l*.47,-3+.42*k+.045),0,0) for k in range(1,n)]),'pianoc','citta',None,liscio=0)
        if h>7: obj('gug',tf(cil(.03,h,h+l*1.1,10),XaZ,Tr(x,y)),'telaio','citta')
        for q in ((-.22,.22) if l>1.4 else (0,)):
            sc((x+q*l-.02,y-l*.5-.02,-3),(x+q*l+.02,y-l*.5,h-.1),'vano_l','citta',None,0);o=obj('cabc',scatola((-.085,-.05,0),(.085,.02,.27),0,0),'cabL','citta',None,(x+q*l,y-l*.5-.03,0),liscio=0);ASC.append((o,-2.6,h-.6,rc.random()*9,rc.uniform(1.6,3.)))
# scintille
RND=random.Random(8);_s=tf(cil(.0016,-.02,.02,6,0),Matrix.Identity(4));SCI=[]
for k in range(110): o=obj('sci',_s,'scintilla','sci',None,liscio=0);o.rotation_mode='QUATERNION';SCI.append((o,RND.random(),RND.random(),RND.random(),RND.random(),k%4))
LAM=[obj('lam',tf(tornio([(-.001,1e-4),(0,.02),(.001,1e-4)],12)),'lampo','lam',CAR,(x,0,ATT+.5),liscio=0) for x in XF]
# ================================================================= luci, camera
mondo(.8)
FAR=[((-2.2,-3.2,2.6),1.6,190,(1,1,1)),((2.4,-2.6,.4),1.4,95,(.8,.89,1)),((-1.2,-.2,3.6),.8,60,(1,.95,.88)),((1.3,.9,2.2),.9,70,(.7,.85,1))]
SOT=[((-1.5,-.9,-.55),.8,24,(1,1,1)),((-.75,-.05,-.12),.25,5,(1,.97,.93)),((-.35,.9,-.8),.6,14,(.7,.85,1)),((-.5,-.35,-.9),.5,9,(.9,.95,1))]
LUX=faretti(FAR);LUS=faretti(SOT);CAM=camera(.02)
# ================================================================= regia
CUT=.34;G_=9.81
def caduta(tau,t1,t2):
    """spazio percorso: caduta libera fino a t1, frenata costante fino a t2"""
    if tau<=0: return 0,0
    if tau<t1: return .5*G_*tau**2,G_*tau
    v=G_*t1;u=min(tau,t2)-t1;a=v/(t2-t1);return .5*G_*t1**2+v*u-.5*a*u*u,v-a*u
F1,F2=1.15,1.95
SNAP=w(2,'all')-.05
TAG4=w(3,'spinning')-.22         # stacco sulla ruota
LOCK=w(4,'lock')              # la massa aggancia
STOP=w(5,'stops')
YAN=w(6,'yanks');MOR=w(6,'rails')-.05
JAM=w(7,'tighter')
OTC=w(8,'cut')+.02
SKY=w(9,'and')-.05;CX=90.
SH=[ # inizio, (camera, mira, focale), (camera, mira, focale), f, segue la cabina
 (0,((-1.75,-3.9,3.0),(0,0,.95),41),((-1.05,-2.75,2.05),(0,0,1.02),43),6,1),
 (T[1],((-.95,-1.25,4.05),(0,0,3.02),42),((.55,-1.35,3.75),(0,0,3.06),46),3,1),
 (T[2],((-.8,-1.55,4.30),(0,0,2.95),40),((-.7,-1.45,4.20),(0,0,2.95),40),4,1),
 (T[3],((2.05,-3.75,1.9),(.42,0,.95),42),((1.75,-3.55,1.2),(.45,0,.95),42),5,1),
 (TAG4,((XG-.42,YG-.78,ZG+.16),(XG,YG,ZG-.05),50),((XG-.22,YG-.70,ZG+.12),(XG,YG,ZG-.045),50),5,0),
 (T[4],((XG-.12,YG-.58,ZG+.05),(XG,YG,ZG-.03),50),((XG+.05,YG-.53,ZG+.03),(XG,YG,ZG-.025),52),5,0),
 (T[5],((.30,-1.30,-.80),(.86,-.14,-.52),46),((.40,-1.18,-.70),(.86,-.14,-.53),48),4,1),
 (T[6],((.26,-.20,-.44),(.90,0,-.405),54),((.32,-.05,-.40),(.90,0,-.395),58),4,1),
 (T[7],((.22,-.42,-.52),(.92,0,-.42),46),((-.32,-1.85,-.72),(.56,0,-.10),40),4,1),
 (T[8],((OX-1.35,-4.35,.35),(OX,0,.95),42),((OX+.55,-3.15,.95),(OX,0,1.12),40),6,0),
 (T[9],((OX+.30,-1.25,2.35),(OX+.72,0,2.46),44),((OX-.05,-2.1,1.85),(OX+.25,0,1.98),42),5,0),
 (SKY,((CX-1.8,-11.5,1.0),(CX,0,4.3),30),((CX+1.4,-14.2,8.0),(CX,0,4.9),30),9,0)]
SKY_=0
sm=lambda u:u*u*(3-2*u)
def quale(t): return max(k for k,s in enumerate(SH) if s[0]<=t+1e-6)
def stato(t,i):
    """quota e velocita della cabina, alzata dei cunei 0-1, angolo massa 0-1, scorrimento della fune sottile"""
    z=v=0;al=ma=0;fr_=None
    if i==0:
        s,v=caduta(t-CUT,F1,F2);z=-s-.5*min(t,CUT);al=ease(t,CUT+F1-.10,CUT+F1+.06)
    elif i==2: s,v=caduta(t-SNAP,9,10);z=-s
    elif i==3: v=.55;z=-1.6-(t-T[3])*v
    elif i==4: z=-3-(t-TAG4)*.55
    elif i==5:   # si calcola solo la ruota
        a=T[4];z=-4
    elif i==6: v=.60;z=-6-(t-T[5])*v if t<STOP else -6-(STOP-T[5])*v-(.085*ease(t,STOP,STOP+.9));al=.55*ease(t,STOP,STOP+.9)
    elif i==7: z=-8.;al=.02+.98*ease(t,YAN-.05,MOR+.05)
    elif i==8:
        al=1;d=JAM-T[7]+.55;u=min(1,(t-T[7])/d);z=-10-1.5*(1-(1-u)**2);v=3.0/d*(1-u)
    return z,v,al
ANG=lambda t:0
def ruota(t,i):
    """angolo della ruota del limitatore e apertura delle masse"""
    if i==4: return (t-TAG4)*3.4,.04+.05*sin((t-TAG4)*3)
    if i==5:
        d=LOCK-T[4];u=min(t,LOCK)-T[4];th=4.0*u+.5*(15.-4.)/d*u*u
        ap=.08+.92*ease(t,LOCK-.62*d,LOCK-.03);
        # la ruota si ferma con il gancio nel dente
        N=4.0*d+.5*11*d;fin=round((N-FASE)/(2*pi/NT))*(2*pi/NT)+FASE;return th*(fin/N),ap
    return 0,.05
FASE=0.
def posa(f):
    t=max(0,f/FPS);i=quale(t);t0,a,b,fs,seg=SH[i];t1=SH[i+1][0] if i+1<len(SH) else DUR;u=min(1,(t-t0)/(t1-t0));u=.80*u+.20*(1-(1-u)**2.2)
    L=lambda p,q:np.array(p,float)*(1-u)+np.array(q,float)*u
    z,v,al=stato(t,i);P=L(a[0],b[0]);M=L(a[1],b[1]);fo=a[2]*(1-u)+b[2]*u
    if seg:
        zc=z
        if i==0:   # la camera resta indietro e poi recupera
            zc=-caduta(t-CUT-.10,F1,F2+.12)[0]-.5*min(t,CUT)
            sc_=.022*max(0,1-abs(t-CUT-F1-.3)/.45);P=P+np.array((sin(t*71),0,cos(t*83)))*sc_
        if i==2: zc=z*.10
        if i==6: zc=stato(t,6)[0]
        P=P+np.array((0,0,zc));M=M+np.array((0,0,zc if i!=2 else z*.45))
    if i==9: k=.012*max(0,1-abs(t-OTC-.16)/.12);P=P+np.array((0,0,k*sin(t*90)))
    guarda(CAM,P,M,fo,fs)
    sky=i==11;ot=i>=9;reg=i in (4,5)
    for g in ('vano','guide','cab','cabF','arcata','attacco','uomo','parac','cunei','leve','leveF','cw'): vis(g,not ot and not (reg and g!='vano' and g!='guide'))
    for g in ('reg','regB','gfuneA'): vis(g,not ot)
    vis('regP',reg);vis('guide',not ot and not reg)
    vis('gfune',not ot);vis('gfuneR',not ot);[vis(g,ot and not sky) for g in ('otis','otisC','otisN','otisF','otisG')];vis('citta',sky)
    if sky:
        for o,z0,z1,fa,pe in ASC: q=((t+fa)/pe)%2;q=q if q<1 else 2-q;o.location.z=z0+(z1-z0)*sm(q)
    CAR.location=(0,0,z);CW.location=(0,0,-17)
    # funi principali
    tg=CUT if i==0 else SNAP if i==2 else (99 if i<2 else -1)
    rit=[.0,.05,.02,.08,.035]
    for k in range(NX):
        tk=tg+rit[k];rotta=t>=tk;zt=ATT+.50
        g=0
        if i==1:
            s_=w(1,'any')-.10;g=ease(t,s_,s_+.3) if k==2 else 0
        FV[k].hide_render=ot or reg or rotta;MZ[k].hide_render=ot or reg or not rotta;FL[k].hide_render=ot or reg or rotta;ALTO[k].hide_render=ot or reg or not rotta or t>tk+.9
        for o in (FV[k],FL[k]): colo(o,0,g)
        FL[k].location=(XF[k],0,z+ATT+3.0);FL[k].scale=(1,1,max(.01,ZT-(z+ATT+3.0)))
        if i==1 and k!=2:  # le altre funi si allentano e spariscono dal carico
            s_=w(1,'any')-.10;e=ease(t,s_,s_+.35);FV[k].hide_render=e>.98;FL[k].hide_render=e>.98;FV[k].location=(XF[k],0,ATT+3.2*e*e);FL[k].location.z+=3.2*e*e
        else: FV[k].location=(XF[k],0,ATT)
        if rotta:
            q=t-tk;MZ[k].rotation_euler=(.35*math.exp(-q*3)*sin(q*22+k),.35*math.exp(-q*3)*cos(q*19+k),.6*math.exp(-q*2.5)*sin(q*15));e=1-math.exp(-q*14);MZ[k].scale=(.2+.8*e,.2+.8*e,1.25-.25*e)
            ALTO[k].location=(XF[k]+.02*sin(q*30+k),0,(ATT+.55)+9*q*q+3.2*q)
        LAM[k].hide_render=not(0<=t-tk<.075) or ot;LAM[k].scale=(1,)*3;LAM[k].location=(XF[k],0,ATT+.52)
    # fune sottile: segue la cabina finche il limitatore e libero
    blo=0
    zf=z
    if i==0: zf=max(z,-caduta(F1-.06,F1,F2)[0]-0) if t>CUT+F1-.06 else z;zf=min(zf,z+.11*al)
    if i in (6,7,8): zf=z+.11*al
    th,ap=ruota(t,i)
    if i==4: zf=-th*RG
    if i==5: zf=-th*RG
    GF.location=(0,0,zf%1.0 if 0 else zf-math.floor(zf));GR_.location=(0,0,-zf-math.floor(-zf))
    for k,o in enumerate(GL): o.hide_render=ot or o.location.z+GF.location.z>ZG-1.02
    for k,o in enumerate(GRL): o.hide_render=ot or o.location.z+GR_.location.z>ZG-1.02
    GTOP[0].location=(.90,YG,0);GTOP[0].hide_render=ot;GTOP[1].hide_render=ot
    RUO.rotation_euler=(0,-(th if i in (4,5) else -zf/RG),0)
    for m in MAS: m.rotation_euler=(0,.30*ap*SEGNO,0)
    MOL.scale=(1+.3*ap,1,1)
    bl=1 if (i==5 and t>=LOCK) else 0;am=ease(t,LOCK-.6,LOCK-.05) if i==5 else 0
    for m in MAS:
        for o in m.children: colo(o,am*.9 if o.name.startswith('massa') else 0)
    colo(COR,.0)
    gb=0
    if i==3: gb=ease(t,T[3]+.1,T[3]+.45)
    if i==4: gb=1-.0
    if i==5: gb=.7*(1-ease(t,LOCK-.1,LOCK))
    if i in (6,7): gb=0
    ga=(ease(t,STOP-.12,STOP+.1) if i==6 else .85 if i in (7,8) else 0)
    for o in GL+GRL+[SEG]+GTOP: colo(o,ga,gb*.9)
    sp=2.2 if i in (0,3) else 1.
    for o in GL+GRL: o.scale=(sp,sp,1)
    # leva e cunei
    an=al*.11/.54
    for q in LEV: q.rotation_euler=(-math.asin(an*1.0),0,0)
    su=.055*al
    for o,q in CUN: o.location=(0,-q*GIOCO*min(1,al*1.0),su);colo(o,(.85*ease(t,YAN-.1,YAN+.35) if i==7 else .85 if i==8 else ease(t,CUT+F1-.05,CUT+F1+.15) if i==0 else 0))
    for B in TIR: B.location=(0,0,YP*math.asin(an))
    # scintille ai cunei
    att_=(i==8 and v>.05) or (i==0 and al>.9 and v>.2)
    for o,r1,r2,r3,r4,k in SCI:
        if not att_: o.hide_render=True;continue
        per=.22+.2*r1;fa=((t+r2*per)%per);x=(.925 if k<2 else -.925);q=1 if k%2 else -1
        if fa>.05+.16*min(1,v/2.): o.hide_render=True;continue
        o.hide_render=False;ve=Vector((-(1.2+2.6*r3)*(1 if x>0 else -1),q*(.1+1.3*r4)-.5,.2+2.4*r2));p=Vector((x-(.05 if x>0 else -.05),q*.012,z+su-.44+.10*r3))+ve*fa*.55+Vector((0,0,-4.9*fa*fa));o.location=p;o.rotation_quaternion=Vector((1,0,0)).rotation_difference((ve+Vector((0,0,-9.8*fa))).normalized());o.scale=(1.2,1,1) if i==8 else (3,2.2,2.2)
    # Otis
    if ot and not sky:
        e=t-OTC;dr=-.080*min(1,max(0,e/.15))**2;su_=-.55*(1-ease(t,T[8]-.3,OTC-.5));PL.location=(0,0,.012+dr+su_);g=ease(t,OTC,OTC+.09);BAL.scale=(1+.05*g,1,1-.62*g)
        for d,s in DENT: d.location=(s*(-.055+.062*g),0,2.60);[colo(o,.9*ease(t,OTC+.05,OTC+.2)) for o in d.children]
        GR['otisG'][0].hide_render=e<0;CSU.location=(0,0,su_+2.60+.17+.012+(0 if e<0 else .05+7*e*e+1.5*e));CSU.hide_render=e>1.
        GR['otisG'][0].scale=(1,1,1/(1-.62*g))
    LUX.location=(0,0,0);so=i in (6,7,8);LUS.location=(.93,0,z-.36)
    for o,(p,sx,en,c) in zip(LUS.children,SOT): o.data.energy=en*(1. if so else .0)*(1 if i!=8 else 1.3);o.hide_render=not so
    if sky: LUX.location=(CX,-4,5);LUX.scale=(5,)*3
    elif ot: LUX.location=(OX,0,0);LUX.scale=(1,1,1)
    elif reg: LUX.location=(XG,YG,ZG);LUX.scale=(.42,)*3
    elif i in (6,7,8): LUX.location=(.93,0,z-.36);LUX.scale=(.42,)*3
    elif i in (1,2): LUX.location=(0,0,z+1.9);LUX.scale=(.75,)*3
    else: LUX.location=(0,0,z);LUX.scale=(1,1,1)
    ener=26. if sky else 1.15 if ot else .2 if (reg or i in (6,7,8)) else .6 if i in (1,2) else 1.
    for o,(p,sx,en,c) in zip(LUX.children,FAR): o.data.energy=en*ener
SEGNO=1.
GTOP=[obj('gt',tf(fune(RS,1.5,.10,16,.01),Tr(0,0,ZG-1.5)),'fune','gfuneA'),obj('gt2',tf(fune(RS,1.5,.10,16,.01),Tr(.90+2*RG,YG,ZG-1.5)),'fune','gfuneA')]
def mossi(f):
    t=f/FPS;i=quale(t)
    if any(abs(t-s[0])<.045 for s in SH[1:]) : return []
    if i==0 and t<CUT+F2: return [CAR,CAM]
    if i==2 and t>SNAP+.1: return [CAR,CAM]
    if i==5: return [RUO]
    return []
def ancore(f):
    z=CAR.location.z;v=Vector;return {'reg':v((XG-.10,YG-.05,ZG+.10)),'cuneo':v((.872,.032-.0085*stato(f/FPS,quale(f/FPS))[2],z-.42+.055*stato(f/FPS,quale(f/FPS))[2])),'fune':v((.90,YG,z+1.9)),'dente':v((OX+.97,0,2.55))}
if __name__=='__main__': principale(globals(),NF,mossi)
