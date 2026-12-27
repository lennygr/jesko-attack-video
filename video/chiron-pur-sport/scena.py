"""Chiron Pur Sport: scena completa. Uso:
 python scena.py render INIZIO FINE CARTELLA [larghezza campioni]   (fotogrammi, FINE escluso)
 python scena.py lista f1,f2,... CARTELLA larghezza campioni
 python scena.py ancore file.json   |   python scena.py blend file.blend"""
import sys,os,json,time;_q=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[_q,os.path.join(_q,'..','..','comune')]
from base import *; import meccanica as K
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import gaussian_filter1d
from mathutils.bvhtree import BVHTree
QUI=os.path.dirname(os.path.abspath(__file__));FPS=24;NF=1080
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;materiali()
# ================================================================= auto
bpy.ops.import_scene.gltf(filepath=os.path.join(QUI,'modello','chiron.glb'))
# un oggetto per materiale (i pezzi separati si ritrovano dopo per connessione)
for m_ in list(D.materials):
    L_=[o for o in S.objects if o.type=='MESH' and o.data.materials and o.data.materials[0]==m_]
    if not L_: continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in L_: o.select_set(True)
    bpy.context.view_layer.objects.active=L_[0]
    if len(L_)>1: bpy.ops.object.join()
SRC=[o for o in S.objects if o.type=='MESH'];VEC=[o for o in S.objects if o.type=='EMPTY']
AUTO=vuoto('AUTO');PZ={};XRG=D.node_groups.new('raggiX','ShaderNodeTree');XRG.interface.new_socket('v',in_out='OUTPUT',socket_type='NodeSocketFloat')
xv=XRG.nodes.new('ShaderNodeValue');xo=XRG.nodes.new('NodeGroupOutput');XRG.links.new(xv.outputs[0],xo.inputs[0]);XR=xv.outputs[0]
XRA=D.node_groups.new('raggiX_ala','ShaderNodeTree');XRA.interface.new_socket('v',in_out='OUTPUT',socket_type='NodeSocketFloat')
xw=XRA.nodes.new('ShaderNodeValue');xq=XRA.nodes.new('NodeGroupOutput');XRA.links.new(xw.outputs[0],xq.inputs[0]);XR2=xw.outputs[0]
def gruppo(a,b,m):
    c=(a+b)/2;ym=min(abs(a[1]),abs(b[1])) if a[1]*b[1]>0 else 0;L='S' if c[1]>0 else 'D'
    if a[2]>.93 and b[0]<-1.5: return 'ala'
    if 'Interior' in m or 'LightA' in m and abs(c[1])<.01 and abs(c[0])<.5: return 'abit'
    if 'Paint' in m:
        if a[0]<-1.8 or (c[0]<-.2 and ym>.7 and a[0]<-.6): return 'guscio'+L
        if a[0]>1. and a[2]>.5 and b[0]-a[0]>.6: return 'cofano'
        if a[0]>.8: return 'muso'
    if 'Window' in m or 'Base' in m:
        if a[0]>.4 and b[0]<1.35 and a[2]>.8: return 'vetro'
    if a[0]>-.45 and b[0]<1.12 and ym>.62 and b[2]>.32: return 'porta'+L
    if a[0]>1.1 and a[2]>.5 and b[0]-a[0]>.6 and 'Text' in m: return 'cofano'
    if a[0]>.9 and b[0]<1.65 and a[2]>.65 and 'Textured2' in m and b[1]-a[1]>1.2: return 'cofano'
    if a[0]>1.6 and b[2]<.62: return 'muso' if a[2]>.47 and ym>.4 else 'paraurti'
    if a[0]>1.6: return 'muso'
    if a[2]>.66 and b[0]<.55 and c[0]<-.3 and not(b[0]<-1.75 and b[2]<.83): return 'dorso'
    if b[0]<-1.75 or (a[0]<-2 and b[0]<-.7): return 'coda'
    if ym>.6 and c[0]<1.0: return 'fianco'+L
    if b[2]<.34 or (b[0]-a[0]>3 and a[2]<.2): return 'fondo'
    return 'abit'
