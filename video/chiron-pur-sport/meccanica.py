"""Motore W16, cambio DSG a 7 marce, trazione integrale, sospensioni e freni della Chiron Pur Sport.
Fonti Bugatti: comunicato "W16 Engine - the last of its kind" (foto di blocco, albero, aspirazione, motore completo; interasse 73 mm),
comunicato 2004 sul cambio a doppia frizione (disegno in trasparenza), scheda tecnica Pur Sport (velocita per marcia, freni).
Alesaggio e corsa 86 mm, ordine di accensione 1-14-9-4-7-12-15-6-13-8-3-16-11-2-5-10: gomiti a 45 gradi e perno comune ai cilindri n e n+8."""
from base import *
from base import _k
RM=.043;LB=.152;H=.030;ED=.0125;BE=math.radians(7.5);DK=.2246;PAS=.073;S2=math.sqrt(.5);HW=.104
XC=[(i-3.5)*PAS for i in range(8)]            # cilindro 1 dietro, volano davanti
ACC={c:45*k for k,c in enumerate((1,14,9,4,7,12,15,6,13,8,3,16,11,2,5,10))}
PMS={'A':[ACC[i+1] for i in range(8)],'B':[ACC[i+9] for i in range(8)]}
THR=[pi/4-math.radians(ACC[i+1]) for i in range(8)]
BANCO={'A':(pi/4,.0095,-1),'B':(3*pi/4,-.0095,1)}   # angolo, sfalsamento bielle, segno
RIGA=[-1 if i%2 else 1 for i in range(8)]     # +1 fila esterna, -1 fila interna
V0=ED*cos(BE)+DK/cos(BE)*sin(BE)
def U(b,d,v=0):
    a=BANCO[b][0];s=1 if b=='A' else -1       # v positivo verso l'esterno
    return (d*cos(a)+v*S2*s, d*sin(a)-v*S2)
def asse(b,i): return BANCO[b][0]+BANCO[b][2]*RIGA[i]*BE
def pos(b,i,s): r=RIGA[i];return U(b,-ED*sin(BE)+s*cos(BE),r*(ED*cos(BE)+s*sin(BE)))
def alzata(c,pk,h=.0092):
    d=(c-pk+360)%720-360
    return h*cos(pi/2*d/125)**2 if abs(d)<125 else 0
