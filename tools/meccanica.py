"""Motore V8, cambio a 3 alberi, sospensioni Triplex, freni, telaio: schemi funzionali."""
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
    M={'rot':vuoto('albero',E),'pist':[],'biel':[],'valv':[],'camme':[],'fuoco':[],'gir':[]};g='motore'
    # --- blocco
    taglio=conm(prisma([(0,0),(-.6,.6),(-1.2,0),(0,-1.2),(.6,-.6)],-.4,.4),'sezione')
    P=[(-.112,-.1),(.112,-.1),(.125,.02),U('A',DK,.062),U('A',DK,-.062),(0,.1),U('B',DK,-.062),U('B',DK,.062),(-.125,.02)]
    bl=conm(prisma(P,-.231,.231,.004),'fuso');buchi=[]
    for i,x in enumerate(XC):
        buchi.append(conm(cil(.084,x-.045,x+.045,64),'fuso'))
        for b in 'AB':
            c=cil(.046,.05,DK+.01,64,0.0001);c.materials.append(MAT['acciaio']);a=BANCO[b][0]
            c.transform(Matrix.Translation((x+BANCO[b][1],0,0))@Matrix.Rotation(a,4,'X')@Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))));buchi.append(c)
    buchi.append(conm(cil(.031,-.3,.3,48),'fuso'));buchi.append(taglio)
    obj('blocco',bool_(bl,buchi),None,g,E,liscio=30)
    # nervature sul lato intero
    for x in XC+[-.2]: obj('nerv',scatola((x-.004+.0,.118,-.095),(x+.004,.131,.03),.002),'fuso',g,E)
    pan=conm(prisma([(-.1,-.135),(.1,-.135),(.112,-.101),(-.112,-.101)],-.231,.231,.004),'fuso')
    obj('coppa',bool_(pan,[taglio]),None,g,E)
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
        obj('testa'+b,bool_(t,cav+ta),None,g,E,liscio=30);obj('coperchio'+b,bool_(cp,cc+ta),None,g,E,liscio=30)
        s=1 if b=='A' else -1
        for k in range(5):
            x=x0+.02+k*(x1-x0-.04)/4
            for v in ((-.064,.064) if b=='A' else (-.064,)):
                y,z=U(b,DK+.1185,v);y2,z2=U(b,1,0);bullone('bul',g,E,(x,y+s*S2*.002,z+.002),(0,y2,z2),.8)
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
    ps=anelli([cerchio(R-.006,-.0255,64),cerchio(R-.003,-.026,64)]+[cerchio(r,x,64) for x,r in pr]+[cerchio(R-.012,.030,64),cerchio(R-.016,.0275,64)],False,True)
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
    obj('farfalla',tubo_cil(.042,.036,.2,.25),'allu',g,E,(0,0,.349));obj('farf',cil(.036,.226,.229),'acciaio',g,E,(0,0,.349))
    M['viti']=[]
    for i in range(5):
        for s in (-1,1):
            p=(-.172+i*.086,s*.047,.4035);M['viti'].append((bullone('vite',g,E,p,k=.95),p,i*2+(s>0)))
    # distribuzione (carter)
    di=conm(prisma([(-.1,-.1),(.1,-.1),(.125,.02),U('A',DK+.085,.07),U('A',DK+.125,.045),U('A',DK+.125,-.05),(0,.13),U('B',DK+.125,-.05),U('B',DK+.125,.045),U('B',DK+.085,.07),(-.125,.02)],.2435,.264,.005),'fuso')
    obj('carter',bool_(di,[taglio,conm(cil(.03,.2,.3),'fuso')]),None,g,E)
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
    pa=pale(True)
    for s in (-1,1):
        Tt=vuoto('turbo',E,(-.345,s*.27,.02));Tt.rotation_euler=(0,0,-pi/2 if s<0 else pi/2);Tt.scale=(1,-s,1)
        C=vuoto('c',Tt,(.055,0,0));obj('chiocciola',ch,'allu',g,C);obj('uscita',usc,'allu',g,C);obj('corpo',cor,'allu',g,C)
        Z=vuoto('t',Tt,(-.055,0,0));Z.scale=(-1,1,1);obj('chiocciola_t',ch,'ghisa',g,Z);obj('uscita_t',usc,'ghisa',g,Z);obj('corpo_t',cor,'ghisa',g,Z)
        obj('centrale',tornio([(-.04,.05),(-.034,.052),(-.03,.034),(.03,.034),(.034,.052),(.04,.05)]),'fuso',g,Tt)
        for k in range(8): bullone('bt',g,C,(.0165,.0595*cos(k*pi/4),.0595*sin(k*pi/4)),(1,0,0),.6)
        G=vuoto('girante',C);obj('mozzo',mz,'allu',g,G);obj('pale',pa,'allu',g,G);obj('dado',cil(.0055,.04,.05,6,.0005),'arancio',g,G);M['gir'].append(G)
        # tubi: mandata verso il plenum, scarichi verso la turbina
        e=(-.33,s*.325,.02);y,z=U('A' if s>0 else 'B',DK+.045,.068)
        obj('mandata',tubo([(-.2602,s*.325,.079),(-.2505,s*.325,.13),(-.262,s*.3,.225),(-.285,s*.2,.325),(-.262,s*.09,.352),(-.2,s*.05,.352)],[.0255,.026,.027,.027,.026]),'allu',g,E)
        if s>0:
            for i,x in enumerate(XC): obj('collettore',tubo([(x+.0115,y,z),(x+.004,y+.045,z-.03),(-.13+x*.35,y+.055,z-.02-.008*i),(-.25,.235,.15-.003*i),(-.2602,.215,.08)],.0175),'ghisa',g,E)
        else: obj('collettore',tubo([(-.226,-.205,.215),(-.252,-.213,.2),(-.2625,-.215,.15),(-.2602,-.215,.079)],.0225),'ghisa',g,E)
    # accessori lato intero
    obj('altern',tornio([(.12,.02),(.12,.042),(.13,.046),(.19,.046),(.2,.04),(.2,.015),(.225,.015)],48),'fuso',g,E,(0,.175,-.03))
    return M