def leggi(o):
    me=o.data;n=len(me.vertices);a=np.empty(n*3,'f');me.vertices.foreach_get('co',a);M=np.array(o.matrix_world);p=a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    p=p*100;return np.c_[.1325-p[:,1],p[:,0],p[:,2]]
def prepara_mat(m):
    if m.get('xr'): return
    m['xr']=1;t=m.node_tree;n=t.nodes;b=n['Principled BSDF'];out=[q for q in n if q.type=='OUTPUT_MATERIAL'][0];nome=m.name
    if not b.inputs['Roughness'].is_linked: b.inputs['Roughness'].default_value=max(.14,b.inputs['Roughness'].default_value)
    if 'Paint' in nome: b.inputs['Base Color'].default_value=(.0,.095,.80,1);b.inputs['Metallic'].default_value=.45;b.inputs['Roughness'].default_value=.27;b.inputs['Coat Weight'].default_value=1
    if 'Textured2' in nome or 'Coloured' in nome: b.inputs['Coat Weight'].default_value=.8;b.inputs['Coat Roughness'].default_value=.08
    if 'Window' in nome or 'RED_GLASS' in nome: b.inputs['Roughness'].default_value=.04
    src=out.inputs[0].links[0].from_socket
    mx=n.new('ShaderNodeMixShader');g=n.new('ShaderNodeGroup');g.node_tree=XRG;tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(1,1,1,1)
    d=n.new('ShaderNodeEmission');d.inputs[0].default_value=(.42,.60,.86,1);d.inputs[1].default_value=.62;lw=n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.22;pw=n.new('ShaderNodeMath');pw.operation='MULTIPLY';pw.inputs[1].default_value=.25
    m2=n.new('ShaderNodeMixShader');L=t.links.new;L(lw.outputs['Facing'],pw.inputs[0]);L(pw.outputs[0],m2.inputs[0]);L(tr.outputs[0],m2.inputs[1]);L(d.outputs[0],m2.inputs[2])
    L(g.outputs[0],mx.inputs[0]);L(src,mx.inputs[1]);L(m2.outputs[0],mx.inputs[2]);L(mx.outputs[0],out.inputs[0])
RUOTE=[];GIRO=[]
def pezzo(o,q,sel,nome,par,org=(0,0,0)):
    """nuovo oggetto con i soli poligoni scelti, UV conservate"""
    d=o.copy();d.data=o.data.copy();S.collection.objects.link(d);d.parent=None;d.matrix_world=Matrix.Identity(4)
    d.data.vertices.foreach_set('co',(q-np.array(org)).astype('f').ravel())
    if not sel.all():
        b=bmesh.new();b.from_mesh(d.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[v for v,s in zip(b.verts,sel) if not s],context='VERTS');b.to_mesh(d.data);b.free()
    d.parent=par;d.name=nome;return d
