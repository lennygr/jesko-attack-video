"""Motore V8, cambio LST, sospensioni Triplex, freni, telaio.
Fonti: scheda tecnica e foto ufficiali Koenigsegg (motore, Triplex, barra a Z); brevetto US 2022/0128127 A1
(ordine degli ingranaggi, denti, posizione delle frizioni) e targhetta dei rapporti di un cambio di serie."""
from base import *
RM=.0476;LB=.155;H=.03;DK=RM+LB+H;PAS=.108;S2=math.sqrt(.5)
XC=[(1.5-i)*PAS for i in range(4)]            # cilindro 1 davanti
THR=[0,pi,pi,0]
BANCO={'A':(pi/4,.0115),'B':(3*pi/4,-.0115)}  # A lato +y, B lato camera (in sezione)
PMS={'A':[45,225,585,405],'B':[135,315,675,495]}  # accensioni ogni 90 gradi
def U(b,d,v=0):
    a=BANCO[b][0];s=1 if b=='A' else -1   # v positivo verso l'esterno
    return (d*cos(a)+v*S2*s, d*sin(a)-v*S2)
def alzata(c,pk,h=.0088):
    d=(c-pk+360)%720-360
    return h*cos(pi/2*d/125)**2 if abs(d)<125 else 0
ASP,SCA=468,252
def motore(E):
    MZ=vuoto('meta_tolta',E)
    M={'mz':MZ,'rot':vuoto('albero',E),'pist':[],'biel':[],'valv':[],'camme':[],'fuoco':[],'gir':[]};g='motore'
    def sez(n,me,cav,tg,mat=None):
        cp=[m.copy() for m in cav]
        obj(n,bool_(me.copy(),cav+tg),mat,g,E,liscio=30)
        if tg: tt=[conm(m,'fuso') if 0 else m.copy() for m in tg];a=bool_(me,cp) if cp else me;obj(n+'_m',bool_(a,tt,'INTERSECT'),mat,'mezzo',MZ,liscio=30)
    # --- blocco
    taglio=conm(prisma([(0,0),(-.6,.6),(-1.2,0),(0,-1.2),(.6,-.6)],-.4,.4),'sezione')
    P=[(-.112,-.1),(.112,-.1),(.125,.02),U('A',DK,.062),U('A',DK,-.062),(0,.1),U('B',DK,-.062),U('B',DK,.062),(-.125,.02)]
    bl=conm(prisma(P,-.231,.231,.004),'fuso');buchi=[]
    for i,x in enumerate(XC):
        buchi.append(conm(cil(.084,x-.045,x+.045,64),'fuso'))
        for b in 'AB':
            c=cil(.046,.05,DK+.01,64,0.0001);c.materials.append(MAT['acciaio']);a=BANCO[b][0]
            c.transform(Matrix.Translation((x+BANCO[b][1],0,0))@Matrix.Rotation(a,4,'X')@Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))));buchi.append(c)
    buchi.append(conm(cil(.031,-.3,.3,48),'fuso'))
    sez('blocco',bl,buchi,[taglio])
    # nervature sul lato intero
    for x in XC+[-.2]: obj('nerv',scatola((x-.004+.0,.118,-.095),(x+.004,.131,.03),.002),'fuso',g,E)
    pan=conm(prisma([(-.1,-.135),(.1,-.135),(.112,-.101),(-.112,-.101)],-.231,.231,.004),'fuso')
    sez('coppa',pan,[],[taglio])
    # --- teste
    for b in 'AB':
        a=BANCO[b][0];rot=Matrix.Rotation(a,4,'X');x0,x1=-.225+BANCO[b][1],.225+BANCO[b][1]
        t=conm(prisma([(DK+.001,-.066),(DK+.001,.066),(DK+.088,.074),(DK+.088,-.074)],x0,x1,.003),'fuso')
        cav=[]
        for v in (-.034,.034): cav.append(conm(prisma([(DK+.05,v-.017),(DK+.05,v+.017),(DK+.1,v+.024),(DK+.1,v-.024)],x0+.012,x1-.012),'fuso'))
        for x in XC:
            c=cil(.0445,DK-.01,DK+.011,48,.0001);c.transform(Matrix(((0,0,1,x+BANCO[b][1]),(1,0,0,0),(0,1,0,0),(0,0,0,1))));cav.append(conm(c,'fuso'))
        cp=conm(prisma([(DK+.089,-.076),(DK+.089,.076),(DK+.118,.074),(DK+.136,.052),(DK+.136,-.052),(DK+.118,-.074)],x0-.004,x1+.004,.007,4),'carbonio')
        cc=[conm(prisma([(DK+.08,-.068),(DK+.08,.068),(DK+.114,.066),(DK+.129,.048),(DK+.129,-.048),(DK+.114,-.066)],x0+.004,x1-.004),'nero')]
        for q in [t]+cav+[cp]+cc: q.transform(rot)
        ta=[conm(prisma([(0,0),(-.6,.6),(-1.2,0),(0,-1.2),(.6,-.6)],-.4,.4),'sezione')] if b=='B' else []
        sez('testa'+b,t,cav,ta);sez('coperchio'+b,cp,cc,ta)
        for k in range(9):
            nx=x0+.03+k*(x1-x0-.06)/8
            for sg in (((-1,1) if b=='A' else (-1,))):
                n_=prisma([(DK+.0915,sg*.0775),(DK+.0915,sg*.0755),(DK+.118,sg*.0735),(DK+.118,sg*.0765)],nx-.008,nx+.008,.0008,1);n_.transform(rot);obj('costa',n_,'carbonio',g,E)
            if b=='B': n_=prisma([(DK+.0915,.0775),(DK+.0915,.0755),(DK+.118,.0735),(DK+.118,.0765)],nx-.008,nx+.008,.0008,1);n_.transform(rot);obj('costa',n_,'carbonio','mezzo',MZ)
        s=1 if b=='A' else -1
        for k in range(5):
            x=x0+.02+k*(x1-x0-.04)/4
            for v in (-.064,.064):
                m_=b=='B' and v>0;y,z=U(b,DK+.1185,v);y2,z2=U(b,1,0);bullone('bul','mezzo' if m_ else g,MZ if m_ else E,(x,y+s*S2*.002,z+.002),(0,y2,z2),.8)
    # --- albero a gomiti
    rot=M['rot'];jx=[-.216-.012]+[(1-i)*PAS for i in range(3)][::-1]+[.228]
    for x in [2*PAS,PAS,0,-PAS,-2*PAS]: obj('perno',cil(.028,x-.0135,x+.0135),'acciaio',g,rot)
    obj('codolo',cil(.022,.216,.27),'acciaio',g,rot);obj('flangia',cil(.045,-.247,-.236),'acciaio',g,rot)
    for i,x in enumerate(XC):
        a=THR[i];py,pz=RM*cos(a),RM*sin(a)
        obj('perno_b',tornio([(-.0245+x,.021),(-.0235+x,.022),(x+.0235,.022),(x+.0245,.021)]),'acciaio',g,rot,(0,py,pz)).name='pb'
        W=[(RM*cos(a)+.031*cos(a+q),RM*sin(a)+.031*sin(a+q)) for q in np.linspace(-pi/2,pi/2,14)]+[(.077*cos(a+q),.077*sin(a+q)) for q in np.linspace(pi*.68,pi*1.32,18)]
        for s in (-1,1):
            q=x+s*.0325;obj('spalla',prisma(W,q-.0075,q+.0075,.0022),'acciaio',g,rot)
    pul=tornio([(.27,.02),(.27,.055),(.273,.058),(.277,.053),(.281,.058),(.285,.053),(.289,.058),(.293,.055),(.293,.02)],64);obj('puleggia',pul,'scuro',g,rot)
    # --- bielle, pistoni, valvole
    big=lambda:None
    anello=tubo_cil(.0325,.0222,-.0098,.0098);picc=tubo_cil(.0165,.0105,-.0095,.0095)
    fus=prisma([(.029,-.0105),(.029,.0105),(LB-.013,.0078),(LB-.013,-.0078)],-.0068,.0068,.0015);inc=prisma([(.036,-.0058),(.036,.0058),(LB-.022,.0038),(LB-.022,-.0038)],-.0074,.0074,.0006)
    R=.0452;pr=[(-.026,R-.003),(-.0255,R-.0008),(.008,R-.0006)]
    for q in (.0095,.0155,.0215): pr+=[(q,R-.0002),(q+.0001,R-.0028),(q+.0022,R-.0028),(q+.0023,R-.0002)]
    pr+=[(.029,R-.0004),(.030,R-.0014)]
    ps=anelli([cerchio(R-.006,-.0255,64),cerchio(R-.003,-.026,64)]+[cerchio(r,x,64) for x,r in pr]+[cerchio(R-.008,.0305,64),cerchio(R-.02,.0325,64),cerchio(R-.034,.0335,64),cerchio(.002,.0338,64)],False,True)
    ps.transform(Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))   # asse pistone lungo Y locale
    spin=cil(.0102,-.034,.034)
    fu=cil(.0446,0,1,48,.0001);fu.transform(Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))
    val_=tornio([(0,.0165),(.0012,.0168),(.003,.0158),(.007,.0062),(.013,.0031),(.068,.003),(.069,.002)],32)
    bic=tubo_cil(.0148,.012,.061,.0785,32);bicc=cil(.0148,.0765,.0785,32);mol=molla(.0105,.0014,5.5,.027)
    for q in (val_,bic,bicc,mol): q.transform(Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))
    for b in 'AB':
        a,off=BANCO[b]
        for i,x in enumerate(XC):
            B=vuoto('biella',E)
            for m,n in ((anello,'allu'),(fus,'allu'),(inc,'scuro')): obj('biella',m,n,g,B)
            obj('biella',picc,'allu',g,B,(0,LB,0));M['biel'].append((B,b,i,x+off))
            Pp=vuoto('pistone',E);obj('pistone',ps,'allu',g,Pp);obj('spinotto',spin,'acciaio',g,Pp);M['pist'].append((Pp,b,i,x+off))
            M['fuoco'].append((obj('scoppio',fu,'fuoco',g,E,rx=a),b,i,x+off))
            for lato,pk in ((-1,ASP),(1,SCA)):
                if b=='A': continue        # le valvole del banco intero non si vedono
                for dx in (-.0185,.0185):
                    o=vuoto('valvola',E);obj('valvola',val_,'acciaio',g,o);obj('punteria',bic,'scuro',g,o);obj('punteria',bicc,'scuro',g,o)
                    k=obj('molla',mol,'arancio' if 0 else 'acciaio',g,E,rx=a);M['valv'].append((o,k,b,i,x+off+dx,lato*.034,pk))
        if b=='A': continue
        for lato,pk in ((-1,ASP),(1,SCA)):
            C=vuoto('camme',E,(0,*U(b,DK+.0985,lato*.034)));obj('camme',cil(.0105,-.232,.212),'acciaio',g,C)
            ac=a+pi
            for i,x in enumerate(XC):
                for dx in (-.0185,.0185):
                    L=[]
                    for xx,k in ((-.0065,.0008),(-.0057,0),(.0057,0),(.0065,.0008)):
                        L.append([(x+off+dx+xx,(q-k)*cos(t),(q-k)*sin(t)) for t in np.linspace(0,2*pi,72,endpoint=False) for q in (.0148+alzata(math.degrees(2*(ac-t))-PMS[b][i],pk),)])
                    obj('lobo',anelli(L),'acciaio',g,C)
            M['camme'].append(C)
    # --- aspirazione in carbonio
    obj('plenum',prisma([(-.085,.302),(.085,.302),(.1,.33),(.092,.375),(.06,.395),(-.06,.395),(-.092,.375),(-.1,.33)],-.205,.205,.012,4),'carbonio',g,E)
    obj('coperchio_pl',prisma([(-.062,.396),(.062,.396),(.056,.403),(-.056,.403)],-.19,.19,.002),'allu',g,E)
    for x in XC:
        for s,b in ((1,'A'),(-1,'B')):
            y,z=U(b,DK+.045,-.07);obj('condotto',tubo([(x+BANCO[b][1],s*.055,.312),(x+BANCO[b][1],s*.075,.285),(x+BANCO[b][1],y*.9,z+.028),(x+BANCO[b][1],y+s*.006,z-.006)],[.024,.022,.0205]),'carbonio',g,E)
    # condotti in carbonio con farfalle rivolte verso l'esterno, rampe carburante
    for sg in (-1,1):
        obj('corno',tubo([(-.0,sg*.012,.385),(-.0,sg*.045,.432),(-.0,sg*.105,.452),(-.0,sg*.19,.45),(-.0,sg*.225,.447)],[.034,.033,.032,.034,.036]),'carbonio',g,E)
        q=tubo_cil(.044,.036,0,.05);q.transform(Matrix(((0,-1,0,0),(sg,0,0,0),(0,0,1,0),(0,0,0,1))));obj('farfalla',q,'allu',g,E,(0,sg*.226,.447))
        q=cil(.0355,.02,.0225);q.transform(Matrix(((0,-1,0,0),(sg,0,0,0),(0,0,1,0),(0,0,0,1))));obj('farf',q,'oro',g,E,(0,sg*.226,.447))
        obj('attuatore',scatola((-.022,min(sg*.232,sg*.272),.49),(.028,max(sg*.232,sg*.272),.522),.006),'nero',g,E)
        obj('rampa',cil(.0075,-.19,.19),'allu',g,E,(0,sg*.108,.318))
        for x in XC:
            obj('iniettore',tubo([(x,sg*.108,.318),(x,sg*.118,.292),(x,sg*.127,.268)],[.007,.0062,.0045]),'nero',g,E);obj('inie',tubo([(x,sg*.1145,.301),(x,sg*.1195,.288)],.0082),'arancio',g,E)
    M['viti']=[]
    for i in (0,1,3,4):
        for s in (-1,1):
            p=(-.172+i*.086,s*.047,.4035);M['viti'].append((bullone('vite',g,E,p,k=.95),p,i*2+(s>0)))
    # distribuzione (carter)
    di=conm(prisma([(-.1,-.1),(.1,-.1),(.125,.02),U('A',DK+.085,.07),U('A',DK+.125,.045),U('A',DK+.125,-.05),(0,.13),U('B',DK+.125,-.05),U('B',DK+.125,.045),U('B',DK+.085,.07),(-.125,.02)],.2435,.264,.005),'fuso')
    sez('carter',di,[conm(cil(.03,.2,.3),'fuso')],[taglio])
    for b in 'AB':
        for d_,v in ((DK+.112,-.045),(DK+.112,.04),(DK+.02,.078),(DK+.075,.066),(DK-.05,-.05)):
            m_=b=='B' and v>0;y,z=U(b,d_,v);bullone('bc','mezzo' if m_ else g,MZ if m_ else E,(.2645,y,z),(1,0,0),1.05)
    for y,z in ((-.085,-.085),(.085,-.085)): m_=y<0;bullone('bc','mezzo' if m_ else g,MZ if m_ else E,(.2645,y,z),(1,0,0),1.05)
    # accessori frontali: posizioni misurate sulla foto ufficiale del motore (y, z, raggio)
    def pul_(y,z,rr,x0,x1,par,gg,foro=.012,mat='nero'):
        L=x1-x0;q=tornio([(0,foro),(0,rr*.6),(L*.15,rr*.62),(L*.15,rr*.9),(0,rr*.93),(0,rr),(L*.12,rr*1.03),(L*.24,rr*.97),(L*.36,rr*.97),(L*.48,rr*.97),(L*.6,rr*.97),(L*.76,rr*.97),(L*.88,rr*1.03),(L,rr),(L,rr*.93),(L*.8,rr*.88),(L*.8,rr*.5),(L*.95,rr*.3),(L*.95,foro)],56,True);v_=vuoto('pul',par,(x0,y,z));obj('pul',q,mat,gg,v_);obj('pulp',cil(foro*1.02,L*.3,L*1.05),'acciaio',gg,v_)
        for k in range(4): bullone('bp',gg,v_,(L*.955,rr*.24*cos(k*pi/2+.6),rr*.24*sin(k*pi/2+.6)),(1,0,0),.62)
        M['pul'].append((v_,rr))
    M['pul']=[]
    al_=tornio([(0,.03),(0,.058),(.008,.066),(.03,.066),(.038,.058),(.04,.03)],56);obj('altern',al_,'fuso',g,E,(.222,0,.34))
    for k in range(20):
        q=2*pi*k/20;obj('altf',prisma([(.044*cos(q-.06),.044*sin(q-.06)),(.062*cos(q-.05),.062*sin(q-.05)),(.062*cos(q+.05),.062*sin(q+.05)),(.044*cos(q+.06),.044*sin(q+.06))],.2555,.2628),'nero',g,E,(0,0,.34))
    pul_(0,.34,.03,.268,.294,E,g,.008);pul_(.019,.173,.06,.268,.294,E,g);pul_(-.13,.22,.034,.268,.292,E,g,.01);pul_(-.112,.098,.032,.268,.292,E,g,.01)
    obj('compr',tornio([(.13,.03),(.13,.048),(.255,.05),(.262,.044),(.262,.02)],48),'fuso','mezzo',MZ,(0,-.208,0));pul_(-.208,0,.05,.268,.294,MZ,'mezzo')
    obj('pompa',tornio([(.15,.03),(.15,.044),(.258,.046),(.262,.03)],48),'nero',g,E,(0,.3075,-.044));pul_(.3075,-.044,.043,.268,.29,E,g);pul_(.14,0,.027,.268,.29,E,g,.009)
    obj('staffa_p',prisma([(.1,-.09),(.12,-.055),(.29,.005),(.35,-.03),(.33,-.095),(.29,-.1)],.25,.262,.004),'nero',g,E)
    obj('tendi',prisma([(-.2,.19),(-.17,.17),(-.095,.115),(-.1,.075),(-.13,.08),(-.215,.135),(-.225,.165)],.292,.299,.003),'allu',g,E)
    def cinghia(C_,x0,x1,par,gg,sp=.0035):
        from scipy.spatial import ConvexHull
        P_=np.array([(y+(rr+.0015)*cos(q),z+(rr+.0015)*sin(q)) for y,z,rr in C_ for q in np.linspace(0,2*pi,72,endpoint=False)]);h=P_[ConvexHull(P_).vertices];c_=h.mean(0)
        n_=np.roll(h,-1,0)-np.roll(h,1,0);n_=np.c_[n_[:,1],-n_[:,0]];n_/=np.linalg.norm(n_,axis=1)[:,None];e_=h+n_*sp
        obj('cinghia',anelli([[(x0,*p) for p in h],[(x0,*p) for p in e_],[(x1,*p) for p in e_],[(x1,*p) for p in h]],True),'nero',gg,par)
    cinghia([(0,.34,.03),(0,0,.0565),(-.208,0,.05)],.273,.289,MZ,'mezzo');cinghia([(0,0,.032),(.3075,-.044,.043)],.298,.31,E,g)
    pp=tornio([(.294,.012),(.294,.032),(.297,.0335),(.311,.0335),(.314,.032),(.314,.012)],48);obj('pulint',pp,'scuro',g,rot)
    # --- turbine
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
    for s in (-1,1):
        PA,gg=(E,g) if s>0 else (MZ,'mezzo')
        Tt=vuoto('turbo',PA,(.03,s*.375,.03));Tt.scale=(1,s,1)
        C=vuoto('c',Tt,(.055,0,0));obj('chiocciola',ch,'allu',gg,C);obj('uscita',usc,'allu',gg,C);obj('corpo',cor,'allu',gg,C)
        Z=vuoto('t',Tt,(-.055,0,0));Z.scale=(-1,-1,1);obj('chiocciola_t',ch,'ghisa',gg,Z);obj('uscita_t',usc,'ghisa',gg,Z);obj('corpo_t',cor,'ghisa',gg,Z)
        obj('centrale',tornio([(-.04,.05),(-.034,.052),(-.03,.034),(.03,.034),(.034,.052),(.04,.05)]),'fuso',gg,Tt)
        for k in range(8): bullone('bt',gg,C,(.0165,.0595*cos(k*pi/4),.0595*sin(k*pi/4)),(1,0,0),.6)
        for k in range(20):   # corona di fori attorno all'aspirazione, come nella foto
            q=2*pi*k/20;obj('foroT',FT,'nero',gg,C,(.0462,.0425*cos(q),.0425*sin(q)))
        G=vuoto('girante',C);obj('mozzo',mz,'allu',gg,G);obj('pale',pa,'allu',gg,G);obj('dado',cil(.0055,.04,.05,6,.0005),'arancio',gg,G);M['gir'].append(G)
        y,z=U('A',DK+.045,.066)
        for i,x in enumerate(XC): obj('collettore',tubo([(x+BANCO['A' if s>0 else 'B'][1],s*y,z),(x*.93,s*(y+.05),z-.028),(x*.45-.012,s*(y+.066),z-.012-.004*i),(-.026,s*(.2905+.002*i),.135-.003*i),(-.025,s*.29,.09)],[.0175,.0175,.0175,.017,.0165]),'ghisa',gg,PA)
        obj('scarico',tubo([(-.075,s*.375,.03),(-.12,s*.375,.03),(-.17,s*.365,.045),(-.22,s*.34,.075)],[.036,.036,.038,.038]),'ghisa',gg,PA)
    return M