def posa_motore(M,ph,t,avv=1.):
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
    for o,p0,i in M['viti']:
        q=ease(avv,i*.06,i*.06+.42);h=(1-q)
        T(o,(p0[0],p0[1],p0[2]+.05*h));r=Vector((1,0,0)).rotation_difference(Vector((0,0,1)));w=(Matrix.Rotation(-h*22,3,'Z').to_quaternion()@r)
        o.rotation_quaternion=w
        if _kq(o,tuple(round(e,4) for e in w)): o.keyframe_insert('rotation_quaternion',frame=REC['f'])
from base import _k
def _kq(o,v): return _k(o,'rotation_quaternion',v)
# ------------------------------------------------------------------ cambio
MOD=.0035;ZA=[(27,33),(30,30),(33,27)];ZC=[(19,47),(28,38),(38,28)]
AB=60*MOD/2;BC=66*MOD/2;YA,YB,YC=AB,0,-BC
XA=[.135,.075,.015];XCc=[-.05,-.11,-.17];XR=-.225
def cambio(G):
    M={};g='cambio';A,B,C=[vuoto('albero_'+n,G,(0,0,z)) for n,z in (('A',YA),('B',YB),('C',YC))];M['A'],M['B'],M['C']=A,B,C
    M['asseA']=obj('asseA',tornio([(-.02,.0125),(-.018,.014),(.17,.014),(.172,.018),(.2,.018),(.202,.015),(.235,.015),(.237,.013)]),'acciaio',g,A)
    M['asseB']=obj('asseB',cil(.013,-.262,.172),'acciaio',g,B);M['asseC']=obj('asseC',cil(.0155,-.33,.04),'acciaio',g,C)
    for k in range(18): # scanalato
        q=2*pi*k/18;m=scatola((.203,-.0012,.0145),(.234,.0012,.017),.0004,1);o=obj('scan',m,'acciaio',g,A);o.rotation_euler=(q,0,0)
    M['a']=[];M['b']=[];M['d']=[];M['e']=[];M['fr']=[]
    def frizione(par,x,r,nome,verso):
        F=vuoto('frizione'+nome,par,(x,0,0));L=[]
        for k in range(7): L.append(obj('disco',tubo_cil(r*(.9 if k%2 else .95),r*.55,k*.0031,k*.0031+.0021,48,.0004),'frizione' if k%2 else 'acciaio',g,F))
        L.append(obj('cestello',tubo_cil(r*1.06,r*.35,-.0045,-.0015,64),'allu',g,F))
        for k in range(10):
            q=2*pi*k/10;P=[(r*rr*cos(q+s),r*rr*sin(q+s)) for rr,ss in ((.965,1),(1.06,-1)) for s in ([-.17,-.06,.06,.17][::ss])];L.append(obj('dito',prisma(P,-.002,.0235,.0006,1),'allu',g,F))
        L.append(obj('mozzo',cil(r*.5,-.004,.0235),'scuro',g,F));F.scale=(verso,1,1);M['fr'].append((F,L,verso))
    for i in range(3):
        za,zb=ZA[i];M['a'].append(obj(f'a{i}',ingranaggio(za,MOD,.019,.0135),'acciaio',g,A,(XA[i],0,0)))
        o=vuoto('b',G,(XA[i],0,YB));M['b'].append((o,obj(f'b{i}',ingranaggio(zb,MOD,.018,.0165),'acciaio',g,o)));frizione(B,XA[i]-.0135,.041,'B%d'%i,-1)
    for i in range(3):
        zd,ze=ZC[i];M['d'].append(obj(f'd{i}',ingranaggio(zd,MOD,.019,.0125),'acciaio',g,B,(XCc[i],0,0)))
        o=vuoto('e',G,(XCc[i],0,YC));M['e'].append((o,obj(f'e{i}',ingranaggio(ze,MOD,.018,.019),'acciaio',g,o)));frizione(C,XCc[i]+.0135,.044,'C%d'%i,1)
    # retromarcia: settima frizione con ruota oziosa
    M['dr']=obj('dr',ingranaggio(16,MOD,.017,.0125),'acciaio',g,B,(XR,0,0));I=vuoto('oziosa',G,(XR,-.0247,-.0463));obj('oz',ingranaggio(14,MOD,.017,.008),'acciaio',g,I);obj('oza',cil(.0078,-.016,.016),'scuro',g,I)
    R=vuoto('er',G,(XR,0,YC));obj('er',ingranaggio(28,MOD,.017,.019),'acciaio',g,R);M['oz'],M['er']=I,R;frizione(C,XR-.0135,.041,'R',-1)
    # cuscinetti
    for P,x,r in ((A,.158,.016),(A,-.012,.0135),(B,.16,.0125),(B,-.252,.0125),(C,.03,.0155),(C,-.262,.0155)):
        z={A:YA,B:YB,C:YC}[P];obj('cusc',tubo_cil(r*2.1,r*1.72,x-.006,x+.006),'acciaio',g,G,(0,0,z));obj('cusi',tubo_cil(r*1.3,r,x-.006,x+.006),'acciaio',g,P)
        s=cil(.001,0,.001);
        for k in range(12):
            q=2*pi*k/12;b=tornio([(-r*.2,.0001),(-r*.14,r*.14),(0,r*.205),(r*.14,r*.14),(r*.2,.0001)],12);obj('sfera',b,'allu',g,P,(x,r*1.51*cos(q),r*1.51*sin(q)))
    # scatola in sezione: resta la meta' posteriore
    def prof(k):
        n=14;return [((.118-k)*cos(q),YA+(.118-k)*sin(q)) for q in np.linspace(0,pi,n)]+[(-(.118-k),YC),]+[((.118-k)*cos(q),YC-.012+(.118-k)*sin(q)) for q in np.linspace(pi,2*pi,n)]+[((.118-k),YC)]
    es=conm(prisma(prof(0),-.285,.19,.005),'fuso');de=conm(prisma(prof(.011),-.267,.172),'fuso')
    fo=[conm(cil(.034,.0,.4),'fuso')];fo[0].transform(Matrix.Translation((0,0,YA)));f2=conm(cil(.0325,-.4,.1),'fuso');f2.transform(Matrix.Translation((0,0,YC)))
    tg=conm(prisma([(-.5,-.6),(.012,-.6),(.012,.6),(-.5,.6)],-.5,.5),'sezione')
    obj('scatola',bool_(es,[de]+fo+[f2,tg]),None,g,G,liscio=30)
    for x in (.176,-.273):
        for zz,rr in ((YA,.0325),(YC,.0325)): obj('sede',bool_(conm(tubo_cil(rr+.001,.026,x-.012,x+.012),'fuso'),[]),None,g,G,(0,0,zz)) if 0 else None
    for k in range(5): obj('nervc',scatola((-.24+k*.09,.112,-.2),(-.232+k*.09,.126,.19),.002),'fuso',g,G)
    for x,z,rr in ((-.012,YA,.0135),(.03,YC,.0155)):
        obj('supp',tubo_cil(rr*2.1+.009,rr*2.1,x-.0055,x+.0055),'fuso',g,G,(0,0,z));obj('supp',scatola((x-.005,rr*2.1+.004,z-.02),(x+.005,.111,z+.02),.0015),'fuso',g,G)
    # flangia d'uscita
    obj('flu',tornio([(-.33,.02),(-.33,.044),(-.327,.046),(-.32,.046),(-.317,.044),(-.312,.024),(-.29,.022)]),'acciaio',g,C)
    for k in range(6): bullone('bf',g,C,(-.331,.034*cos(k*pi/3),.034*sin(k*pi/3)),(-1,0,0),.8)
    return M