VC=[]
SRC.sort(key=lambda o:'Wheel1A' not in o.data.materials[0].name or '.001' in o.data.materials[0].name)
for o in SRC:
    q=leggi(o);me=o.data;n=len(q);mat=me.materials[0];mn=mat.name;prepara_mat(mat)
    if 'Wheel1A' in mn or 'Calliper' in mn:
        wi=(q[:,0]<0)*2+(q[:,1]<0)
        for i in range(4):
            sel=wi==i
            if not sel.any(): continue
            if len(RUOTE)<=i:
                a_,b_=q[sel].min(0),q[sel].max(0);w=vuoto('ruota%d'%i,AUTO);w['c']=[float(v) for v in (a_+b_)/2];w['r']=float((b_[2]-a_[2])/2);RUOTE.append(w);GIRO.append(vuoto('giro%d'%i,w))
                if '-v' in sys.argv: print('RUOTA',i,w['c'][:],w['r'])
            GR.setdefault('ruote',[]).append(pezzo(o,q,sel,'ruota',RUOTE[i] if 'Calliper' in mn else GIRO[i],RUOTE[i]['c']))
        continue
    e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    _,w=np.unique((q*2e3).round().astype(int),axis=0,return_inverse=True);w=w.ravel()
    k,lab=connected_components(coo_matrix((np.ones(len(e)),(w[e[:,0]],w[e[:,1]])),shape=(w.max()+1,)*2));lab=lab[w]
    lo=np.full((k,3),9.);hi=np.full((k,3),-9.);np.minimum.at(lo,lab,q);np.maximum.at(hi,lab,q)
    gg=np.array([gruppo(lo[i],hi[i],mn) for i in range(k)])
    for g in sorted(set(gg)):
        if g not in PZ: PZ[g]=vuoto('gr_'+g,AUTO)
        d=pezzo(o,q,(gg==g)[lab],g,PZ[g]);nero='Textured2' in mn or 'Coloured' in mn
        GR.setdefault('car_ala' if g=='ala' else 'car_abit' if g=='abit' else 'car',[]).append(d)
        if '-v' in sys.argv: print('PEZZO',g,mn[-28:],len(d.data.polygons))
        if 'LightA' in mn and g in('muso','paraurti','cofano'): m=D.materials.get('FariA') or mat.copy();m.name='FariA';d.data.materials[0]=m
        if g=='ala':
            m=D.materials.get(mn+'_ala') or mat.copy();m.name=mn+'_ala';d.data.materials[0]=m
            for q_ in m.node_tree.nodes:
                if q_.type=='GROUP': q_.node_tree=XRA
        if g not in('ala','abit'): VC.append(d)
for o in SRC+VEC: D.objects.remove(o)
for i,w in enumerate(RUOTE): w.location=w['c']
LUCI=[]
def luce(nome,c,f):
    for m in D.materials:
        if m.name.startswith(nome) and m.get('xr'):
            b=m.node_tree.nodes['Principled BSDF']
            for l in list(b.inputs['Emission Color'].links): m.node_tree.links.remove(l)
            b.inputs['Emission Color'].default_value=(*c,1);LUCI.append((b.inputs['Emission Strength'],f))
luce('FariA',(1,.97,.92),16);luce('RED_GLASS',(1,.012,.006),2.2);luce('Bugatti_ChironRMS_2020LightA',(1,.02,.01),1.2)
# ================================================================= meccanica
E=vuoto('MOTORE');G=vuoto('CAMBIO');MM=K.motore(E);MC=K.cambio(G);TE=vuoto('TELAIO');K.telaio(TE)
TR=vuoto('TRASM');K.trazione(TR)
SP=vuoto('SOSP_P');SA=vuoto('SOSP_A');MS=K.sospensione(SP,'sosp');MA=K.sospensione(SA,'sospA')
for g_ in ('sosp','sospA'): GR[g_+'_tl']=[o for o in GR[g_] if o.name.startswith('tl')];GR[g_]=[o for o in GR[g_] if not o.name.startswith('tl')]
# ================================================================= flussi d'aria
mf=D.materials.new('flusso');mf.use_nodes=True;t=mf.node_tree;n=t.nodes;n.clear();Ln=t.links.new
ou=n.new('ShaderNodeOutputMaterial');mx=n.new('ShaderNodeMixShader');em=n.new('ShaderNodeEmission');tr=n.new('ShaderNodeBsdfTransparent');ge=n.new('ShaderNodeNewGeometry');se=n.new('ShaderNodeSeparateXYZ');oi=n.new('ShaderNodeObjectInfo')
fv=n.new('ShaderNodeValue');FL=fv.outputs[0];av=n.new('ShaderNodeValue');FA=av.outputs[0]
def ma(op,a,b=None):
    k=n.new('ShaderNodeMath');k.operation=op
    for i,x in enumerate((a,b)):
        if x is None: continue
        if isinstance(x,(int,float)): k.inputs[i].default_value=x
        else: Ln(x,k.inputs[i])
    return k.outputs[0]