def posa_motore(M,ph,t,avv=1.,mz=(0,0,0)):
    """ph: angolo albero in gradi; avv: 0..1 avanzamento viti"""
    p=math.radians(ph);T(M['rot'],rx=p)
    st={}
    for (o,b,i,x) in M['pist']:
        a=BANCO[b][0];th=p+THR[i]-a;s=RM*cos(th)+math.sqrt(LB*LB-(RM*sin(th))**2);st[b,i]=s
        T(o,(x,*U(b,s)),a)
    for (o,b,i,x) in M['biel']:
        q=p+THR[i];y,z=RM*cos(q),RM*sin(q);Y,Z=U(b,st[b,i]);T(o,(x,y,z),math.atan2(Z-z,Y-y))
    for (o,b,i,x) in M['fuoco']:
        c=(ph-PMS[b][i])%720;top=st[b,i]+H;T(o,(x,*U(b,top+.0005)),sc=(1,max(.003,DK+.0095-top),1));col(o,.75*max(0,1-c/95)**1.3 if c<95 else 0)
    for (o,k,b,i,x,v,pk) in M['valv']:
        l=alzata(ph-PMS[b][i],pk);T(o,(x,*U(b,DK+.0065-l,v)),BANCO[b][0]);T(k,(x,*U(b,DK+.05,v)),sc=(1,(.0325-l)/.0275,1))
    for C in M['camme']: T(C,rx=p/2)
    for s,G in zip((1,-1),M['gir']): T(G,rx=t*11*s)
    for v_,rr in M['pul']: T(v_,rx=p*.0565/rr)
    T(M['mz'],mz)
    for o,p0,i in M['viti']:
        q=ease(avv,i*.06,i*.06+.42);h=(1-q)
        T(o,(p0[0],p0[1],p0[2]+.05*h));r=Vector((1,0,0)).rotation_difference(Vector((0,0,1)));w=(Matrix.Rotation(-h*22,3,'Z').to_quaternion()@r)
        o.rotation_quaternion=w
        if _kq(o,tuple(round(e,4) for e in w)): o.keyframe_insert('rotation_quaternion',frame=REC['f'])