# marcia = (coppia A-B, coppia B-C); sequenza nel tempo della scena
MARCE=[(0,(0,0),1),(1.9,(1,0),2),(3.3,(2,0),3),(4.7,(0,2),7),(6.3,(0,1),4)]
def stato_cambio(t):
    s=np.zeros((2,3));DT=.16
    for k in range(3):
        for r in range(2):
            v=0
            for j,(t0,(a,b),n) in enumerate(MARCE):
                t1=MARCE[j+1][0] if j+1<len(MARCE) else 99;on=(a,b)[r]==k
                if on: v+= (1 if j==0 else ease(t,t0-DT/2,t0+DT/2))-ease(t,t1-DT/2,t1+DT/2)
            s[r,k]=v
    return s
WA=2.6
def _int():
    n=2000;tb=[0];tc=[0]
    for i in range(n):
        s=stato_cambio(i/n*9);wb=sum(s[0,k]*ZA[k][0]/ZA[k][1] for k in range(3))*WA;wc=sum(s[1,k]*ZC[k][0]/ZC[k][1] for k in range(3))*wb
        tb.append(tb[-1]-wb*9/n);tc.append(tc[-1]+wc*9/n)
    return np.array(tb),np.array(tc)
_I=None
def posa_cambio(M,t):
    global _I
    if _I is None:_I=_int()
    t=max(0,min(8.99,t));q=np.linspace(0,9,2001);a=WA*t;b=float(np.interp(t,q,_I[0]));c=float(np.interp(t,q,_I[1]));s=stato_cambio(t)
    T(M['A'],rx=a);T(M['B'],rx=b);T(M['C'],rx=c);pg=-pi/2
    for k in range(3):
        T(M['b'][k][0],rx=ruota2(a,*ZA[k],pg));T(M['e'][k][0],rx=ruota2(b,*ZC[k],pg))
        v=float(s[0,k]);col(M['a'][k],v);col(M['b'][k][1],v);v=float(s[1,k]);col(M['d'][k],v);col(M['e'][k][1],v)
    y,z=-.0247,-.0463;i=ruota2(b,16,14,math.atan2(z,y));T(M['oz'],rx=i);T(M['er'],rx=ruota2(i,14,28,math.atan2(YC-z,-y)))
    for n in ('asseA','asseB','asseC'): col(M[n],.8)
    for j,(F,L,ve) in enumerate(M['fr']):
        v=float(s[0,j]) if j<3 else float(s[1,j-3]) if j<6 else 0.;T(F,sc=(ve*(1-.16*v),1,1))
        for o in L[:7]: col(o,v)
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
def ammort(n,g,par,l0,colr,k=1.):
    """ammortizzatore lungo l0 lungo Y: corpo + stelo + molla"""
    Y=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
    a=vuoto(n,par);b=vuoto(n+'s',par);co=tornio([(.012,.012*k),(.014,.017*k),(l0*.52,.017*k),(l0*.53,.0145*k)],32);co.transform(Y);obj(n,co,'oro',g,a)
    gh=tornio([(l0*.13,.017*k),(l0*.131,.028*k),(l0*.16,.028*k),(l0*.161,.017*k)],40);gh.transform(Y);obj(n,gh,'allu',g,a)
    st=cil(.0065*k,-l0*.56,0);st.transform(Y);obj(n,st,'acciaio',g,b);pi_=tornio([(-l0*.16,.006),(-l0*.159,.028*k),(-l0*.13,.028*k),(-l0*.129,.006)],40);pi_.transform(Y);obj(n,pi_,'allu',g,b)
    for q in (a,b): obj(n,tubo_cil(.0125,.006,-.01,.01),'acciaio',g,q)
    m=molla(.0235*k,.0036*k,7,1);m.transform(Y);o=obj(n,m,colr,g,a,(0,l0*.16,0));return (a,b,o,l0)