ASP,SCA=468,252
YM=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))   # asse X -> asse Y
def motore(E):
    MZ=vuoto('meta_tolta',E)
    M={'mz':MZ,'rot':vuoto('albero',E),'pist':[],'biel':[],'valv':[],'camme':[],'fuoco':[],'gir':[],'pul':[]};g='motore'
    def sez(n,me,cav,tg,mat=None):
        cp=[m.copy() for m in cav];obj(n,bool_(me.copy(),cav+tg),mat,g,E,liscio=30)
        if tg: a=bool_(me,cp) if cp else me;obj(n+'_m',bool_(a,[m.copy() for m in tg],'INTERSECT'),mat,'mezzo',MZ,liscio=30)
    tag=lambda: conm(prisma([(0,0),(-.6,.6),(-1.2,0),(0,-1.2),(.6,-.6)],-.6,.6),'sezione')
    XB=.306
    P=[(-.115,-.1),(.115,-.1),(.14,.0),U('A',DK,HW),U('A',DK,-HW),(0,.13),U('B',DK,-HW),U('B',DK,HW),(-.14,.0)]
    bl=conm(prisma(P,-XB,XB,.004),'fuso');bu=[]
    for i,x in enumerate(XC):
        bu.append(conm(cil(.083,x-.0285,x+.0285,64),'fuso'))
        for b in 'AB':
            c=cil(.0433,.045,.262,64,.0001);c.materials.append(MAT['acciaio']);y,z=pos(b,i,0)
            c.transform(Matrix.Translation((x+BANCO[b][1],y,z))@Matrix.Rotation(asse(b,i),4,'X')@YM);bu.append(c)
    bu.append(conm(cil(.0325,-.4,.4,48),'fuso'));sez('blocco',bl,bu,[tag()])
    for x in [(k-4)*PAS for k in range(9)]: obj('nerv',scatola((x-.004,.125,-.09),(x+.004,.142,.0),.002),'fuso',g,E)
    sez('coppa',conm(prisma([(-.1,-.15),(.1,-.15),(.115,-.101),(-.115,-.101)],-XB,XB,.004),'fuso'),[],[tag()])
    # --- teste: una sola per bancata, due alberi a camme per 32 valvole
    for b in 'AB':
        a=BANCO[b][0];rot=Matrix.Rotation(a,4,'X');x0,x1=-.302+BANCO[b][1]*.3,.302+BANCO[b][1]*.3;sg=BANCO[b][2]
        t=conm(prisma([(DK+.001,-HW),(DK+.001,HW),(DK+.088,HW+.004),(DK+.088,-HW-.004)],x0,x1,.003),'fuso')
        cav=[conm(prisma([(DK+.052,-.082),(DK+.052,.082),(DK+.1,.09),(DK+.1,-.09)],x0+.010,x1-.010),'fuso')]
        for i,x in enumerate(XC):
            c=cil(.0425,DK-.01,DK+.010,48,.0001);c.transform(Matrix(((0,0,1,x+BANCO[b][1]),(1,0,0,0),(0,1,0,RIGA[i]*sg*V0),(0,0,0,1))));cav.append(conm(c,'fuso'))
        cp=conm(prisma([(DK+.089,-HW-.004),(DK+.089,HW+.004),(DK+.116,HW),(DK+.137,.075),(DK+.137,-.075),(DK+.116,-HW)],x0-.004,x1+.004,.007,4),'nero')
        cc=[conm(prisma([(DK+.08,-.098),(DK+.08,.098),(DK+.112,.095),(DK+.130,.070),(DK+.130,-.070),(DK+.112,-.095)],x0+.004,x1-.004),'nero')]
        for q in [t]+cav+[cp]+cc: q.transform(rot)
        ta=[tag()] if b=='B' else [];sez('testa'+b,t,cav,ta);sez('coperchio'+b,cp,cc,ta)
        s=1 if b=='A' else -1
        for k in range(7):
            x=x0+.02+k*(x1-x0-.04)/6
            for v in (-.092,.092):
                m_=b=='B' and v>0;y,z=U(b,DK+.1175,v);y2,z2=U(b,1,0);bullone('bul','mezzo' if m_ else g,MZ if m_ else E,(x,y,z),(0,y2,z2),.8)
    # --- albero a gomiti: otto perni, nove banchi
    rot=M['rot']
    for k in range(9): x=(k-4)*PAS;obj('perno',cil(.030,x-.0095,x+.0095),'acciaio',g,rot)
    obj('codolo',cil(.022,-.355,-.29),'acciaio',g,rot);obj('flangia',cil(.05,.300,.316),'acciaio',g,rot)
    for i,x in enumerate(XC):
        a=THR[i];py,pz=RM*cos(a),RM*sin(a);obj('pb',tornio([(-.0205+x,.0245),(-.0195+x,.0255),(x+.0195,.0255),(x+.0205,.0245)]),'acciaio',g,rot,(0,py,pz))
        W=[(py+.0335*cos(a+q),pz+.0335*sin(a+q)) for q in np.linspace(-pi/2,pi/2,14)]+[(.0765*cos(a+q),.0765*sin(a+q)) for q in np.linspace(pi*.66,pi*1.34,20)]
        for s in (-1,1): q=x+s*.0236;obj('spalla',prisma(W,q-.0036,q+.0036,.0014),'acciaio',g,rot)
    # --- bielle in titanio, pistoni con cielo inclinato, valvole con bilancieri a dito
    big=tubo_cil(.035,.0257,-.0088,.0088);picc=tubo_cil(.0155,.0105,-.0088,.0088)
    fus=prisma([(.031,-.011),(.031,.011),(LB-.012,.0078),(LB-.012,-.0078)],-.0064,.0064,.0015);inc=prisma([(.038,-.006),(.038,.006),(LB-.021,.0038),(LB-.021,-.0038)],-.0070,.0070,.0006)
    R=.0427;pr=[(-.026,R-.003),(-.0255,R-.0008),(.006,R-.0006)]
    for q in (.0075,.0135,.0195): pr+=[(q,R-.0002),(q+.0001,R-.0028),(q+.0022,R-.0028),(q+.0023,R-.0002)]
    pr+=[(.0285,R-.0004),(.0295,R-.0014)];PS={}
    for sg in (-1,1):
        L=[cerchio(R-.006,-.0255,64),cerchio(R-.003,-.026,64)]+[cerchio(r,x,64) for x,r in pr[:3]]
        L+=[[(x+sg*z*math.tan(BE)*(1 if x>.02 else .35),y,z) for x,y,z in cerchio(r,x_,64)] for x_,r in pr[3:]]+[[(x+sg*z*math.tan(BE),y,z) for x,y,z in cerchio(r,x_,64)] for x_,r in ((.0292,R-.009),(.0262,R-.018),(.0252,.004))]
        PS[sg]=anelli(L,False,True);PS[sg].transform(Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))))
    spin=cil(.0102,-.030,.030);fu=cil(.0424,0,1,48,.0001);fu.transform(YM)
    val_=tornio([(0,.0160),(.0012,.0163),(.003,.0153),(.007,.0060),(.013,.0030),(.074,.0029),(.075,.002)],32);pia=cil(.0112,.066,.0695,32);mol=molla(.0098,.0014,5,.0255)
    for q in (val_,pia,mol): q.transform(YM)
    for b in 'AB':
        for i,x in enumerate(XC):
            xx=x+BANCO[b][1];ax=asse(b,i);B=vuoto('biella',E)
            for m,n in ((big,'allu'),(fus,'allu'),(inc,'scuro')): obj('biella',m,n,g,B)
            obj('biella',picc,'allu',g,B,(0,LB,0));M['biel'].append((B,b,i,xx))
            Pp=vuoto('pistone',E);obj('pistone',PS[RIGA[i]*BANCO[b][2]],'allu',g,Pp);obj('spinotto',spin,'acciaio',g,Pp);M['pist'].append((Pp,b,i,xx))
            M['fuoco'].append((obj('scoppio',fu,'fuoco',g,E,rx=ax),b,i,xx))
            if b=='A': continue
            for la,pk in ((-1,ASP),(1,SCA)):
                r=RIGA[i];v=r*V0+la*.017;pv=la*.003 if r==la else la*.052;vc=la*.030;L=v-pv;k=(vc-pv)/L;m=pv+.5*(vc-pv)
                for dx in (-.0185,.0185):
                    o=vuoto('valvola',E);obj('valvola',val_,'acciaio',g,o);obj('piattello',pia,'scuro',g,o);q=obj('molla',mol,'acciaio',g,E,rx=BANCO[b][0])
                    # bilanciere: perno idraulico, rullo sotto la camma, punta sulla valvola
                    F=vuoto('dito',E);sl=abs(L);se=1 if L>0 else -1;obj('dito',prisma([(-.0055,-.006),(.0035,-.006),(.0045,sl*.5),(.002,sl+.004),(-.0035,sl+.004),(-.0045,sl*.5)] if se>0 else [(-.0055,.006),(-.0045,-sl*.5),(-.0035,-sl-.004),(.002,-sl-.004),(.0045,-sl*.5),(.0035,.006)],-.0052,.0052,.001),'allu',g,F)
                    obj('rullo',cil(.0078,-.0062,.0062,32),'acciaio',g,F,(0,.004,vc-pv));obj('perno_i',cil(.0055,0,1,20,.0003),'scuro',g,E,(xx+dx,*U(b,DK+.05,pv)),BANCO[b][0]).data.transform(Matrix(((0,0,1,0),(.026,0,0,0),(0,1,0,0),(0,0,0,1))))
                    M['valv'].append((o,q,F,b,i,xx+dx,v,pv,L,pk))
    b='B'
    for la,pk in ((-1,ASP),(1,SCA)):
        C=vuoto('camme',E,(0,*U(b,DK+.0785+.004+.0078+.0146,la*.030)));obj('camme',cil(.0105,-.312,.298),'acciaio',g,C);ac=BANCO[b][0]+pi
        for i,x in enumerate(XC):
            r=RIGA[i];v=r*V0+la*.017;pv=la*.003 if r==la else la*.052;k=(la*.030-pv)/(v-pv)
            for dx in (-.0185,.0185):
                L=[]
                for xx,kk in ((-.0062,.0008),(-.0054,0),(.0054,0),(.0062,.0008)): L.append([(x+BANCO[b][1]+dx+xx,(q-kk)*cos(t),(q-kk)*sin(t)) for t in np.linspace(0,2*pi,72,endpoint=False) for q in (.0146+k*alzata(math.degrees(2*(ac-t))-PMS[b][i],pk),)])
                obj('lobo',anelli(L),'acciaio',g,C)
        M['camme'].append(C)
    # --- aspirazione: due collettori in carbonio a otto condotti, farfalle dietro (foto Bugatti)
    ZP=.395
    for s in (1,-1):
        W=vuoto('asp',E);W.scale=(1,s,1);obj('plenum',tornio([(-.285,.043),(-.284,.050),(.12,.050),(.22,.044),(.262,.032),(.274,.012)],56),'carbonio',g,W,(0,.068,ZP))
        q=conm(prisma([(-.056,-.056),(.056,-.056),(.056,.056),(-.056,.056)],-.300,-.285,.006,3),'allu');obj('flgA',bool_(q,[conm(cil(.043,-.4,-.2),'scuro')]),None,g,W,(0,.068,ZP));obj('farf',cil(.0425,-.296,-.294),'oro',g,W,(0,.068,ZP))
        for sy in (-1,1):
            for sz in (-1,1): bullone('bfa',g,W,(-.300,.068+sy*.046,ZP+sz*.046),(-1,0,0),.8)
        for x in XC:
            y,z=U('A',DK+.04,-HW+.003);xx=x+BANCO['A' if s>0 else 'B'][1];obj('condotto',tubo([(xx*.97,.088,ZP-.018),(xx*.99,.108,ZP-.055),(xx,.114,ZP-.095),(xx,y,z)],[.021,.0205,.0195,.019]),'carbonio',g,W)
            obj('flgc',scatola((xx-.028,-.006,-.024),(xx+.028,.006,.024),.003),'allu',g,W,(0,y+.001,z+.001),pi/4)
            for k,(yy,zz) in enumerate(((.131,ZP-.052),(.136,ZP-.088))): obj('iniettore',tubo([(xx,yy+.018,zz+.02),(xx,yy-.012,zz-.006)],[.0062,.0045]),'nero',g,W);obj('inie',tubo([(xx,yy+.012,zz+.0145),(xx,yy+.002,zz+.006)],.0076),'arancio',g,W)
        for yy,zz in ((.150,ZP-.031),(.155,ZP-.067)): obj('rampa',cil(.0068,-.285,.285),'allu',g,W,(0,yy,zz))
    obj('coperchio_pl',prisma([(-.026,ZP+.020),(.026,ZP+.020),(.022,ZP+.040),(-.022,ZP+.040)],-.255,.215,.003),'nero',g,E)
    for k in (-1,0,1): obj('coste',scatola((-.24,k*.012-.003,ZP+.039),(.2,k*.012+.003,ZP+.044),.0015),'allu',g,E)
    M['viti']=[]
    for i in range(4):
        for s in (-1,1): p=(-.225+i*.137,s*.0175,ZP+.0405);M['viti'].append((bullone('vite',g,E,p,k=.8),p,i*2+(s>0)))
    # --- carter della catena in carbonio (davanti) e volano
    di=conm(prisma([(-.115,-.1),(.115,-.1),(.14,.0),U('A',DK+.085,.108),U('A',DK+.125,.09),U('A',DK+.125,-.09),(0,.175),U('B',DK+.125,-.09),U('B',DK+.125,.09),U('B',DK+.085,.108),(-.14,.0)],.3125,.338,.006),'carbonio')
    sez('carter',di,[conm(cil(.051,.2,.5),'fuso')],[tag()])
    for b in 'AB':
        for d_,v in ((DK+.112,-.08),(DK+.112,.08),(DK+.02,.1),(DK-.07,.06),(DK+.02,-.095)): m_=b=='B' and v>0;y,z=U(b,d_,v);bullone('bc','mezzo' if m_ else g,MZ if m_ else E,(.3385,y,z),(1,0,0),1.05)
    obj('volano',ingranaggio(120,.0024,.012,.03,False),'scuro',g,rot,(.352,0,0));obj('volano2',tornio([(.354,.02),(.354,.125),(.360,.125),(.368,.10),(.374,.06),(.374,.02)],64),'acciaio',g,rot)
    for k in range(8): bullone('bv',g,rot,(.372,.036*cos(k*pi/4),.036*sin(k*pi/4)),(1,0,0),.9)
    # --- accessori sul retro
    def pul_(y,z,rr,foro=.011):
        v_=vuoto('pul',E,(-.330,y,z));obj('pul',tornio([(0,foro),(0,rr*.9),(-.002,rr),(-.006,rr*.97),(-.018,rr*.97),(-.022,rr),(-.024,rr*.92),(-.018,rr*.85),(-.018,rr*.4),(-.026,rr*.3),(-.026,foro)],56,True),'nero',g,v_);obj('pulp',cil(foro*1.03,-.030,-.004),'acciaio',g,v_);M['pul'].append((v_,rr))
    pul_(0,0,.062);CI=[(0,0,.062)]
    for y,z,rr,m in ((.150,.135,.034,'fuso'),(-.150,.135,.034,'fuso'),(0,.265,.03,'allu')): pul_(y,z,rr);CI.append((y,z,rr));obj('acc',tornio([(-.318,.02),(-.316,.044),(-.305,.05),(-.225 if z<.2 else -.27,.05),(-.21 if z<.2 else -.26,.03)],48),m,g,E,(0,y,z)) if z>.2 else None
    from scipy.spatial import ConvexHull
    P_=np.array([(y+(rr+.0015)*cos(q),z+(rr+.0015)*sin(q)) for y,z,rr in CI for q in np.linspace(0,2*pi,72,endpoint=False)]);h=P_[ConvexHull(P_).vertices];n_=np.roll(h,-1,0)-np.roll(h,1,0);n_=np.c_[n_[:,1],-n_[:,0]];n_/=np.linalg.norm(n_,axis=1)[:,None];e_=h+n_*.0035
    obj('cinghia',anelli([[(-.349,*p) for p in h],[(-.349,*p) for p in e_],[(-.335,*p) for p in e_],[(-.335,*p) for p in h]],True),'nero',g,E)
    # --- differenziale posteriore e albero di rinvio, sul lato destro tra turbo e blocco
    obj('diff',conm(tornio([(-.13,.045),(-.128,.052),(-.10,.056),(-.085,.082),(-.03,.09),(.05,.09),(.10,.075),(.115,.052),(.128,.052),(.13,.045)],56),'fuso'),None,g,E,(-.310,0,-.215)).data.transform(YM)
    for s in (-1,1): obj('flgd',conm(tubo_cil(.05,.02,s*.13-.006,s*.13+.006),'allu'),None,g,E,(-.310,0,-.215)).data.transform(YM)
    obj('rinvio',tubo([(.375,-.150,-.105),(.2,-.158,-.115),(-.12,-.156,-.170),(-.25,-.12,-.212)],.017,24,8),'acciaio',g,E);obj('rinvio_s',tubo([(-.20,-.14,-.198),(-.27,-.09,-.215)],[.034,.05],24,3),'fuso',g,E)
    # --- quattro turbo, due per lato, con girante verso l'esterno; tubi e intercooler come nella foto laterale
    chioc=[]
    for k in range(41):
        q=2*pi*k/40*.97;r=.0125+.0155*k/40;c=.05+r*.8;chioc.append([(r*sin(2*pi*j/20)*.95,(c+r*cos(2*pi*j/20))*cos(q),(c+r*cos(2*pi*j/20))*sin(q)) for j in range(20)])
    ch=anelli(chioc);q=2*pi*.97;c0=.05+.028*.8
    usc=tubo([(0,c0*cos(q)-.0*sin(q),c0*sin(q)),(0,c0*cos(q)-.03*sin(q),c0*sin(q)+.03*cos(q)),(0,c0*cos(q)-.075*sin(q),c0*sin(q)+.075*cos(q))],[.028,.0265,.025])
    cor=tornio([(-.016,.03),(-.018,.058),(-.01,.066),(.01,.066),(.016,.056),(.02,.046),(.04,.043),(.046,.045),(.048,.043),(.047,.0405),(.02,.0395),(.004,.0495),(-.012,.05),(-.014,.03)],64,True)
    mz=tornio([(-.008,.046),(-.006,.046),(.004,.022),(.018,.0125),(.036,.0105),(.041,.006),(.042,0)],48)
    def pale(alt):
        L=[]
        for i in range(12 if alt else 11):
            a0=2*pi*i/(12 if alt else 11);G=[]
            for u in np.linspace(0,1,9):
                xx=-.005+.039*u;ri=.045*(1-u)**2.4+.0105;ro=.0455+(.0375-.0455)*min(1,u*1.7);tw=a0+.95*u**1.3*(1 if alt else -1);G.append((xx,ri*.97,ro if u<1 else ro,tw))
            th=.0006;v=[];f=[]
            for xx,ri,ro,tw in G:
                for s in (-1,1):
                    for r in (ri,ro): v.append((xx,r*cos(tw)-s*th*sin(tw),r*sin(tw)+s*th*cos(tw)))
            n=len(G)
            for k in range(n-1):
                a=4*k;f+=[(a,a+1,a+5,a+4),(a+2,a+6,a+7,a+3),(a+1,a+3,a+7,a+5),(a,a+4,a+6,a+2)]
            f+=[(0,2,3,1),(4*n-4,4*n-3,4*n-1,4*n-2)];L.append((v,f))
        V=[];F=[]
        for v,f in L: F+=[tuple(len(V)+q for q in t) for t in f];V+=v
        return mesh(V,F)
    pa=pale(True);FT=cil(.0021,0,.0016,12,.0001)
    for s in (1,-1):
        PA,gg=(E,g) if s>0 else (MZ,'mezzo');W=vuoto('lato',PA);W.scale=(1,s,1)
        for k,(tx,tz) in enumerate(((.060,-.170),(.225,-.190))):
            Tt=vuoto('turbo',W,(tx,.325,tz));Tt.scale=(.82,)*3;Tt.rotation_euler=(0,0,pi/2);C=vuoto('c',Tt,(.055,0,0));obj('chiocciola',ch,'allu',gg,C);obj('uscita',usc,'allu',gg,C);obj('corpo',cor,'allu',gg,C)
            Z=vuoto('t',Tt,(-.055,0,0));Z.scale=(-1,-1,1);obj('chiocciola_t',ch,'ghisa',gg,Z);obj('corpo_t',cor,'ghisa',gg,Z)
            obj('centrale',tornio([(-.04,.05),(-.034,.052),(-.03,.034),(.03,.034),(.034,.052),(.04,.05)]),'fuso',gg,Tt)
            for q in range(8): bullone('bt',gg,C,(.0165,.0595*cos(q*pi/4),.0595*sin(q*pi/4)),(1,0,0),.6)
            GI=vuoto('girante',C);obj('mozzo',mz,'allu',gg,GI);obj('pale',pa,'allu',gg,GI);obj('dado',cil(.0055,.04,.05,6,.0005),'arancio',gg,GI);M['gir'].append(GI)
            y,z=U('A',DK+.04,HW)
            for i in range(4): x=XC[i+4*k]+BANCO['A' if s>0 else 'B'][1];obj('collettore',tubo([(x,y,z),(x*.94+tx*.06,y+.032,z-.030),(x*.6+tx*.4,y+.036,z-.10+.006*i),(tx+.035+(i-1.5)*.012,.292+.003*i,tz+.115),(tx+.055,.283,tz+.075)],[.0165,.0165,.0165,.016,.0165]),'ghisa',gg,W)
            c0=lambda q:(tx+q[0],q[1],tz+q[2])
            if k==0: pt=[(.0,.370,-.100),(.012,.374,-.04),(.065,.378,.045),(.115,.375,.115),(.190,.365,.160),(.290,.345,.185),(.348,.318,.250),(.318,.285,.322),(.245,.262,.335)]
            else: pt=[(.165,.370,-.120),(.172,.374,-.05),(.200,.384,.030),(.255,.392,.078),(.335,.385,.102),(.395,.355,.165),(.402,.315,.255),(.350,.270,.350),(.250,.255,.372)]
            obj('mandata_n',tubo(pt[:3],[.021,.026,.030],24,10),'nero',gg,W);obj('mandata',tubo(pt[2:],.030,24,10),'allu',gg,W)
            for j in (2,4):   # fascette
                d=(Vector(pt[j+1])-Vector(pt[j-1])).normalized()*.011;obj('fascetta',tubo([Vector(pt[j])-d,Vector(pt[j])+d],.0335,28,1),'scuro',gg,W)
        obj('interc',scatola((-.115,.180,.312),(.235,.300,.412),.012,4),'allu',gg,W)
        for q in range(15): obj('alettaI',scatola((-.100+q*.0225,.2985,.325),(-.092+q*.0225,.3035,.400),.0015),'fuso',gg,W)
        obj('tubo_int',tubo([(-.110,.242,.362),(-.200,.245,.368),(-.330,.215,.378),(-.395,.140,.392),(-.375,.078,.396),(-.300,.068,.395)],[.038,.040,.040,.041,.042,.042],28,10),'nero',gg,W)
        # scarichi in titanio verso il retro, con tratti flessibili
        p1=[(.02,.315,-.245),(-.07,.350,-.240),(-.150,.368,-.170),(-.225,.365,-.080),(-.310,.350,.010),(-.385,.325,.075),(-.415,.305,.150)];p2=[(.0,.335,-.105),(-.060,.362,-.105),(-.125,.372,-.045),(-.185,.365,.030),(-.255,.350,.105),(-.330,.320,.165),(-.385,.295,.205)]
        obj('scarico',tubo(p1,.040,28,10),'ghisa',gg,W);obj('scarico',tubo(p2,.036,28,10),'ghisa',gg,W)
        for p,j,rr in ((p1,1,.043),(p2,4,.039)):
            k_=(Vector(p[-1])-Vector(p[-2])).normalized();obj('fondoS',tubo([Vector(p[-1])-k_*.01,Vector(p[-1])+k_*.0006],rr-.0075,28,1),'nero',gg,W);obj('bordoS',tubo([Vector(p[-1])-k_*.014,Vector(p[-1])],rr-.0005,28,1),'acciaio',gg,W)
            d=(Vector(p[j+1])-Vector(p[j-1])).normalized();L=[rr+.0022*(q%2) for q in range(26)];obj('flessibile',tubo([Vector(p[j])-d*.035,Vector(p[j]),Vector(p[j])+d*.035],L,28,13),'acciaio',gg,W)
    return M