from base import _k
def _kq(o,v): return _k(o,'rotation_quaternion',v)
# ------------------------------------------------------------------ cambio
# Denti, ordine lungo gli alberi e posizione delle frizioni: brevetto, FIG. 3-5. Le somme dei denti variano, l'interasse no.
AB,BC=.100,.115;YA,YB,YC=AB,0,-BC
Z1=[(30,48),(34,42),(39,38)];Z2=[(20,59),(32,45),(46,31)];X1=[.150,.066,-.018];X2=[.108,.024,-.068];XR=-.114
RAPP=[4.7200,3.6441,2.8744,2.2500,1.7371,1.3702,1.0783,.8325,.6566]
PIG,COR=11,38;XP=-.165;RCO=.1;XD=XP-RCO     # coppia conica 3,45 e centro del differenziale
ELI=math.tan(math.radians(24))
def conico(z,r,ap,L,foro,n=5):
    """ruota conica: base in x=0, apice in x=ap"""
    m=2*r/z;P=[]
    for i in range(z):
        c=2*pi*i/z
        for dr,w in ((-1.15*m,-.5),(-1.1*m,-.40),(0,-.25),(.8*m,-.13),(.8*m,.13),(0,.25),(-1.1*m,.40)): P.append((r+dr,c+w*2*pi/z))
    A=[]
    for k in range(n+1):
        x=L*k/n;f=1-x/ap;tw=.35*x/abs(ap)*(1 if ap>0 else -1);A.append([(x,q*f*cos(a+tw),q*f*sin(a+tw)) for q,a in P])
    b=lambda x,q:[(x,q*cos(a),q*sin(a)) for _,a in P]
    return anelli([b(-abs(L)*.25*(1 if L>0 else -1),foro),b(-abs(L)*.25*(1 if L>0 else -1),r*.93)]+A+[b(L,foro)],True)