def stendi(D_,x,p,q):
    a,b,o,l0=D_;l=dist(p,q);an=math.atan2(q[1]-p[1],q[0]-p[0]);T(a,(x,*p),an);T(b,(x,*q),an);T(o,sc=(1,l-l0*.32,1))
def sospensione(par,g):
    M={'l':[]}
    for s in (1,-1):
        d={'s':s};W=vuoto('lato',par);W.scale=(1,s,1);d['W']=W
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
            q=prisma(sett(r0,r1,pi-.62,pi+.62),a,b,.005,3);q.transform(Zr);obj('pinza',q,'arancio',g,PZ)
        for k in (-.33,.33):
            q=cil(.017,.137,.141);q.transform(Y);obj('pist',q,'allu',g,PZ,(.167*cos(pi+k),0,.167*sin(pi+k)))
        d['pz']=PZ
        d['push']=vuoto('push',W);l=dist((Lp[0]+PR*(P0[0]-Lp[0]),Lp[1]+PR*(P0[1]-Lp[1])+.02),R0);q=tornio([(0,.005),(.02,.006),(.035,.0095),(l-.035,.0095),(l-.02,.006),(l,.005)],24);q.transform(Y);obj('push',q,'acciaio',g,d['push']);obj('t1',tubo_cil(.0125,.005,-.009,.009),'acciaio',g,d['push']);obj('t2',tubo_cil(.0125,.005,-.009,.009),'acciaio',g,d['push'],(0,l,0))
        B=vuoto('bilanciere',W,(0,*Kp));f=lambda p:(p[0]-Kp[0],p[1]-Kp[1]);r=f(R0);a=f(A20)
        for x0,x1 in ((-.02,-.013),(.013,.02),(.075,.082),(.101,.108)):
            pts=[(r[0]*1.13,r[1]-.012),(r[0]*1.13,r[1]+.012),(a[0]+.014,a[1]+.008),(a[0]-.005,a[1]+.014),(a[0]-.014,a[1]),(-.02,-.004),(0,-.02)];obj('bil',prisma(pts,x0,x1,.0015),'allu',g,B)
        obj('pb',cil(.011,-.03,.115),'acciaio',g,B);obj('pc',cil(.0055,-.025,.112),'acciaio',g,B,(0,*a));obj('pd',cil(.0055,-.025,.025),'acciaio',g,B,(0,*r));d['B']=B
        d['am']=ammort('am',g,W,.185,'acciaio',.8);M['l'].append(d)
    M['tri']=ammort('triplex',g,par,2*A20[0],'arancio',1.15)
    # telaietto
    for x in (-.15,.15):
        for s in (-1,1):
            obj('tl',tubo([(x,s*Lp[0],Lp[1]),(x,s*Up[0],Up[1])],.012,16,1),'scuro',g,par)
        obj('tl',tubo([(x,-Lp[0],Lp[1]),(x,Lp[0],Lp[1])],.012,16,1),'scuro',g,par);obj('tl',tubo([(x,-Up[0],Up[1]),(x,Up[0],Up[1])],.012,16,1),'scuro',g,par)
        for s in (-1,1): obj('tl',tubo([(x,s*Up[0],Up[1]),(x*.8,s*Kp[0],Kp[1])],.01,16,1),'scuro',g,par)
    for s in (-1,1):
        for y,z in (Lp,Up): obj('tl',tubo([(-.15,s*y,z),(.15,s*y,z)],.012,16,1),'scuro',g,par)
        obj('tl',tubo([(-.12,s*Kp[0],Kp[1]),(.12,s*Kp[0],Kp[1])],.0085,16,1),'scuro',g,par)
    obj('staffa',prisma([(-.034,.43),(.034,.43),(.034,.70),(-.034,.70)],.1045,.1175,.003),'scuro',g,par);obj('tl',tubo([(.111,-Up[0],Up[1]),(.111,Up[0],Up[1])],.012,16,1),'scuro',g,par)
    for s in (-1,1): obj('staffa_p',cil(.0058,.079,.12),'acciaio',g,par,(0,s*.018,.682))
    return M