def posa_motore(M,ph,t,avv=1.,mz=(0,0,0)):
    """ph: angolo albero in gradi; avv: 0..1 avanzamento viti"""
    p=math.radians(ph);T(M['rot'],rx=p);st={}
    for (o,b,i,x) in M['pist']:
        ax=asse(b,i);sg=RIGA[i]*BANCO[b][2];th=p+THR[i]-ax;s=RM*cos(th)+math.sqrt(LB*LB-(RM*sin(th)-sg*ED)**2);st[b,i]=s;T(o,(x,*pos(b,i,s)),ax)
    for (o,b,i,x) in M['biel']:
        q=p+THR[i];y,z=RM*cos(q),RM*sin(q);Y,Z=pos(b,i,st[b,i]);T(o,(x,y,z),math.atan2(Z-z,Y-y))
    for (o,b,i,x) in M['fuoco']:
        c=(ph-PMS[b][i])%720;top=st[b,i]+H;T(o,(x,*pos(b,i,top+.002)),sc=(1,max(.003,DK/cos(BE)+.004-top),1));col(o,.75*max(0,1-c/95)**1.3 if c<95 else 0)
    for (o,q,F,b,i,x,v,pv,L,pk) in M['valv']:
        l=alzata(ph-PMS[b][i],pk);a=BANCO[b][0];T(o,(x,*U(b,DK+.0045-l,v)),a);T(q,(x,*U(b,DK+.045,v)),sc=(1,(.0245-l)/.0255,1))
        an=l/L;T(F,(x,*U(b,DK+.0785,pv)),a-an)
    for C in M['camme']: T(C,rx=p/2)
    for j,G in enumerate(M['gir']): T(G,rx=t*11)
    for v_,rr in M['pul']: T(v_,rx=p*.062/rr)
    T(M['mz'],mz)
    for o,p0,i in M['viti']:
        q=ease(avv,i*.06,i*.06+.42);h=(1-q);T(o,(p0[0],p0[1],p0[2]+.05*h));r=Vector((1,0,0)).rotation_difference(Vector((0,0,1)));w=(Matrix.Rotation(-h*22,3,'Z').to_quaternion()@r);o.rotation_quaternion=w
        if _k(o,'rotation_quaternion',tuple(round(e,4) for e in w)): o.keyframe_insert('rotation_quaternion',frame=REC['f'])
