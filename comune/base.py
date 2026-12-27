"""Funzioni geometriche, materiali e posa (asse di rotazione dei meccanismi: X)."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
pi=math.pi; sin=math.sin; cos=math.cos
D=bpy.data
MAT={}
def nuovo_mat(n,col,met=0,ruv=.4,coat=0,attivo=False,emit=0):
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ruv
    b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
    if attivo:   # il canale rosso del colore oggetto accende l'arancione
        o=t.nodes.new('ShaderNodeObjectInfo');s=t.nodes.new('ShaderNodeSeparateColor');x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA'
        x.inputs['A'].default_value=(*col,1);x.inputs['B'].default_value=(1,.23,.015,1)
        t.links.new(o.outputs['Color'],s.inputs[0]);t.links.new(s.outputs[0],x.inputs['Factor']);t.links.new(x.outputs['Result'],b.inputs['Base Color'])
        k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=.55;t.links.new(s.outputs[0],k.inputs[0])
        b.inputs['Emission Color'].default_value=(1,.2,.01,1);t.links.new(k.outputs[0],b.inputs['Emission Strength'])
    MAT[n]=m;return m
def materiali():
    nuovo_mat('allu',(.72,.73,.75),1,.33,attivo=True); nuovo_mat('fuso',(.5,.51,.53),.85,.48)
    nuovo_mat('acciaio',(.55,.56,.58),1,.2,attivo=True); nuovo_mat('scuro',(.09,.095,.1),.8,.35,attivo=True)
    nuovo_mat('nero',(.02,.02,.022),0,.45); nuovo_mat('sezione',(.95,.27,.04),0,.5); nuovo_mat('arancio',(1,.24,.02),0,.35,.4)
    nuovo_mat('ceramica',(.13,.13,.135),.2,.5); nuovo_mat('frizione',(.32,.2,.12),0,.6,attivo=True)
    nuovo_mat('ghisa',(.33,.27,.22),.8,.45); nuovo_mat('oro',(.8,.55,.25),1,.28)
    c=nuovo_mat('carbonio',(.03,.03,.033),0,.32,1);t=c.node_tree;g=t.nodes.new('ShaderNodeTexCoord');w=t.nodes.new('ShaderNodeTexChecker')
    w.inputs['Scale'].default_value=300;w.inputs['Color1'].default_value=(.012,.012,.014,1);w.inputs['Color2'].default_value=(.034,.034,.038,1)
    mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(.785,.785,.785);t.links.new(g.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],w.inputs['Vector']);t.links.new(w.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
    f=D.materials.new('fuoco');f.use_nodes=True;t=f.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');m=t.nodes.new('ShaderNodeMixShader');e=t.nodes.new('ShaderNodeEmission');r=t.nodes.new('ShaderNodeBsdfTransparent');i=t.nodes.new('ShaderNodeObjectInfo');s=t.nodes.new('ShaderNodeSeparateColor')
    e.inputs[0].default_value=(1,.25,.02,1);e.inputs[1].default_value=1.6;t.links.new(i.outputs['Color'],s.inputs[0]);t.links.new(s.outputs[0],m.inputs[0]);t.links.new(r.outputs[0],m.inputs[1]);t.links.new(e.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],o.inputs[0]);MAT['fuoco']=f
# ---------- oggetti
GR={}
def obj(n,me,mat,gr,par=None,loc=(0,0,0),rx=0,liscio=35):
    o=D.objects.new(n,me);bpy.context.scene.collection.objects.link(o)
    if mat and not me.materials: me.materials.append(MAT[mat])
    if liscio and not me.get('ok'):
        me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(liscio));me['ok']=1
    o.color=(0,0,0,1);o.location=loc;o.rotation_euler=(rx,0,0)
    if par: o.parent=par
    GR.setdefault(gr,[]).append(o);return o
def vuoto(n,par=None,loc=(0,0,0)):
    o=D.objects.new(n,None);bpy.context.scene.collection.objects.link(o);o.location=loc
    if par:o.parent=par
    return o
def mesh(v,f,n='m'):
    m=D.meshes.new(n);m.from_pydata([tuple(map(float,x)) for x in v],[],f);m.update()
    b=bmesh.new();b.from_mesh(m);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-6);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(m);b.free();return m
def anelli(L,chiuso=False,tappi=True):
    """superficie da una lista di anelli con lo stesso numero di punti"""
    n=len(L[0]);v=[p for a in L for p in a];f=[]
    K=len(L);R=range(K if chiuso else K-1)
    for i in R:
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,((i+1)%K)*n+(j+1)%n,((i+1)%K)*n+j))
    if tappi and not chiuso: f+= [tuple(range(n)),tuple((K-1)*n+j for j in range(n))]
    return mesh(v,f)
def cerchio(r,x,n=48,cy=0,cz=0): return [(x,cy+r*cos(2*pi*j/n),cz+r*sin(2*pi*j/n)) for j in range(n)]
def tornio(P,n=48,chiuso=False): return anelli([cerchio(max(r,1e-5),x,n) for x,r in P],chiuso,not chiuso)
def cil(r,x0,x1,n=48,s=.0012): s=min(s,r*.3,abs(x1-x0)*.3);return tornio([(x0,r-s),(x0+s,r),(x1-s,r),(x1,r-s)],n)
def tubo_cil(r,ri,x0,x1,n=48,s=.001): return tornio([(x0,ri),(x0,r-s),(x0+s,r),(x1-s,r),(x1,r-s),(x1,ri)],n,True)
def smussa(m,w,seg=2,ang=30):
    b=bmesh.new();b.from_mesh(m);e=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(ang)]
    bmesh.ops.bevel(b,geom=e,offset=w,segments=seg,affect='EDGES',profile=.5,clamp_overlap=True);b.to_mesh(m);b.free();return m
def prisma(P,x0,x1,w=0,seg=2):
    """poligono (y,z) estruso lungo X"""
    n=len(P);m=mesh([(x0,*p) for p in P]+[(x1,*p) for p in P],[tuple(range(n)),tuple(range(n,2*n))]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)])
    return smussa(m,w,seg) if w else m
def scatola(a,b,w=.004,seg=3): return prisma([(a[1],a[2]),(b[1],a[2]),(b[1],b[2]),(a[1],b[2])],a[0],b[0],w,seg)
def tubo(P,r,n=16,m=10):
    """tubo lungo una curva Catmull-Rom; r puo essere una lista"""
    P=[Vector(p) for p in P];Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];C=[];S=len(P)-1
    for i in range(S):
        a,b,c,d=Q[i:i+4]
        for k in range(m+(i==S-1)):
            t=k/m;C.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    N=len(C);rr=[r]*N if not isinstance(r,(list,tuple)) else [float(np.interp(i/(N-1),np.linspace(0,1,len(r)),r)) for i in range(N)]
    t=(C[1]-C[0]).normalized();u=t.orthogonal().normalized();L=[]
    for i in range(N):
        t=(C[min(i+1,N-1)]-C[max(i-1,0)]).normalized();u=(u-t*u.dot(t)).normalized();w=t.cross(u)
        L.append([C[i]+(u*cos(2*pi*j/n)+w*sin(2*pi*j/n))*rr[i] for j in range(n)])
    return anelli(L)
def molla(r,f,giri,l,n=10):
    k=int(giri*18);return tubo([(l*i/k,r*cos(2*pi*i/18),r*sin(2*pi*i/18)) for i in range(k+1)],f,n,1)
def bool_(a,bb,op='DIFFERENCE'):
    """booleana tra mesh, i materiali dei tagli restano"""
    o=D.objects.new('t',a);bpy.context.scene.collection.objects.link(o);T=[]
    for b in bb:
        q=D.objects.new('u',b);bpy.context.scene.collection.objects.link(q);T.append(q)
        m=o.modifiers.new('b','BOOLEAN');m.object=q;m.operation=op;m.solver='EXACT';m.material_mode='TRANSFER'
    bpy.context.view_layer.update();r=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for q in T+[o]: D.objects.remove(q)
    return r
def conm(m,n): m.materials.append(MAT[n]);return m
def inv(a): return math.tan(a)-a
def ingranaggio(z,mod,w,foro,razze=True,eli=0):
    rp=z*mod/2;rb=rp*cos(math.radians(20));rt=rp+mod*.95;rf=rp-1.2*mod;ht=pi/(2*z)*.96;a0=inv(math.radians(20));P=[]
    def h(r): return ht+a0-(inv(math.acos(rb/r)) if r>rb else 0)
    F=[max(rf,rb)*1.0005]+[rb+(rt-rb)*q for q in (.35,.7,1)] if rb>rf else [rf*1.0005]+[rf+(rt-rf)*q for q in (.35,.7,1)]
    for i in range(z):
        c=2*pi*i/z;P.append((rf,c-pi/z))
        P+=[(rf,c-h(F[0])*1.12)]+[(r,c-h(r)) for r in F]+[(r,c+h(r)) for r in F[::-1]]+[(rf,c+h(F[0])*1.12)]
    tw=eli*math.tan(math.radians(24))/rp   # dentatura elicoidale
    A=lambda x,k: [(x,(r-k)*cos(a+tw*x),(r-k)*sin(a+tw*x)) for r,a in P];R=lambda x,r:[(x,r*cos(a+tw*x),r*sin(a+tw*x)) for _,a in P]
    s=.0006;h2=w/2;rr=rf-mod*1.1;hb=min(foro*1.55,rr*.8);we=w*.16 if razze and rr-hb>.006 else h2
    mezzo=[A(h2-s,0),A(h2,s),R(h2,rr),R(we,rr-.001),R(we,hb+.001),R(h2,hb),R(h2,foro)]
    return anelli([A(-h2+s,0),A(-h2,s),R(-h2,rr),R(-we,rr-.001),R(-we,hb+.001),R(-h2,hb),R(-h2,foro)][::-1]+mezzo,True)
def ruota2(t1,z1,z2,psi):
    """angolo della ruota condotta perche i denti ingranino (psi: direzione 1->2)"""
    return psi+pi-pi/z2+(psi-t1)*z1/z2
_bul=[None]
def bullone(n,gr,par,p,nn=(0,0,1),k=1):
    if not _bul[0]:
        R=lambda x,r,g=0:[(x,r*cos(2*pi*j/24),r*sin(2*pi*j/24)) for j in range(24)]
        H=lambda x,r:[(x,r/ max(cos((2*pi*j/24)%(pi/3)-pi/6),.86)*.95*cos(2*pi*j/24),r/max(cos((2*pi*j/24)%(pi/3)-pi/6),.86)*.95*sin(2*pi*j/24)) for j in range(24)]
        m=anelli([R(-.016,.0024),R(0,.0025),R(0,.0078),R(.0012,.0078),R(.0012,.0055),H(.0013,.0054),H(.006,.0054),R(.0066,.0045),R(.0066,.0026),R(.0045,.0026)]);m.materials.append(MAT['acciaio']);_bul[0]=m
    o=obj(n,_bul[0],None,gr,par,p,liscio=25);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((1,0,0)).rotation_difference(Vector(nn));o.scale=(k,)*3;return o
# ---------- posa (con registrazione opzionale dei fotogrammi chiave)
REC={'on':False,'f':0,'last':{}}
def _k(o,ch,v):
    if REC['on']:
        q=REC['last'].get((o.as_pointer(),ch))
        if q is None or q[1]!=v:
            if q and q[0]<REC['f']-1: setattr(o,ch,q[1]);o.keyframe_insert(ch,frame=REC['f']-1);setattr(o,ch,v)
            REC['last'][(o.as_pointer(),ch)]=(REC['f'],v);return True
    return False
def T(o,loc=None,rx=None,sc=None,rot=None):
    for ch,v in (('location',loc),('rotation_euler',(rx,0,0) if rx is not None else rot),('scale',sc)):
        if v is None: continue
        v=tuple(v);setattr(o,ch,v)
        if _k(o,ch,v): o.keyframe_insert(ch,frame=REC['f'])
def col(o,v):
    v=max(0,min(1,v));o.color=(v,0,0,1)
    if _k(o,'color',(round(v,3),0,0,1)): o.keyframe_insert('color',frame=REC['f'])
def vis(g,on):
    for o in GR.get(g,[]):
        if o.hide_render==on: o.hide_render=not on
        if _k(o,'hide_render',not on): o.keyframe_insert('hide_render',frame=REC['f'])
def val(s,v):
    s.default_value=v
    if _k(s,'default_value',round(v,4) if isinstance(v,float) else v): s.keyframe_insert('default_value',frame=REC['f'])
def ease(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)