Ln(ge.outputs['Position'],se.inputs[0]);ph=ma('ADD',ma('ADD',ma('MULTIPLY',se.outputs[0],2.6),FL),ma('MULTIPLY',oi.outputs['Random'],6.28))
pu=ma('POWER',ma('ADD',ma('MULTIPLY',ma('SINE',ph),.5),.5),5.);al=ma('MULTIPLY',ma('ADD',ma('MULTIPLY',pu,.66),.3),FA)
cr=n.new('ShaderNodeMix');cr.data_type='RGBA';cr.inputs['A'].default_value=(.20,.27,.38,1);cr.inputs['B'].default_value=(1,.23,.015,1);Ln(pu,cr.inputs['Factor']);Ln(cr.outputs['Result'],em.inputs[0]);em.inputs[1].default_value=1.05
Ln(al,mx.inputs[0]);Ln(tr.outputs[0],mx.inputs[1]);Ln(em.outputs[0],mx.inputs[2]);Ln(mx.outputs[0],ou.inputs[0]);MAT['flusso']=mf
bpy.context.view_layer.update()
def bvh(L):
    V=[];P=[]
    for o in L:
        b=len(V);V+=[tuple(v.co) for v in o.data.vertices];P+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V,P)
B1=bvh(VC);X=np.linspace(3.7,-3.7,150)
for y in (0,.24,-.24,.48,-.48,.70,-.70,.86,-.86):
    z=[]
    for x in X:
        h=B1.ray_cast(Vector((x,y,2.5)),Vector((0,0,-1)));z.append(h[0].z if h[0] else np.nan)
    z=np.array(z);i=np.where(~np.isnan(z))[0];z[:i[0]]=max(.3,z[i[0]]-.02);dopo=np.arange(150)>i[-1];z[dopo]=z[i[-1]]*.96;z=np.interp(np.arange(150),np.where(~np.isnan(z))[0],z[~np.isnan(z)])
    z=np.maximum(gaussian_filter1d(np.maximum.reduce([np.roll(z,k) if 0 else z for k in (0,)]),4),z*(~dopo))+.045;z=gaussian_filter1d(z,2.5)
    obj('flusso',tubo([(X[k],y*(1+.05*max(0,-X[k]-1.5)),z[k]) for k in range(0,150,3)],.011,8,3),'flusso','flusso')
for y in (-.62,-.3,.02,.34,.64):
    obj('flusso',tubo([(x,y,1.255-.115*(1/(1+math.exp((x+1.0)*4.5)))+.15*(1/(1+math.exp((x+2.0)*6)))+(.0 if x>-2.3 else (-2.3-x)*.16)) for x in np.linspace(3.2,-3.7,40)],.011,8,3),'flusso','flusso')
    obj('flusso',tubo([(x,y,.062+(max(0,-1.55-x)**1.3)*.30) for x in np.linspace(3.5,-3.7,40)],.011,8,3),'flusso','flusso')
FR=[]
fm=tornio([(0,.0),(0,.012),(.16,.012),(.161,.036),(.25,.0)],32)
for p in ((-1.92,-.55,1.13),(-1.92,0,1.13),(-1.92,.55,1.13),(1.72,-.42,.80),(1.72,.42,.80)):
    o=obj('freccia',fm,'arancio','freccia',None,p);o.rotation_euler=(0,pi/2,0);FR.append((o,p))