# ------------------------------------------------------------------ cambio
# Disposizione dal disegno Bugatti: doppia frizione dal lato motore, dispari dietro, pari e retromarcia davanti, centralina idraulica in mezzo,
# uscita laterale verso il retro e frontale verso l'assale anteriore. I denti rispettano i salti tra le velocita dichiarate (90-145-185-230-280-325 km/h).
DI=.150;YA,YB=0.,-DI;YC,ZC=-.150,-.105
ZZ={1:(13,41),2:(24,47),3:(30,46),4:(30,37),5:(35,36),6:(39,34),7:(39,31)}
XG={5:-.100,7:-.044,1:-.016,3:.040,4:.120,6:.176,2:.204,0:.260}
MOB=(4,5,6,7)                                  # ruote folli sull'asse d'ingresso; 1,2,3,R folli sull'intermedio
XS={'57':(-.072,YA,5,7),'13':(.012,YB,1,3),'46':(.148,YA,4,6),'2R':(.232,YB,2,0)};XT=-.135;ZT=32
def cambio(G):
    M={};g='cambio';A1,A2,B,C,F=[vuoto(n,G,(0,y,z)) for n,y,z in (('dispari',0,YA),('pari',0,YA),('intermedio',0,YB),('uscita',YC,ZC),('frizione',0,YA))];M.update(A1=A1,A2=A2,B=B,C=C,F=F)
    M['asse1']=obj('asse1',tubo_cil(.0225,.0155,-.172,.064),'acciaio',g,A1);M['asse2']=obj('asse2',cil(.0145,-.30,.285),'acciaio',g,A2);o=obj('asse2b',cil(.0205,.092,.279),'acciaio',g,A2);M['asse2b']=o
    M['asseB']=obj('asseB',cil(.0205,-.160,.330),'acciaio',g,B);M['asseC']=obj('asseC',tornio([(-.40,.012),(-.398,.0145),(-.36,.0145),(-.355,.020),(-.105,.020),(-.103,.018)]),'acciaio',g,C)
    for k in range(20): o=obj('scan',scatola((-.397,-.0012,.0138),(-.362,.0012,.0163),.0004,1),'acciaio',g,C);o.rotation_euler=(2*pi*k/20,0,0)
    # doppia frizione a bagno d'olio: K1 dispari, K2 pari
    M['fr']=[];RF=.118
    def pacco(x,asse,rh):
        c=[];d=[];H=vuoto('mz',asse,(x,0,0));Q=vuoto('cs',F,(x,0,0));LL=.054
        for a,b in ((0,.004),(LL-.004,LL)): c.append(obj('cest',tubo_cil(RF,.086 if a else .030,a,b,72,.0008),'allu',g,Q))
        for k in range(14):
            q=2*pi*k/14;w=.105;P=[(rr*cos(q+a),rr*sin(q+a)) for rr,ss in ((RF-.005,1),(RF,-1)) for a in (np.linspace(-w,w,6)[::ss])];c.append(obj('cest',prisma(P,.003,LL-.003,.0006,1),'allu',g,Q))
        for k in range(13): d.append(obj('disco',tubo_cil(RF-.0055,.078,.0065+k*.0032,.0065+k*.0032+.0022,64,.0004),'frizione' if k%2 else 'acciaio',g,H if k%2 else Q))
        obj('mozzo',tubo_cil(.0785,.070,.005,LL-.006,56),'scuro',g,H);obj('mozzo',tubo_cil(.071,rh,LL*.5-.004,LL*.5+.004,56),'scuro',g,H);M['fr'].append((c,d))
    pacco(-.236,A1,.0225);pacco(-.297,A2,.0145)
    obj('corona_f',ingranaggio(84,.00295,.009,.110,False),'acciaio',g,F,(-.303,0,0));obj('fondello',tornio([(-.318,.018),(-.318,.05),(-.311,.105),(-.307,.112),(-.3035,.112),(-.3035,.018)],64),'allu',g,F);obj('innesto',cil(.017,-.352,-.31),'acciaio',g,F)
    # ruote
    M['g']={}
    for n,(za,zb) in ZZ.items():
        m=2*DI/(za+zb);x=XG[n];A_=A1 if n%2 else A2;fa=.0225 if n%2 else .0205
        if n in MOB: o=vuoto('fA',G,(x,0,YA));a=obj('rA',ingranaggio(za,m,.0215,fa+.004,True,1),'acciaio',g,o);b=obj('rB',ingranaggio(zb,m,.0215,.0205,True,-1),'acciaio',g,B,(x,0,0))
        else: o=vuoto('fB',G,(x,0,YB));a=obj('rA',ingranaggio(za,m,.0215,fa if za>16 else .0225,za>20,1),'acciaio',g,A_,(x,0,0));b=obj('rB',ingranaggio(zb,m,.0215,.0245,True,-1),'acciaio',g,o)
        M['g'][n]=(o,a,b)
    # retromarcia con ruota oziosa
    mr=.0032;r1,r2,ri=14*mr/2,40*mr/2,20*mr/2;d1,d2=r1+ri,r2+ri;h=(d2*d2-d1*d1+DI*DI)/(2*DI);M['iz']=(math.sqrt(d2*d2-h*h),h-DI);ZR=(14,20,40);M['ZR']=ZR
    obj('ra',ingranaggio(14,mr,.018,.0145,False,1),'acciaio',g,A2,(XG[0],0,0));I=vuoto('oz',G,(XG[0],*M['iz']));obj('ri',ingranaggio(20,mr,.018,.01,False,-1),'acciaio',g,I);obj('rio',cil(.0098,-.03,.022),'scuro',g,I);o=vuoto('rb',G,(XG[0],0,YB));obj('rb',ingranaggio(40,mr,.018,.0245,True,1),'acciaio',g,o);M['oz'],M['rb']=I,o
    # sincronizzatori: anelli in ottone e manicotto scorrevole
    M['man']={}
    for k,(x,z,n1,n2) in XS.items():
        par=B if z==YB else (A1 if k=='57' else A2);S_=vuoto('man',par,(x,0,0));fo=.0205 if par!=A1 else .0225
        obj('mzs',tubo_cil(.040,fo,x-.008,x+.008,48),'scuro',g,par);M['man'][k]=(S_,x,obj('manic',tubo_cil(.054,.041,-.0085,.0085,64,.0012),'acciaio',g,S_),n1,n2);obj('gola',tubo_cil(.0545,.050,-.0028,.0028,64,.0005),'oro',g,S_)
        for s in (-1,1): obj('anello_o',tornio([(x+s*.0095,.036),(x+s*.0095,.0475),(x+s*.0125,.0475),(x+s*.0145,.043),(x+s*.0145,.036)],56,True),'oro',g,par)
    # rinvio laterale per l'assale posteriore e uscita frontale
    dc=math.hypot(YC,ZC-YB);mt=dc/ZT;M['ps']=math.atan2(ZC-YB,YC);M['t1']=obj('t1',ingranaggio(ZT,mt,.026,.0205,True,-1),'acciaio',g,B,(XT,0,0));M['t2']=obj('t2',ingranaggio(ZT,mt,.026,.020,True,1),'acciaio',g,C,(XT,0,0))
    obj('ruota_f',ingranaggio(44,.0021,.010,.018,True),'allu',g,B,(.352,0,0));obj('flg_f',tornio([(.326,.02),(.326,.040),(.333,.044),(.341,.044),(.344,.030),(.362,.028),(.364,.012)],48),'allu',g,B)
    for k in range(6): bullone('bff',g,B,(.357,.032*cos(k*pi/3),.032*sin(k*pi/3)),(1,0,0),.7)
    # cuscinetti
    for P,y,z,x,rr in ((A2,0,YA,.284,.0165),(B,0,YB,-.158,.0205),(B,0,YB,.306,.0205),(C,YC,ZC,-.108,.018),(C,YC,ZC,-.168,.020),(A2,0,YA,.078,.0165),(B,0,YB,.080,.0205)):
        obj('cusc',tubo_cil(rr*2,rr*1.66,x-.006,x+.006),'acciaio',g,G,(0,y,z));obj('cusi',tubo_cil(rr*1.3,rr,x-.006,x+.006),'acciaio',g,P)
        for k in range(12): q=2*pi*k/12;obj('sfera',tornio([(-rr*.18,.0001),(-rr*.13,rr*.13),(0,rr*.18),(rr*.13,rr*.13),(rr*.18,.0001)],12),'allu',g,P,(x,rr*1.48*cos(q),rr*1.48*sin(q)))
        if y==0: obj('supp',scatola((x-.005,rr*1.9,z-.016),(x+.005,.128,z+.016),.0015),'fuso',g,G)
    # centralina idraulica con elettrovalvole, sopra la scatola
    obj('centr',scatola((.052,-.045,.128),(.108,.125,.178),.006),'fuso',g,G)
    for k in range(4):
        for sx in (-1,1):
            if sx>0 and k==0: continue
            q=vuoto('ev',G,(.080+sx*.026,-.022+.041*k,.156));q.scale=(sx,1,1);obj('ev',tornio([(0,.011),(.004,.0145),(.016,.0145),(.017,.0165),(.056,.0165),(.058,.0150),(.074,.0135),(.076,.011)],32),'nero',g,q);obj('evt',tubo_cil(.0172,.0160,.022,.027,32,.0004),'allu',g,q)
    for x in (.062,.098):
        for y in (-.034,.034,.108): bullone('bce',g,G,(x,y,.1785),k=.9)
    # scatola in sezione
    from scipy.spatial import ConvexHull
    def prof(k,ra,rb):
        P=np.array([(rr*cos(q),z+rr*sin(q)) for z,rr in ((YA,ra-k),(YB,rb-k)) for q in np.linspace(0,2*pi,72,endpoint=False)]);return [tuple(p) for p in P[ConvexHull(P).vertices]]
    tg=conm(prisma([(-.6,-.7),(.020,-.7),(.020,.7),(-.6,.7)],-.6,.6),'sezione')
    f1=conm(cil(.050,.2,.5),'fuso');f1.transform(Matrix.Translation((0,0,YB)));f2=conm(cil(.055,-.6,0),'fuso')
    obj('scatola',bool_(conm(prisma(prof(0,.128,.136),-.164,.316,.004),'fuso'),[conm(prisma(prof(.008,.128,.136),-.30,.298),'fuso'),f1,tg.copy()]),None,g,G,liscio=30)
    obj('campana',bool_(conm(prisma(prof(0,.150,.140),-.335,-.166,.004),'fuso'),[conm(prisma(prof(.009,.150,.140),-.322,-.1),'fuso'),f2,tg.copy()]),None,g,G,liscio=30)
    for x,ra,rb in ((-.165,.150,.140),(.080,.128,.136),(.300,.128,.136)):
        obj('flg',bool_(conm(prisma(prof(-.009,ra,rb),x-.008,x+.008,.002),'fuso'),[conm(prisma(prof(.004,ra,rb),-.6,.6),'fuso'),tg.copy()]),None,g,G)
        for q in prof(-.0045,ra,rb)[::11]:
            if q[0]>.035: bullone('bfx',g,G,(x+.008,*q),(1,0,0),.75)
    return M