def posa_sosp(M,al,gi=0):
    P,Q,S,R,be,A=risolvi(al)
    for d in M['l']:
        T(d['inf'],rx=math.atan2(P[1]-Lp[1],P[0]-Lp[0]));T(d['sup'],rx=math.atan2(Q[1]-Up[1],Q[0]-Up[0]))
        T(d['N'],(0,*P),math.atan2(Q[1]-P[1],Q[0]-P[0])-math.atan2(Q0[1]-P0[1],Q0[0]-P0[0]));T(d['K'],rot=(0,gi,0))
        T(d['push'],(0,*S),math.atan2(R[1]-S[1],R[0]-S[0]));T(d['B'],rx=be);stendi(d['am'],.0915,(.018,.682),A)
    stendi(M['tri'],0,(-A[0],A[1]),(A[0],A[1]))
# ------------------------------------------------------------------ monoscocca
def telaio(par):
    g='telaio'
    fi=[(-.47,.12),(1.1,.12),(1.2,.2),(1.2,.5),(1.0,.62),(.86,.6),(.62,.46),(-.12,.44),(-.34,.62),(-.47,.7)]
    def lat(P,y0,y1,w):
        m=prisma(P,y0,y1,w,3);m.transform(Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1))));return m
    m=conm(lat(fi,-.68,.68,.02),'carbonio')
    cav=[conm(lat([(-.36,.17),(1.06,.17),(1.1,.24),(1.05,.8),(-.18,.8),(-.40,.6)],y0,y1,.015),'carbonio') for y0,y1 in ((-.57,-.09),(.09,.57))]
    ap=conm(lat([(-.3,.34),(.95,.34),(.95,.9),(-.34,.9)],-.1,.1,.01),'carbonio')
    obj('vasca',bool_(m,cav+[ap]),None,g,par,liscio=30)
    for s in (-1,1): obj('arco',tubo([(-.42,s*.6,.6),(-.4,s*.55,.9),(-.36,s*.4,1.02),(-.35,0,1.06)],[.035,.028,.026,.026]),'carbonio',g,par)
    for y in (-.3,.3):
        for x in (-.475,1.205):
            obj('pt',conm(cil(.022,x-.008,x+.008),'allu'),None,g,par,(0,y,.3))