def cambio(G):
    M={};g='cambio';A,B,C=[vuoto('albero_'+n,G,(0,0,z)) for n,z in (('A',YA),('B',YB),('C',YC))];M['A'],M['B'],M['C']=A,B,C
    M['asseA']=obj('asseA',tornio([(-.135,.0115),(-.133,.013),(.186,.013),(.188,.0165),(.202,.0165),(.204,.0145),(.232,.0145),(.234,.0125)]),'acciaio',g,A)
    M['asseB']=obj('asseB',cil(.013,-.140,.176),'acciaio',g,B);M['asseC']=obj('asseC',cil(.0145,-.168,.142),'acciaio',g,C)
    for k in range(18): o=obj('scan',scatola((.206,-.0012,.0138),(.231,.0012,.0163),.0004,1),'acciaio',g,A);o.rotation_euler=(2*pi*k/18,0,0)
    M['g1']=[];M['g2']=[];M['fr']=[];RF=.0435
    foroc=cil(.0021,0,.0014,10,.0001);foroc.transform(Matrix(((0,0,1,0),(0,1,0,0),(1,0,0,0),(0,0,0,1))))
    def frizione(gear,asse,x):
        """cestello solidale alla ruota folle, mozzo sull'albero, dischi alternati (FIG. 7-8); sta dal lato motore"""
        F=vuoto('cest',gear,(.0095,0,0));H=vuoto('mozzo',asse,(x+.0095,0,0));D1=[];LL=.0225
        cs=[obj('cest',tubo_cil(RF,.018,0,.0022,64,.0006),'allu',g,F),obj('cest',tubo_cil(RF,RF-.0042,LL-.0028,LL,64,.0006),'allu',g,F)]
        for k in range(12):
            q=2*pi*k/12;w=.17;P=[(rr*cos(q+a),rr*sin(q+a)) for rr,ss in ((RF-.0036,1),(RF,-1)) for a in (np.linspace(-w,w,5)[::ss])];cs.append(obj('cest',prisma(P,.0016,LL-.0016,.0005,1),'allu',g,F))
            cs.append(obj('foroc',foroc,'nero',g,F,(.0115,RF*cos(q),RF*sin(q)),q)) if 0 else None
        for k in range(8): D1.append(obj('disco',tubo_cil(RF-.004,.0235,.0034+k*.0021,.0034+k*.0021+.0014,48,.0003),'frizione' if k%2 else 'acciaio',g,F if k%2 else H))
        obj('mozzo',tubo_cil(.0245,.0125,.003,.0205,48),'scuro',g,H);obj('collare',tubo_cil(.034,.0135,.0205,.0262,48,.001),'allu',g,H)
        for k in range(6): bullone('bm',g,H,(.0262,.0285*cos(k*pi/3),.0285*sin(k*pi/3)),(1,0,0),.42)
        M['fr'].append((cs,D1));return F
    def ruota(z,mod,w,foro,par,x,nome,eli): return obj(nome,ingranaggio(z,mod,w,foro,True,eli),'acciaio',g,par,(x,0,0) if par in (A,B,C) else (0,0,0))
    for i,(za,zb) in enumerate(Z1):             # primo gruppo: frizioni sull'albero d'ingresso
        m=2*AB/(za+zb);o=vuoto('g1a',G,(X1[i],0,YA));a=ruota(za,m,.0175,.0165,o,0,'1a',1);b=ruota(zb,m,.017,.0125,B,X1[i],'1b',-1);frizione(o,A,X1[i]);M['g1'].append((o,a,b))
    for i,(zc,zd) in enumerate(Z2):             # secondo gruppo: 2A e 2B sull'uscita, 2C sull'intermedio
        m=2*BC/(zc+zd)
        if i<2: o=vuoto('g2d',G,(X2[i],0,YC));d=ruota(zd,m,.0175,.0165,o,0,'2d',-1);c=ruota(zc,m,.018,.0125,B,X2[i],'2c',1);frizione(o,C,X2[i])
        else: o=vuoto('g2c',G,(X2[i],0,YB));c=ruota(zc,m,.0175,.0165,o,0,'2c',1);d=ruota(zd,m,.018,.014,C,X2[i],'2d',-1);frizione(o,B,X2[i])
        M['g2'].append((o,c,d))
    # retromarcia: 26 denti sull'ingresso, ruota oziosa, 39 sull'intermedio con la settima frizione
    mr=.0022;ruota(26,mr,.0155,.0125,A,XR,'ra',1);r1,r2,ri=13*mr,19.5*mr,9*mr;d1,d2=r1+ri,r2+ri;h=(d2*d2-d1*d1+AB*AB)/(2*AB);M['iz']=(-math.sqrt(d2*d2-h*h),h)
    I=vuoto('oziosa',G,(XR,*M['iz']));ruota(18,mr,.0155,.008,I,0,'ri',-1);obj('rio',cil(.0078,-.016,.016),'scuro',g,I);o=vuoto('rb',G,(XR,0,YB));ruota(39,mr,.0155,.0165,o,0,'rb',1);frizione(o,B,XR);M['oz'],M['rb']=I,o
    # cuscinetti e supporti sulla parete
    for P,z,x,rr in ((A,YA,.196,.0165),(A,YA,-.1275,.0118),(B,YB,.169,.0125),(B,YB,-.1335,.0125),(C,YC,.1355,.014),(C,YC,-.095,.014)):
        obj('cusc',tubo_cil(rr*2,rr*1.66,x-.005,x+.005),'acciaio',g,G,(0,0,z));obj('cusi',tubo_cil(rr*1.3,rr,x-.005,x+.005),'acciaio',g,P)
        for k in range(12):
            q=2*pi*k/12;obj('sfera',tornio([(-rr*.18,.0001),(-rr*.13,rr*.13),(0,rr*.18),(rr*.13,rr*.13),(rr*.18,.0001)],12),'allu',g,P,(x,rr*1.48*cos(q),rr*1.48*sin(q)))
        if -.13<x<.16: obj('supp',tubo_cil(rr*2+.007,rr*2,x-.005,x+.005),'fuso',g,G,(0,0,z));obj('supp',scatola((x-.0045,rr*2+.003,z-.014),(x+.0045,.112,z+.014),.0015),'fuso',g,G)
    # coppia conica, differenziale e flange (FIG. 1 e foto ufficiali)
    rp=RCO*PIG/COR;M['pig']=obj('pignone',conico(PIG,rp,-RCO,-.034,.004),'acciaio',g,C,(XP,0,0));K=vuoto('corona',G,(XD,0,YC));K.rotation_mode='XYZ';M['K']=K
    kq=conico(COR,RCO,rp,.034*rp/RCO*1.0,.045);kq.transform(Matrix(((0,1,0,0),(-1,0,0,0),(0,0,1,0),(0,0,0,1))));M['cor']=obj('corona',kq,'acciaio',g,K,(0,rp,0))
    def y_(m): m.transform(Matrix(((0,-1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))));return m
    obj('scatd',y_(tornio([(-.055,.02),(-.055,.034),(-.045,.052),(-.012,.056),(rp-.001,.056),(rp+.003,.088),(rp+.011,.088),(rp+.013,.056),(rp+.03,.05),(rp+.036,.03),(rp+.036,.02)],64)),'fuso',g,K)
    for k in range(12):
        q=2*pi*k/12;bullone('bcor',g,K,(.072*cos(q),rp+.0115,.072*sin(q)),(0,1,0),.9)
    for s in (-1,1):
        R=lambda x,r,a:[(x,(r+a*cos(6*q))*cos(q),(r+a*cos(6*q))*sin(q)) for q in np.linspace(0,2*pi,96,endpoint=False)]
        fl=anelli([R(0,.028,0),R(.034,.03,0),R(.036,.047,.0045),R(.0395,.049,.0045),R(.046,.049,.0045),R(.048,.047,.004),R(.047,.036,0),R(.03,.03,0),R(.03,.002,0)],False,True);y_(fl)
        q=obj('flangia',fl,'allu',g,K,(0,s*.058+(.01 if s>0 else 0),0));q.scale=(1,s,1)
        for k in range(6): bullone('bfl',g,K,(.0475*cos(k*pi/3),s*(.058+.046)+(.01 if s>0 else 0),.0475*sin(k*pi/3)),(0,s,0),.7)
    # otto elettrovalvole con sensori e accumulatore, sul retro
    for rz in (0,1):
        for k in range(4):
            y=-.066+.044*k;z=.052+.052*rz;q=vuoto('ev',G,(-.158,y,z));obj('ev',tornio([(0,.010),(-.002,.0125),(-.014,.0125),(-.015,.0165),(-.052,.0165),(-.053,.0155)][::-1],32),'allu',g,q);obj('evn',tornio([(-.075,.011),(-.074,.0135),(-.056,.0142),(-.0535,.013)],10),'nero',g,q);obj('evc',scatola((-.047,-.007,-.031),(-.029,.007,-.014),.002),'nero',g,q)
    obj('collett',scatola((-.158,-.09,.03),(-.142,.09,.126),.004),'fuso',g,G)
    # scatola in sezione
    from scipy.spatial import ConvexHull
    def prof(k):
        P=np.array([(rr*cos(q),z+rr*sin(q)) for z,rr in ((YA,.066-k),(YB,.082-k),(YC,.105-k)) for q in np.linspace(0,2*pi,60,endpoint=False)]);return [tuple(p) for p in P[ConvexHull(P).vertices]]
    es=conm(prisma(prof(0),-.142,.202,.004),'fuso');de=conm(prisma(prof(.010),-.1385,.190),'fuso')
    f1=conm(cil(.0335,.1,.4),'fuso');f1.transform(Matrix.Translation((0,0,YA)));f2=conm(cil(.036,-.4,0),'fuso');f2.transform(Matrix.Translation((0,0,YC)))
    tg=conm(prisma([(-.5,-.6),(.012,-.6),(.012,.6),(-.5,.6)],-.5,.5),'sezione')
    obj('scatola',bool_(es,[de,f1,f2,tg]),None,g,G,liscio=30)
    for x in (-.05,.09):   # flange intermedie imbullonate
        an=bool_(conm(prisma(prof(-.008),x-.009,x+.009,.002),'fuso'),[conm(prisma(prof(.004),-.3,.3),'fuso'),tg.copy()]);obj('flg',an,None,g,G)
        for q in prof(-.004)[::9]:
            if q[0]>.03: bullone('bfx',g,G,(x+.009,*q),(1,0,0),.7)
    M['cam']=vuoto('d',G,(XD,0,YC));return M