MARCE=[(0,1),(1.9,2),(3.3,3),(4.7,4),(6.3,5)]
SEL={1:(-9,2.45),3:(2.45,5.25),5:(5.25,99),2:(.75,3.85),4:(3.85,6.9),6:(6.9,99)}   # marce preselezionate dai manicotti
DTC=.20
def sel(n,t):
    if n not in SEL: return 0.
    a,b=SEL[n];return float(ease(t,a+.02,a+.30)-ease(t,b-.28,b)) if a>-9 else float(1-ease(t,b-.28,b))
def k1(t):   # 1 = frizione delle dispari
    v=1.
    for j,(t0,n) in enumerate(MARCE[1:]): e=ease(t,t0-DTC/2,t0+DTC/2);v=v*(1-e)+e*(n%2)
    return float(v)
WA=3.4
def _rap(par,t):
    w=[(sel(n,t),ZZ[n][0]/ZZ[n][1]) for n in SEL if n%2==par];s=sum(a for a,_ in w)
    if s<1e-6: b=[n for n in SEL if n%2==par and SEL[n][0]<=t+.05];return ZZ[max(b)][0]/ZZ[max(b)][1] if b else ZZ[2][0]/ZZ[2][1]
    return sum(a*r for a,r in w)/s
def _int():
    n=4000;R=[[0,0,0]]
    for i in range(n):
        t=i/n*9;i1,i2,v=_rap(1,t),_rap(0,t),k1(t);wb=WA*(v*i1+(1-v)*i2);a,b,c=R[-1];R.append([a+wb/i1*9/n,b+wb/i2*9/n,c-wb*9/n])
    return np.array(R)