# ================================================================= studio
fl=nuovo_mat('pavimento',(.022,.024,.028),0,.2);fl.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.35
bpy.ops.mesh.primitive_plane_add(size=160);bpy.context.object.data.materials.append(fl);bpy.context.object.name='pavimento'
t=fl.node_tree;n=t.nodes;Ln=t.links.new;ge=n.new('ShaderNodeNewGeometry');le=n.new('ShaderNodeVectorMath');le.operation='LENGTH';mr=n.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHERSTEP'
va=n.new('ShaderNodeValue');RAG=va.outputs[0];di=n.new('ShaderNodeMath');di.operation='DIVIDE';mx=n.new('ShaderNodeMixShader');tr=n.new('ShaderNodeBsdfTransparent')
Ln(ge.outputs['Position'],le.inputs[0]);Ln(le.outputs['Value'],di.inputs[0]);Ln(RAG,di.inputs[1]);Ln(di.outputs[0],mr.inputs[0]);mr.inputs[1].default_value=.45;mr.inputs[2].default_value=1.
Ln(mr.outputs[0],mx.inputs[0]);Ln(n['Principled BSDF'].outputs[0],mx.inputs[1]);Ln(tr.outputs[0],mx.inputs[2]);Ln(mx.outputs[0],[q for q in n if q.type=='OUTPUT_MATERIAL'][0].inputs[0])
W=D.worlds.new('studio');S.world=W;W.use_nodes=True;t=W.node_tree;n=t.nodes;Ln=t.links.new;bg=n['Background'];bg.inputs[0].default_value=(.0125,.0145,.0185,1);bg.inputs[1].default_value=1.
b2=n.new('ShaderNodeBackground');lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');rp=n.new('ShaderNodeValToRGB')
Ln(tc.outputs['Generated'],sp.inputs[0]);Ln(sp.outputs[2],rp.inputs[0]);r=rp.color_ramp;r.elements[0].position=0;r.elements[0].color=(.01,.01,.012,1);r.elements[1].position=1;r.elements[1].color=(1.,1.,1.,1)
for p,v in ((.05,.01),(.30,.015),(.36,.62),(.50,.55),(.58,.03),(.80,.05),(.88,.95)):
    e=r.elements.new(p);e.color=(v,v,v*1.02,1)
Ln(rp.outputs[0],b2.inputs[0]);b2.inputs[1].default_value=1.0;Ln(lp.outputs['Is Glossy Ray'],mx.inputs[0]);Ln(bg.outputs[0],mx.inputs[1]);Ln(b2.outputs[0],mx.inputs[2]);Ln(mx.outputs[0],[q for q in n if q.type=='OUTPUT_WORLD'][0].inputs[0])
FARI=[]
for sy in (-1,1):
    l=D.lights.new('faro','SPOT');l.spot_size=1.0;l.spot_blend=.8;l.shadow_soft_size=.05;l.color=(1,.96,.9);l.energy=0;o=D.objects.new('faro',l);S.collection.objects.link(o);o.parent=AUTO;o.location=(2.02,sy*.68,.60);o.rotation_euler=Vector((1,sy*.05,-.22)).to_track_quat('-Z','Y').to_euler();FARI.append(l)
LUX=vuoto('luci')
for p,sx,en in (((0,0,5.2),4.2,330),((4.5,-4.2,3.0),2.2,170),((-5,3.6,2.6),2.6,420),((3.2,5.0,2.2),2.2,260),((.8,-5.2,.9),2.4,95)):
    l=D.lights.new('area','AREA');l.size=sx;l.energy=en;o=D.objects.new('area',l);S.collection.objects.link(o);o.parent=LUX;o.location=p;o.rotation_euler=(Vector((0,0,.5))-Vector(p)).to_track_quat('-Z','Y').to_euler();LUCI.append((o,en))