# marcia n = primo gruppo (n-1)%3 e secondo gruppo (n-1)//3: tabella FIG. 5
MARCE=[(t0,((n-1)%3,(n-1)//3),n) for t0,n in ((0,1),(1.9,2),(3.3,3),(4.7,7),(6.3,4))]
def stato_cambio(t):
    s=np.zeros((2,3));DT=.16
    for j,(t0,ab,n) in enumerate(MARCE):
        t1=MARCE[j+1][0] if j+1<len(MARCE) else 99;v=(1 if j==0 else ease(t,t0-DT/2,t0+DT/2))-ease(t,t1-DT/2,t1+DT/2)
        for r in range(2): s[r,ab[r]]+=v
    return s
WA=3.4
def _int():
    n=2000;tb=[0];tc=[0]
    for i in range(n):
        s=stato_cambio(i/n*9);wb=sum(s[0,k]*Z1[k][0]/Z1[k][1] for k in range(3))*WA;wc=sum(s[1,k]*Z2[k][0]/Z2[k][1] for k in range(3))*wb;tb.append(tb[-1]-wb*9/n);tc.append(tc[-1]+wc*9/n)
    return np.array(tb),np.array(tc)
_I=None
def posa_cambio(M,t):
    global _I
    if _I is None:_I=_int()
    t=max(0,min(8.99,t));q=np.linspace(0,9,2001);a=WA*t;b=float(np.interp(t,q,_I[0]));c=float(np.interp(t,q,_I[1]));s=stato_cambio(t);su,giu=pi/2,-pi/2
    T(M['A'],rx=a);T(M['B'],rx=b);T(M['C'],rx=c)
    for k in range(3):
        o,x,y=M['g1'][k];T(o,rx=ruota2(b,Z1[k][1],Z1[k][0],su));v=float(s[0,k]);col(x,v);col(y,v)
        o,x,y=M['g2'][k];T(o,rx=ruota2(b,*Z2[k],giu) if k<2 else ruota2(c,Z2[k][1],Z2[k][0],su));v=float(s[1,k]);col(x,v);col(y,v)
    y,z=M['iz'];i=ruota2(a,26,18,math.atan2(z-YA,y));T(M['oz'],rx=i);T(M['rb'],rx=ruota2(i,18,39,math.atan2(YB-z,-y)))
    for n in ('asseA','asseB','asseC','pig','cor'): col(M[n],.8)
    T(M['K'],rot=(0,-c*PIG/COR+pi/COR,0))
    for j,(cs,D1) in enumerate(M['fr']):
        v=float(s[0,j]) if j<3 else float(s[1,j-3]) if j<6 else 0.
        for o in D1: col(o,v)
        for o in cs: col(o,v*.45)
# ------------------------------------------------------------------ sospensioni e freni
Lp,Up,Kp=(.23,.20),(.27,.43),(.215,.585);P0,Q0=(.655,.19),(.63,.45);PR=.86
dist=lambda a,b: math.hypot(a[0]-b[0],a[1]-b[1])
def inters(a,ra,b,rb,s):
    d=dist(a,b);h=(ra*ra-rb*rb+d*d)/(2*d);k=math.sqrt(max(0,ra*ra-h*h));ux,uz=(b[0]-a[0])/d,(b[1]-a[1])/d
    return (a[0]+ux*h-s*uz*k,a[1]+uz*h+s*ux*k)
R0=(.318,.628);A20=(.2,.69)
def risolvi(al):
    ll=dist(Lp,P0);a0=math.atan2(P0[1]-Lp[1],P0[0]-Lp[0])+al;P=(Lp[0]+ll*cos(a0),Lp[1]+ll*sin(a0))
    c=[inters(Up,dist(Up,Q0),P,dist(P0,Q0),s) for s in (1,-1)];Q=max(c,key=lambda q:q[1]-abs(q[0]-Q0[0]))
    f=lambda P:(Lp[0]+PR*(P[0]-Lp[0]),Lp[1]+PR*(P[1]-Lp[1])+.02);S,S0=f(P),f(P0)
    c=[inters(Kp,dist(Kp,R0),S,dist(S0,R0),s) for s in (1,-1)];R=min(c,key=lambda q:dist(q,R0))
    be=math.atan2(R[1]-Kp[1],R[0]-Kp[0])-math.atan2(R0[1]-Kp[1],R0[0]-Kp[0])
    r=dist(Kp,A20);g=math.atan2(A20[1]-Kp[1],A20[0]-Kp[0])+be
    return P,Q,S,R,be,(Kp[0]+r*cos(g),Kp[1]+r*sin(g))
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
def sospensione(par,g):
    M={'l':[]}
    for s in (1,-1):
        d={'s':s};W=vuoto('lato',par);W.scale=(s,s,1);cx=pi if s>0 else 0;d['W']=W
        for nome,m,I,O,z,c in (('inf','allu',Lp,P0,.011,.15),('sup','carbonio',Up,Q0,.0095,.12)):
            A=vuoto(nome,W,(0,*I));l=dist(I,O)
            for sx in (-1,1):
                obj(nome,tubo([(sx*c,0,0),(sx*c*.62,l*.45,0),(sx*.012,l*.97,0)],[z*1.05,z,z*1.15]),m,g,A);obj('boc',tubo_cil(.018,.008,sx*c-.015,sx*c+.015),'acciaio',g,A)
            obj('sf',tornio([(-.016,.008),(-.01,.016),(0,.019),(.01,.016),(.016,.008)],32),'acciaio',g,A,(0,l,0));d[nome]=A
        N=vuoto('mozzo',W);d['N']=N   # origine nel giunto inferiore, z verso il superiore
        obj('montante',prisma([(-.018,-.02),(.022,-.03),(.05,.05),(.05,.2),(.01,.29),(-.03,.285),(-.02,.2),(.004,.13),(.004,.07)],-.03,.03,.006),'allu',g,N)
        Y=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
        K=vuoto('disco',N,(0,0,.135));d['K']=K
        for a,b in ((.075,.086),(.096,.107)):
            q=tubo_cil(.1975,.115,a,b,96,.0015);q.transform(Y);obj('disco',q,'ceramica',g,K)
        V=[scatola((-.003,.084,.125),(.003,.098,.192),.001,1) for _ in 'x'][0]
        for k in range(36):
            o=obj('aletta',V,'ceramica',g,K);o.rotation_euler=(0,2*pi*k/36,0)
        fo=cil(.0034,.0745,.1075,12,.0002);fo.transform(Y)
        for k in range(24):
            for j,r in enumerate((.133,.152,.171,.187)):
                q=2*pi*(k+j*.27)/24;obj('foro',fo,'nero',g,K,(r*cos(q),0,r*sin(q)))
        ca=tornio([(.045,.05),(.05,.062),(.078,.066),(.082,.119),(.1,.119),(.103,.06),(.125,.05),(.127,.036),(.15,.034),(.152,.03)],64);ca.transform(Y);obj('campana',ca,'allu',g,K)
        for k in range(10):
            q=2*pi*k/10;bullone('bd',g,K,(.108*cos(q),.1015,.108*sin(q)),(0,1,0),.8)
        dd=cil(.024,.15,.172,6);dd.transform(Y);obj('dado',dd,'arancio',g,K)
        # pinza
        def sett(r0,r1,a,b): return [(r0*cos(q),r0*sin(q)) for q in np.linspace(a,b,14)]+[(r1*cos(q),r1*sin(q)) for q in np.linspace(b,a,14)]
        PZ=vuoto('pinza',N,(0,0,.135));Zr=Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))
        for a,b,r0,r1 in ((.04,.072,.125,.212),(.110,.138,.125,.212),(.06,.12,.2,.219)):
            q=prisma(sett(r0,r1,cx-.62,cx+.62),a,b,.005,3);q.transform(Zr);obj('pinza',q,'arancio',g,PZ)
        for k in (-.33,.33):
            q=cil(.017,.137,.141);q.transform(Y);obj('pist',q,'allu',g,PZ,(.167*cos(cx+k),0,.167*sin(cx+k)))
        d['pz']=PZ
        d['push']=vuoto('push',W);l=dist((Lp[0]+PR*(P0[0]-Lp[0]),Lp[1]+PR*(P0[1]-Lp[1])+.02),R0);q=tornio([(0,.005),(.02,.006),(.035,.0095),(l-.035,.0095),(l-.02,.006),(l,.005)],24);q.transform(Y);obj('push',q,'acciaio',g,d['push']);obj('t1',tubo_cil(.0125,.005,-.009,.009),'acciaio',g,d['push']);obj('t2',tubo_cil(.0125,.005,-.009,.009),'acciaio',g,d['push'],(0,l,0))
        B=vuoto('bilanciere',W,(0,*Kp));f=lambda p:(p[0]-Kp[0],p[1]-Kp[1]);r=f(R0);a=f(A20)
        for x0,x1 in ((-.02,-.013),(.013,.02),(.075,.082),(.101,.108)):
            pts=[(r[0]*1.13,r[1]-.012),(r[0]*1.13,r[1]+.012),(a[0]+.014,a[1]+.008),(a[0]-.005,a[1]+.014),(a[0]-.014,a[1]),(-.02,-.004),(0,-.02)];obj('bil',prisma(pts,x0,x1,.0015),'allu',g,B)
        obj('pb',cil(.011,-.03,.115),'acciaio',g,B);obj('pc',cil(.0055,-.025,.112),'acciaio',g,B,(0,*a));obj('pd',cil(.0055,-.025,.025),'acciaio',g,B,(0,*r));d['B']=B
        d['am']=ammort('am',g,W,.185,'nero',.8);q=tornio([(0,.004),(.002,.0135),(.012,.0145),(.082,.0145),(.092,.0135),(.094,.004)],32);q.transform(Y);obj('serb',q,'oro',g,d['am'][0],(-.034,.028,.012));obj('serb',tubo([(-.034,.04,.012),(-.018,.034,.008),(0,.03,0)],.0085),'fuso',g,d['am'][0]);obj('pinz',cil(.0055,-.075,.0),'acciaio',g,B,(0,*a));M['l'].append(d)
    M['tri']=ammort('triplex',g,par,2*A20[0],'scuro',1.15,True)
    zb=vuoto('barraZ',par,(0,0,.572));M['zb']=zb;obj('zb',prisma([(-.012,-.005),(.012,-.005),(.012,.005),(-.012,.005)],-.13,.13,.003),'allu',g,zb);q=cil(.02,-.012,.05);q.transform(Matrix(((0,0,-1,0),(0,1,0,0),(1,0,0,0),(0,0,0,1))));obj('zp',q,'acciaio',g,zb);M['rz']=[]
    for s in (1,-1):
        v_=vuoto('asta',par);obj('asta',cil(.0078,.02,.98),'carbonio',g,v_);M['rz'].append((s,v_));
        for k in (0,1): obj('snodo',tornio([(-.012,.004),(-.008,.011),(0,.013),(.008,.011),(.012,.004)],24),'acciaio',g,v_,(k,0,0))
    # traversa a X in tubo con nodo in carbonio
    for sx in (-1,1):
        for sy in (-1,1): obj('tlx',tubo([(0,0,.628),(sx*.135,sy*.215,.587)],.0115,16,2),'scuro',g,par);obj('tlxn',tubo([(0,0,.628),(sx*.05,sy*.08,.6128)],[.021,.0155],16,2),'carbonio',g,par)
    # telaietto
    for x in (-.15,.15):
        for s in (-1,1):
            obj('tl',tubo([(x,s*Lp[0],Lp[1]),(x,s*Up[0],Up[1])],.012,16,1),'scuro',g,par)
        obj('tl',tubo([(x,-Lp[0],Lp[1]),(x,Lp[0],Lp[1])],.012,16,1),'scuro',g,par);obj('tl',tubo([(x,-Up[0],Up[1]),(x,Up[0],Up[1])],.012,16,1),'scuro',g,par)
        for s in (-1,1): obj('tl',tubo([(x,s*Up[0],Up[1]),(x*.8,s*Kp[0],Kp[1])],.01,16,1),'scuro',g,par)
    for s in (-1,1):
        for y,z in (Lp,Up): obj('tl',tubo([(-.15,s*y,z),(.15,s*y,z)],.012,16,1),'scuro',g,par)
        obj('tl',tubo([(-.15,s*Kp[0],Kp[1]),(.15,s*Kp[0],Kp[1])],.0095,16,1),'scuro',g,par)
    for sx in (-1,1): obj('staffa',prisma([(-.034,.43),(.034,.43),(.034,.70),(-.034,.70)],sx*.111-.0065,sx*.111+.0065,.003),'scuro',g,par);obj('tl',tubo([(sx*.111,-Up[0],Up[1]),(sx*.111,Up[0],Up[1])],.012,16,1),'scuro',g,par);obj('staffa_p',cil(.0058,min(sx*.079,sx*.12),max(sx*.079,sx*.12)),'acciaio',g,par,(0,sx*.018,.682))
    return M
def posa_sosp(M,al,gi=0):
    P,Q,S,R,be,A=risolvi(al)
    for d in M['l']:
        T(d['inf'],rx=math.atan2(P[1]-Lp[1],P[0]-Lp[0]));T(d['sup'],rx=math.atan2(Q[1]-Up[1],Q[0]-Up[0]))
        T(d['N'],(0,*P),math.atan2(Q[1]-P[1],Q[0]-P[0])-math.atan2(Q0[1]-P0[1],Q0[0]-P0[0]));T(d['K'],rot=(0,gi,0))
        T(d['push'],(0,*S),math.atan2(R[1]-S[1],R[0]-S[0]));T(d['B'],rx=be);stendi(d['am'],.0915,(.018,.682),A)
    stendi(M['tri'],0,(-A[0],A[1]),(A[0],A[1]))
    # barra a Z: due aste in carbonio dai bilancieri agli estremi del bilanciere centrale
    A0=risolvi(0.)[5];zc=.572;p=lambda s:Vector((-s*.07,s*A[0],A[1]));p0=Vector((-.07,A0[0],A0[1]));L=(p0-Vector((-.125,0,zc))).length
    e=lambda f:Vector((-.125*cos(f),-.125*sin(f),zc));lo,hi=-.7,.7;h=lambda f:(p(1)-e(f)).length-L
    for _ in range(40):
        m=(lo+hi)/2
        if h(lo)*h(m)<=0: hi=m
        else: lo=m
    T(M['zb'],rot=(0,0,lo))
    for s,v in M['rz']:
        a=p(s);b=e(lo)*1.;b=Vector((s*b.x,s*b.y,zc));q=(b-a);v.rotation_mode='XYZ';T(v,a,rot=(0,-math.atan2(q.z,math.hypot(q.x,q.y)),math.atan2(q.y,q.x)),sc=(q.length,1,1))
# ------------------------------------------------------------------ monoscocca
def telaio(par):
    g='telaio'
    fi=[(-.43,.12),(1.1,.12),(1.2,.2),(1.2,.5),(1.0,.62),(.86,.6),(.62,.46),(-.12,.44),(-.30,.62),(-.43,.7)]
    def lat(P,y0,y1,w):
        m=prisma(P,y0,y1,w,3);m.transform(Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))));return m
    m=conm(lat(fi,-.68,.68,.02),'carbonio')
    cav=[conm(lat([(-.36,.17),(1.06,.17),(1.1,.24),(1.05,.8),(-.18,.8),(-.36,.6)],y0,y1,.015),'carbonio') for y0,y1 in ((-.57,-.09),(.09,.57))]
    ap=conm(lat([(-.3,.34),(.95,.34),(.95,.9),(-.34,.9)],-.1,.1,.01),'carbonio')
    obj('vasca',bool_(m,cav+[ap]),None,g,par,liscio=30)
    for s in (-1,1): obj('arco',tubo([(-.39,s*.6,.6),(-.38,s*.55,.9),(-.34,s*.4,1.02),(-.33,0,1.06)],[.035,.028,.026,.026]),'carbonio',g,par)
    for y in (-.3,.3):
        for x in (-.435,1.205):
            obj('pt',conm(cil(.022,x-.008,x+.008),'allu'),None,g,par,(0,y,.3))