_I=None
def posa_cambio(M,t):
    global _I
    if _I is None: _I=_int()
    t=max(0,min(8.99,t));q=np.linspace(0,9,4001);a1,a2,b=[float(np.interp(t,q,_I[:,k])) for k in range(3)];v=k1(t);su,giu=pi/2,-pi/2
    T(M['F'],rx=WA*t);T(M['A1'],rx=a1);T(M['A2'],rx=a2);T(M['B'],rx=b);T(M['C'],rx=ruota2(b,ZT,ZT,M['ps']))
    for n,(o,x,y) in M['g'].items():
        za,zb=ZZ[n];T(o,rx=ruota2(b,zb,za,su) if n in MOB else ruota2(a1 if n%2 else a2,za,zb,giu));s=sel(n,t);w=s*(v if n%2 else 1-v)
        for e in (x,y): col(e,max(w,.16*s))
    y,z=M['iz'];z1,z2,z3=M['ZR'];i=ruota2(a2,z1,z2,math.atan2(z,y));T(M['oz'],rx=i);T(M['rb'],rx=ruota2(i,z2,z3,math.atan2(YB-z,-y)))
    for k,(S_,x,m,n1,n2) in M['man'].items(): s1,s2=sel(n1,t),sel(n2,t);T(S_,(x+.0072*(s2-s1),0,0));col(m,max(s1*(v if n1%2 else 1-v),s2*(v if n2%2 else 1-v)))
    col(M['asse1'],.8*v);col(M['asse2'],.8*(1-v));col(M['asse2b'],.8*(1-v))
    for n in ('asseB','asseC','t1','t2'): col(M[n],.8)
    for (cs,D1),w in zip(M['fr'],(v,1-v)):
        for o in D1: col(o,w)
        for o in cs: col(o,w*.4)