AR=[a for a in LUCI if hasattr(a[0],'data')];LUCI=[a for a in LUCI if not hasattr(a[0],'data')]
NP=D.collections.new('luci_senza_pavimento');NP.objects.link(D.objects['pavimento']);NP.collection_objects[0].light_linking.link_state='EXCLUDE'
for o in [a[0] for a in AR]+[o for o in S.objects if o.name.startswith('faro')]: o.light_linking.receiver_collection=NP
CAM=D.objects.new('camera',D.cameras.new('camera'));S.collection.objects.link(CAM);S.camera=CAM;CAM.data.clip_start=.02;CAM.data.clip_end=300;CAM.rotation_mode='QUATERNION';CAM.data.sensor_fit='HORIZONTAL'
# ================================================================= regia
ESP={'ala':(-1.05,0,1.95),'dorso':(-.55,0,1.65),'gusci'+'oS':(-.35,1.0,.75),'guscioD':(-.35,-1.0,.75),'coda':(-1.35,0,.12),'vetro':(.55,0,1.75),'cofano':(.85,0,1.30),'muso':(1.05,0,.45),'paraurti':(1.65,0,.02),'portaS':(.05,1.45,.10),'portaD':(.05,-1.45,-.10),'fiancoS':(0,.85,-.2),'fiancoD':(0,-.85,-.3),'abit':(.05,0,1.05),'fondo':(0,0,-.27)}
INI=((6.9,-3.5,1.75),(0,-.02,.62),62)
CAMERE=[ # (t0,t1,[(t,posizione,mira,focale)])
 (0,8,[(0,(7.3,-2.5,1.35),(0,-.02,.62),62),(4,*INI),(5.1,(6.6,-4.2,2.2),(0,0,.62),60),(6.9,(7.6,-7.2,4.3),(.05,0,1.20),50),(8,(7.65,-7.1,4.32),(.05,0,1.20),50)]),
 (8,20,[(8,(-.62,-.72,1.42),(-.06,.0,.86),44),(9,(-.56,-.78,1.40),(-.05,.0,.85),44),(10.4,(.30,-1.95,.62),(-.0,-.0,.555),46),(12.2,(.10,-1.98,.60),(-.0,-.02,.555),46),(13.5,(.22,-1.80,.66),(-.0,-.05,.60),46),(14.4,(.26,-1.46,.62),(-.0,-.10,.625),46),(16.2,(-.10,-1.42,.60),(-.0,-.10,.625),46),(17.7,(.88,-1.62,.70),(.08,-.24,.54),46),(20,(.66,-1.34,.50),(.10,-.33,.47),46)]),
 (20,28,[(20,(.42,-1.52,.64),(-.01,0,.44),50),(22,(.20,-1.46,.56),(-.01,0,.44),50),(24.2,(-.08,-1.40,.50),(-.01,0,.44),50),(28,(-.62,-1.38,.68),(-.03,0,.43),49)]),
 (28,33,[(28,(2.1,-1.85,1.35),(0,0,.42),50),(30.0,(1.15,-1.30,1.15),(0,-.14,.50),46),(31.3,(1.0,-1.75,.85),(0,-.45,.45),46),(33,(.60,-1.98,.55),(0,-.66,.35),52)]),
 (33,39,[(33,(6.6,-4.6,2.1),(0,0,.62),56),(36,(5.4,-6.2,2.5),(0,0,.62),54),(37.6,(5.4,-4.4,3.5),(.1,0,.46),56),(39,(5.8,-3.7,3.5),(.1,0,.46),56)]),
 (39,45.1,[(39,(7.65,-7.1,4.32),(.05,0,1.20),50),(42,*INI),(45.1,(6.85,-3.6,1.72),(0,-.02,.62),61)])]