# ------------------------------------------------------------------ trazione integrale
def trazione(par):
    """albero verso l'assale anteriore, differenziale anteriore e semiassi"""
    g='trasm'
    obj('cardano',tubo([(.0,0,.327),(1.14,0,.327)],.022,24,1),'acciaio',g,par);obj('haldex',tornio([(1.08,.02),(1.085,.055),(1.10,.062),(1.17,.062),(1.19,.075),(1.26,.082)],48),'fuso',g,par,(0,0,.327))
    for x in (1.3525,-1.3525):
        q=tornio([(-.11,.03),(-.10,.05),(-.07,.085),(.07,.085),(.10,.05),(.11,.03)],48);q.transform(YM)
        if x>0: obj('diffA',q,'fuso',g,par,(x,0,.327))
        for s in (-1,1): obj('semiasse',tubo([(x,s*.13,.33 if x>0 else .27),(x,s*.70,.345)],.017,20,1),'acciaio',g,par)
# ------------------------------------------------------------------ sospensioni e freni
Lp,Up,Kp=(.23,.20),(.27,.43),(.215,.585);P0,Q0=(.655,.19),(.63,.45);PR=.86
dist=lambda a,b: math.hypot(a[0]-b[0],a[1]-b[1])
def inters(a,ra,b,rb,s):
    d=dist(a,b);h=(ra*ra-rb*rb+d*d)/(2*d);k=math.sqrt(max(0,ra*ra-h*h));ux,uz=(b[0]-a[0])/d,(b[1]-a[1])/d
    return (a[0]+ux*h-s*uz*k,a[1]+uz*h+s*ux*k)
def ammort(n,g,par,l0,colr,k=1.,tri=False):
    """ammortizzatore lungo l0 lungo Y: corpo + stelo + molla"""
    Y=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
    a=vuoto(n,par);b=vuoto(n+'s',par);co=tornio([(.012,.012*k),(.014,.017*k),(l0*.52,.017*k),(l0*.53,.0145*k)],32);co.transform(Y);obj(n,co,'allu' if tri else 'fuso',g,a)
    if tri: q=tornio([(l0*.40,.018*k),(l0*.401,.0215*k),(l0*.535,.0215*k),(l0*.536,.018*k)],40);q.transform(Y);obj(n,q,'nero',g,a)
    gh=tornio([(l0*.13,.017*k),(l0*.131,.028*k),(l0*.16,.028*k),(l0*.161,.017*k)],40);gh.transform(Y);obj(n,gh,'allu',g,a)
    st=cil(.0065*k,-l0*.56,0);st.transform(Y);obj(n,st,'acciaio',g,b);pi_=tornio([(-l0*.16,.006),(-l0*.159,.028*k),(-l0*.13,.028*k),(-l0*.129,.006)],40);pi_.transform(Y);obj(n,pi_,'allu',g,b)
    for q in (a,b): obj(n,tubo_cil(.0125,.006,-.01,.01),'acciaio',g,q)
    m=molla(.0235*k,.0036*k,5 if tri else 7,1);m.transform(Y);sp=.54 if tri else .16;o=obj(n,m,colr,g,a,(0,l0*sp,0))
    if tri: M_=n
    return (a,b,o,l0,sp)
def stendi(D_,x,p,q):
    a,b,o,l0,sp=D_;l=dist(p,q);an=math.atan2(q[1]-p[1],q[0]-p[0]);T(a,(x,*p),an);T(b,(x,*q),an);T(o,sc=(1,l-l0*(.16+sp),1))
def risolvi(al):
    ll=dist(Lp,P0);a0=math.atan2(P0[1]-Lp[1],P0[0]-Lp[0])+al;P=(Lp[0]+ll*cos(a0),Lp[1]+ll*sin(a0))
    c=[inters(Up,dist(Up,Q0),P,dist(P0,Q0),s) for s in (1,-1)];return P,max(c,key=lambda q:q[1]-abs(q[0]-Q0[0])),(Lp[0]+.70*(P[0]-Lp[0]),Lp[1]+.70*(P[1]-Lp[1])+.022)