def camera(t):
    for t0,t1,KK in CAMERE:
        if t0<=t<t1 or t1>45:
            tt=[k[0] for k in KK];i=max(0,min(len(KK)-2,sum(1 for x in tt if x<=t)-1));Y=np.array([[*k[1],*k[2],k[3]] for k in KK],float)
            # Hermite con tangenti morbide
            def tg(j):
                if j in (0,len(KK)-1): return np.zeros(7)
                a,b=(Y[j]-Y[j-1])/(tt[j]-tt[j-1]),(Y[j+1]-Y[j])/(tt[j+1]-tt[j]);return np.where(a*b>0,2*a*b/(a+b+1e-12*np.sign(a+b)+1e-30),0)
            h=tt[i+1]-tt[i];u=min(1,(t-tt[i])/h);m0,m1=tg(i)*h,tg(i+1)*h
            if i==0: m0=(Y[1]-Y[0])*.6
            if i+1==len(KK)-1: m1=(Y[-1]-Y[-2])*.6
            y=(2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*m0+(3*u*u-2*u**3)*Y[i+1]+(u**3-u*u)*m1;return y[:3],y[3:6],y[6]
RPM=205.
def posa(f):
    t=f/FPS;REC['f']=f
    p,m,fo=camera(t);q=(Vector(m)-Vector(p)).to_track_quat('-Z','Y');CAM.location=p;CAM.rotation_quaternion=q;CAM.data.lens=fo
    if REC['on']: CAM.keyframe_insert('location',frame=f);CAM.keyframe_insert('rotation_quaternion',frame=f);CAM.data.keyframe_insert('lens',frame=f)
    auto=t<8 or t>=33;e=ease(t,5.0,6.9) if t<8 else 1-ease(t,39.1,41.8) if t>=39 else 0
    xr=0.
    if t<8: xr=ease(t,4.,4.9)*(1-ease(t,5.3,6.2))
    elif 33<=t<39: xr=1.
    elif t>=39: xr=0.
    val(XR,float(xr));val(XR2,0. if 33<=t<39 else float(xr));mec=auto and (xr>.001 or e>.001)
    vis('car',auto);vis('car_ala',auto);vis('car_abit',auto and xr<.5);vis('ruote',auto)
    vis('mezzo',mec or 8<=t<13.75 or 16.4<=t<20);vis('motore',mec or 8<=t<20);vis('cambio',mec or 20<=t<28);vis('sosp',mec or 28<=t<33);vis('sosp_tl',28<=t<33);vis('sospA',mec);vis('sospA_tl',False);vis('telaio',mec);vis('trasm',mec)
    fa=(ease(t,33,33.8)*(1-ease(t,36.0,36.8))) if 33<=t<39 else 0;vis('flusso',fa>.01);vis('freccia',34.3<t<36.7)
    val(FL,float(t*7.));val(FA,float(fa))
    for i,(o,pp) in enumerate(FR):
        k=ease(t,34.4+.1*i,35.+.1*i)*(1-ease(t,36.1,36.6));T(o,(pp[0],pp[1],pp[2]+.40-.05*sin(t*4)-.08*k),sc=(max(k,.001),)*3)
    x=0
    if t>43.1: x=.5*4.6*(t-43.1)**2
    T(AUTO,(x,0,.30*e))
    for g,v in ESP.items():
        if g in PZ: T(PZ[g],[a*e for a in v])
    for i,w in enumerate(RUOTE):
        c=w['c'];s=1 if c[1]>0 else -1;T(w,(c[0]+(.12 if i<2 else -.12)*e,c[1]+s*(.70 if i<2 else .75)*e,c[2]-.18*e));T(GIRO[i],rot=(0,x/w['r'],0))
    lu=ease(t,42.05,42.7) if t>40 else 0
    for s,k in LUCI: val(s,float(k*lu))
    for l in FARI:
        l.energy=900*lu
        if _k(l,'energy',round(l.energy,2)): l.keyframe_insert('energy',frame=f)
    z=.30*e
    if mec:
        T(E,(-1.058-.10*e,0,.47+z+.10*e),sc=(.95,)*3);T(G,(-.345+.10*e,0,.47+z+.10*e),sc=(.95,)*3);T(TE,(0,0,z));T(TR,(0,0,z));T(SP,(-1.3525,0,.02+z),sc=(1,1,.95));T(SA,(1.3525,0,.02+z),sc=(1,1,.95));K.posa_sosp(MS,0.0);K.posa_sosp(MA,.0)
        K.posa_motore(MM,t*RPM,t);K.posa_cambio(MC,0.)
    if 8<=t<20: T(E,(0,0,.50),sc=(1,1,1));q=ease(t,12.1,13.7)-ease(t,16.45,17.6);K.posa_motore(MM,(t-8)*RPM+20,t,(t-8.05)/1.15,(1.9*q*q,-.30*min(1,q*3),0))
    if 20<=t<28: T(G,(0,0,.52),sc=(1,1,1));K.posa_cambio(MC,t-20)
    if 28<=t<33: T(SP,(0,0,0),sc=(1,1,1));K.posa_sosp(MS,-.05+.11*ease(t,28.7,29.7)-.07*ease(t,30.3,31)+.05*ease(t,31.4,32.2)+.008*sin(t*5),t*1.5)
    val(bg.inputs[1],1.-.45*lu);val(b2.inputs[1],1-.55*lu)
    k=1. if auto else .36 if 28<=t<33 else .2
    val(RAG,13. if auto else 7. if 28<=t<33 else 4.5)
    T(LUX,(0,0,0 if auto else .1),sc=(k,k,k))
    for o,en in AR:
        o.data.energy=en*k*k*(1 if auto else .8)*(1-.6*lu)
        if _k(o.data,'energy',round(o.data.energy,3)): o.data.keyframe_insert('energy',frame=f)
from base import _k
# ================================================================= ancore per le etichette
def ancore():
    ci=lambda o,p=(0,0,0): o.matrix_world@Vector(p)
    return {'plenum':ci(E,(-.05,-.105,.425)),'pistone':ci(MM['pist'][10][0],(0,.0,0)),'albero':ci(E,(.0,-.028,0)),'valvole':ci(MM['valv'][18][0],(0,.03,0)),'titanio':ci(MM['biel'][12][0],(0,.085,0)),
     'turbo':ci(MM['gir'][3],(.042,0,0)),'turbo1':ci(MM['gir'][2],(.042,0,0)),'interc':ci(E,(.06,-.303,.36)),'scarico':ci(E,(-.225,-.405,-.08)),'blocco':ci(E,(.0,-.24,.17)),
     'frizione':ci(MC['fr'][0][1][0].parent if 0 else G,(-.236,-.105,.05)),'dispari':ci(G,(-.100,-.062,.03)),'pari':ci(G,(.176,-.062,.03)),'uscita':ci(G,(-.30,-.168,-.105)),'fronte':ci(G,(.352,-.044,-.15)),
     'marcia':ci(G,(K.XG[0]*0+.0,-.0205,-.15)),'centralina':ci(G,(.08,-.045,.155)),
     'molla':ci(SP,(0,-.475,.50)),'triangolo':ci(SP,(.075,-.42,.44)),'disco':ci(MS['l'][1]['K'],(.10,.11,-.135)),'pinza':ci(MS['l'][1]['pz'],(.19,.138,.03)),'mozzo':ci(MS['l'][1]['K'],(0,.172,0)),
     'ala':ci(PZ['ala'],(-1.95,-.6,1.075)),'splitter':ci(PZ['paraurti'],(2.2,-.6,.12)),'monoscocca':ci(TE,(.35,-.68,.35)),'cerchio':ci(RUOTE[1],(.0,-.13,.0)),
     'w16':ci(E,(0,-.20,.36)),'dsg':ci(G,(.0,-.05,.12)),'mono':ci(TE,(.5,-.68,.3))}
def proietta():
    from bpy_extras.object_utils import world_to_camera_view as w
    bpy.context.view_layer.update();return {k:[round(w(S,CAM,p).x,5),round(1-w(S,CAM,p).y,5)] for k,p in ancore().items()}
# ================================================================= render
CAMP=32
def imposta(larg=720,camp=32):
    global CAMP;CAMP=camp
    r=S.render;r.engine='CYCLES';y=S.cycles;y.device='CPU';y.samples=camp;y.use_adaptive_sampling=True;y.adaptive_threshold=.03;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE'
    y.max_bounces=5;y.diffuse_bounces=2;y.glossy_bounces=3;y.transmission_bounces=2;y.transparent_max_bounces=18;y.caustics_reflective=False;y.caustics_refractive=False;y.sample_clamp_indirect=4
    r.resolution_x=larg;r.resolution_y=larg*16//9;r.resolution_percentage=100;r.use_persistent_data=True;r.fps=FPS;r.image_settings.file_format='PNG';r.image_settings.compression=20
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.25;S.frame_start=0;S.frame_end=NF-1
def scatta(F,dest):
    os.makedirs(dest,exist_ok=True)
    for f in F:
        t=time.time();posa(f);S.cycles.samples=round(CAMP*(.6 if XR.default_value>.01 else 1));S.render.filepath=f'{dest}/f{f:04d}.png';bpy.ops.render.render(write_still=True);print('FOTOGRAMMA',f,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='render': imposta(*[int(x) for x in a[4:6]]);scatta(range(int(a[1]),int(a[2])),a[3])
    if a[0]=='lista': imposta(int(a[3]),int(a[4]));scatta([int(x) for x in a[1].split(',')],a[2])
    if a[0]=='ancore':
        imposta();R_=[]
        for f in range(NF): posa(f);R_.append(proietta())
        json.dump(R_,open(a[1],'w'))
    if a[0]=='blend':
        imposta();REC['on']=True
        for f in range(NF): posa(f)
        S.frame_set(0);bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]),compress=True)