TOR=(.375,.725)
def sospensione(par,g):
    M={'l':[]}
    for s in (1,-1):
        d={'s':s};W=vuoto('lato',par);W.scale=(s,s,1);cx=pi if s>0 else 0;d['W']=W
        for nome,I,O,z,c in (('inf',Lp,P0,.0125,.17),('sup',Up,Q0,.0105,.14)):
            A=vuoto(nome,W,(0,*I));l=dist(I,O)
            for sx in (-1,1): obj(nome,tubo([(sx*c,0,0),(sx*c*.66,l*.45,0),(sx*.012,l*.97,0)],[z*1.05,z,z*1.15]),'allu',g,A);obj('boc',tubo_cil(.019,.008,sx*c-.016,sx*c+.016),'acciaio',g,A)
            if nome=='inf': obj('trav',tubo([(-c*.45,l*.70,0),(c*.45,l*.70,0)],.0105,16,1),'allu',g,A);obj('att',scatola((-.017,l*.70-.017,-.004),(.017,l*.70+.017,.030),.005),'allu',g,A)
            obj('sf',tornio([(-.016,.008),(-.01,.016),(0,.019),(.01,.016),(.016,.008)],32),'acciaio',g,A,(0,l,0));d[nome]=A
        N=vuoto('mozzo',W);d['N']=N   # origine nel giunto inferiore, z verso il superiore
        obj('montante',prisma([(-.018,-.02),(.022,-.03),(.05,.05),(.05,.2),(.01,.29),(-.03,.285),(-.02,.2),(.004,.13),(.004,.07)],-.03,.03,.006),'allu',g,N)
        Y=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
        CB=vuoto('camb',N,(0,0,.135));CB.rotation_euler=(math.radians(2.5),0,0);K=vuoto('disco',CB);d['K']=K
        for a,b in ((.070,.083),(.097,.110)):
            q=tubo_cil(.210,.122,a,b,96,.0015);q.transform(Y);obj('disco',q,'ceramica',g,K)
        V=[scatola((-.003,.081,.13),(.003,.099,.204),.001,1) for _ in 'x'][0]
        for k in range(36):
            o=obj('aletta',V,'ceramica',g,K);o.rotation_euler=(0,2*pi*k/36,0)
        fo=cil(.0034,.0695,.1105,12,.0002);fo.transform(Y)
        for k in range(24):
            for j,r in enumerate((.139,.158,.178,.196)):
                q=2*pi*(k+j*.27)/24;obj('foro',fo,'nero',g,K,(r*cos(q),0,r*sin(q)))
        ca=tornio([(.045,.05),(.05,.062),(.078,.066),(.082,.119),(.1,.119),(.103,.06),(.125,.05),(.127,.036),(.15,.034),(.152,.03)],64);ca.transform(Y);obj('campana',ca,'allu',g,K)
        for k in range(10):
            q=2*pi*k/10;bullone('bd',g,K,(.108*cos(q),.1015,.108*sin(q)),(0,1,0),.8)
        dd=cil(.024,.15,.172,6);dd.transform(Y);obj('dado',dd,'arancio',g,K)
        # pinza
        def sett(r0,r1,a,b): return [(r0*cos(q),r0*sin(q)) for q in np.linspace(a,b,14)]+[(r1*cos(q),r1*sin(q)) for q in np.linspace(b,a,14)]
        PZ=vuoto('pinza',CB);Zr=Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))
        for a,b,r0,r1 in ((.04,.072,.137,.225),(.110,.138,.137,.225),(.06,.12,.213,.232)):
            q=prisma(sett(r0,r1,cx-.80,cx+.80),a,b,.005,3);q.transform(Zr);obj('pinza',q,'arancio',g,PZ)
        for k in (-.6,-.2,.2,.6):
            q=cil(.0165,.137,.141);q.transform(Y);obj('pist',q,'allu',g,PZ,(.180*cos(cx+k),0,.180*sin(cx+k)))
        d['pz']=PZ
        d['am']=ammort('am',g,W,.50,'arancio',1.5);q=tornio([(0,.004),(.002,.017),(.012,.0185),(.125,.0185),(.137,.017),(.139,.004)],32);q.transform(YM);obj('serb',q,'nero',g,d['am'][0],(-.062,.150,0));obj('serb',tubo([(-.062,.155,0),(-.045,.130,0),(-.02,.11,0)],.0085),'fuso',g,d['am'][0]);M['l'].append(d)
        # torre e telaietto anteriore
        for sx in (-1,1): obj('tl',prisma([(.262,.40),(.300,.40),(.405,.700),(.405,.752),(.345,.752),(.330,.700)],sx*.048-.006,sx*.048+.006,.004),'allu',g,W)
        obj('perno_t',cil(.0075,-.062,.062),'acciaio',g,W,(0,*TOR));obj('tl',scatola((-.055,.335,.738),(.055,.412,.752),.004),'allu',g,W)
        for x in (-.17,.17): obj('tl',tubo([(x,Lp[0]-.012,Lp[1]),(x*.95,Up[0]-.02,Up[1])],.013,16,1),'scuro',g,W);obj('tl',tubo([(x*.82,Up[0]-.012,Up[1]),(x*.32,.345,.715)],.011,16,1),'scuro',g,W)
        for (y,z),x in ((Lp,.19),(Up,.16)): obj('tl',tubo([(-x,y-.012,z),(x,y-.012,z)],.013,16,1),'scuro',g,W)
    for x in (-.17,.17): obj('tl',tubo([(x,-Lp[0],Lp[1]),(x,Lp[0],Lp[1])],.013,16,1),'scuro',g,par);obj('tl',tubo([(x*.95,-Up[0],Up[1]),(x*.95,Up[0],Up[1])],.013,16,1),'scuro',g,par)
    obj('tl',tubo([(0,-.335,.742),(0,.335,.742)],.015,20,1),'carbonio',g,par)
    return M
def posa_sosp(M,al,gi=0):
    P,Q,S=risolvi(al)
    for d in M['l']:
        T(d['inf'],rx=math.atan2(P[1]-Lp[1],P[0]-Lp[0]));T(d['sup'],rx=math.atan2(Q[1]-Up[1],Q[0]-Up[0]))
        T(d['N'],(0,*P),math.atan2(Q[1]-P[1],Q[0]-P[0])-math.atan2(Q0[1]-P0[1],Q0[0]-P0[0]));T(d['K'],rot=(0,gi,0));stendi(d['am'],0,S,TOR)
# ------------------------------------------------------------------ monoscocca (forma indicativa)
def telaio(par):
    g='telaio'
    fi=[(-.43,.12),(1.1,.12),(1.2,.2),(1.2,.5),(1.0,.62),(.86,.6),(.62,.46),(-.12,.44),(-.30,.62),(-.43,.7)]
    def lat(P,y0,y1,w):
        m=prisma(P,y0,y1,w,3);m.transform(Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))));return m
    m=conm(lat(fi,-.68,.68,.02),'carbonio')
    cav=[conm(lat([(-.36,.17),(1.06,.17),(1.1,.24),(1.05,.8),(-.18,.8),(-.36,.6)],y0,y1,.015),'carbonio') for y0,y1 in ((-.60,-.16),(.16,.60))]
    ap=conm(lat([(1.25,.17),(1.25,.9),(-.6,.9),(-.6,.17)],-.14,.14,.01),'carbonio')
    obj('vasca',bool_(m,cav+[ap]),None,g,par,liscio=30)
    for s in (-1,1): obj('arco',tubo([(-.39,s*.6,.6),(-.38,s*.55,.9),(-.34,s*.4,1.02),(-.33,0,1.06)],[.035,.028,.026,.026]),'carbonio',g,par)
    for y in (-.3,.3):
        for x in (-.435,1.205):
            obj('pt',conm(cil(.022,x-.008,x+.008),'allu'),None,g,par,(0,y,.3))
