"""Parti comuni alle scene xrayanything: materiali che si accendono, raggi X, luci, camera, sfocatura di moto, render."""
import sys,os,json,time,re
from base import *
S=bpy.context.scene
ALTA=os.environ.get('ALTA')=='1'   # qualita' alta (parametri.sh): 1080 nativi, accensioni meno piatte
AZZ=(.02,.62,1);ARA=(1,.20,.012);BLU=(.30,.52,.78)
def attivo(n,col,met,ruv,forza=.55):
    """rosso del colore oggetto = arancione, verde = azzurro"""
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=ruv
    o=t.nodes.new('ShaderNodeObjectInfo');s=t.nodes.new('ShaderNodeSeparateColor');t.links.new(o.outputs['Color'],s.inputs[0]);pr=None
    for ch,c in ((0,(*ARA,1)),(1,(*AZZ,1))):
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs['B'].default_value=c
        if pr: t.links.new(pr,x.inputs['A'])
        else: x.inputs['A'].default_value=(*col,1)
        t.links.new(s.outputs[ch],x.inputs['Factor']);pr=x.outputs['Result']
    t.links.new(pr,b.inputs['Base Color']);t.links.new(pr,b.inputs['Emission Color'])
    a=t.nodes.new('ShaderNodeMath');a.operation='ADD';t.links.new(s.outputs[0],a.inputs[0]);t.links.new(s.outputs[1],a.inputs[1]);k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=forza*(.38 if ALTA else 1);t.links.new(a.outputs[0],k.inputs[0]);t.links.new(k.outputs[0],b.inputs['Emission Strength'])
    MAT[n]=m;return m
def luce(n,c,k):
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');e=t.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=k;t.links.new(e.outputs[0],o.inputs[0]);MAT[n]=m;return e
def raggi(m,val_,tinta,forza):
    """passaggio da pieno a raggi X: bordo luminoso, centro trasparente"""
    t=m.node_tree;n=t.nodes;out=[q for q in n if q.type=='OUTPUT_MATERIAL'][0];src=out.inputs[0].links[0].from_socket
    lw=n.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.32;p=n.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=2.2;t.links.new(lw.outputs['Facing'],p.inputs[0])
    k=n.new('ShaderNodeMath');k.operation='MULTIPLY_ADD';k.inputs[1].default_value=forza;k.inputs[2].default_value=.025;t.links.new(p.outputs[0],k.inputs[0])
    e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*tinta,1);tr=n.new('ShaderNodeBsdfTransparent');a=n.new('ShaderNodeMixShader');t.links.new(k.outputs[0],a.inputs[0]);t.links.new(tr.outputs[0],a.inputs[1]);t.links.new(e.outputs[0],a.inputs[2])
    b=n.new('ShaderNodeMixShader');v=n.new('ShaderNodeValue');t.links.new(v.outputs[0],b.inputs[0]);t.links.new(src,b.inputs[1]);t.links.new(a.outputs[0],b.inputs[2]);t.links.new(b.outputs[0],out.inputs[0]);v.outputs[0].default_value=val_;return v.outputs[0]
def raggiX(nome,da,val_=1.,tinta=BLU,forza=.6): m=MAT[da].copy();m.name=nome;MAT[nome]=m;return raggi(m,val_,tinta,forza)
Tr=lambda x=0,y=0,z=0:Matrix.Translation((x,y,z))
XaZ=Matrix(((0,1,0,0),(0,0,1,0),(1,0,0,0),(0,0,0,1)))      # l'asse X del tornio diventa Z
XaY=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))      # X -> Y ; (y,z) -> (z,x)
def tf(m,*M):
    for q in M: m.transform(q)
    return m
def unisci(L):
    b=bmesh.new()
    for q in L: b.from_mesh(q)
    m=D.meshes.new('u');b.to_mesh(m);b.free();return m
def colo(o,r=0,g=0): o.color=(max(0,min(1,r)),max(0,min(1,g)),0,1)
def mondo(lucido=1.):
    W=D.worlds.new('w');S.world=W;W.use_nodes=True;t=W.node_tree;n=t.nodes;L=t.links.new;bg=n['Background'];bg.inputs[0].default_value=(.0105,.0125,.0165,1)
    b2=n.new('ShaderNodeBackground');b2.inputs[1].default_value=lucido;lp=n.new('ShaderNodeLightPath');mx=n.new('ShaderNodeMixShader');tc=n.new('ShaderNodeTexCoord');sp=n.new('ShaderNodeSeparateXYZ');rp=n.new('ShaderNodeValToRGB')
    L(tc.outputs['Generated'],sp.inputs[0]);L(sp.outputs[2],rp.inputs[0]);r=rp.color_ramp;r.elements[0].color=(.008,.009,.011,1);r.elements[1].color=(.9,.92,.95,1)
    for p,v in ((.30,.012),(.37,.55),(.50,.45),(.60,.03),(.80,.05),(.9,.8)): e=r.elements.new(p);e.color=(v,v,v*1.04,1)
    L(rp.outputs[0],b2.inputs[0]);L(lp.outputs['Is Glossy Ray'],mx.inputs[0]);L(bg.outputs[0],mx.inputs[1]);L(b2.outputs[0],mx.inputs[2]);L(mx.outputs[0],[q for q in n if q.type=='OUTPUT_WORLD'][0].inputs[0])
def faretti(L,par=None):
    LX=vuoto('LUX',par)
    for p,sx,en,c in L:
        l=D.lights.new('a','AREA');l.size=sx;l.energy=en;l.color=c;o=D.objects.new('a',l);S.collection.objects.link(o);o.parent=LX;o.location=p;o.rotation_euler=(-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return LX
def camera(clip=.01):
    c=D.objects.new('camera',D.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.sensor_fit='HORIZONTAL';c.rotation_mode='QUATERNION';c.data.clip_start=clip;c.data.clip_end=200;c.data.dof.use_dof=True;return c
def guarda(CAM,P,Q,fo,fs,scala=1.):
    P=Vector(P);Q=Vector(Q);q=(Q-P).to_track_quat('-Z','Y');
    if q.dot(CAM.rotation_quaternion)<0: q.negate()
    CAM.location=P;CAM.rotation_quaternion=q;CAM.data.lens=fo;CAM.data.dof.focus_distance=(Q-P).length;CAM.data.dof.aperture_fstop=fs
class Voce:
    def __init__(s,cart): s.V=json.load(open(os.path.join(cart,'tempi.json')))
    def t(s,i): return s.V[i]['t0']-.06
    def fine(s,i): return s.V[i]['t1']
    def p(s,i,w,n=0):
        L=[x for x in s.V[i]['parole'] if re.sub(r'[^a-z]','',x[0].lower())==w];return L[n][1]
def imposta(larg=720,camp=28,FPS=30,esp=.2):
    r=S.render;r.engine='CYCLES';y=S.cycles;y.device='CPU';y.samples=camp;y.use_adaptive_sampling=True;y.adaptive_threshold=.03;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE'
    y.max_bounces=6;y.diffuse_bounces=2;y.glossy_bounces=4;y.transmission_bounces=2;y.transparent_max_bounces=20;y.caustics_reflective=False;y.caustics_refractive=False;y.sample_clamp_indirect=4
    if ALTA: y.adaptive_threshold=.02;y.denoising_prefilter='ACCURATE';y.denoising_input_passes='RGB_ALBEDO_NORMAL'
    r.resolution_x=larg;r.resolution_y=larg*16//9;r.resolution_percentage=100;r.use_persistent_data=True;r.fps=FPS;r.image_settings.file_format='PNG';r.image_settings.compression=20
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=esp
def principale(G,NF,mossi=None):
    """G: modulo con posa(f), ancore(); mossi(f) -> oggetti da sfocare in quel fotogramma (o lista vuota)"""
    from bpy_extras.object_utils import world_to_camera_view as w
    def scatta(F,dest):
        os.makedirs(dest,exist_ok=True)
        for f in F:
            t=time.time();M=mossi(f) if mossi else [];S.render.use_motion_blur=bool(M)
            if M:
                S.frame_set(f)
                for d in (-.25,.25):
                    G['posa'](f+d)
                    for o in M:
                        o.keyframe_insert('location',frame=f+d);o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f+d)
            G['posa'](f)
            if M: S.render.motion_blur_shutter=.5;S.frame_set(f)
            S.render.filepath=f'{dest}/f{f:04d}.png';bpy.ops.render.render(write_still=True);print('FOTOGRAMMA',f,round(time.time()-t,1),flush=True)
            for o in M: o.animation_data_clear()
    a=sys.argv[1:]
    if a[0]=='render': imposta(*[int(x) for x in a[4:6]]);scatta(range(int(a[1]),int(a[2])),a[3])
    if a[0]=='lista': imposta(int(a[3]),int(a[4]));scatta([int(x) for x in a[1].split(',')],a[2])
    if a[0]=='ancore':
        imposta();R_=[]
        for f in range(NF):
            G['posa'](f);bpy.context.view_layer.update();C=S.camera;R_.append({k:[round(w(S,C,p).x,5),round(1-w(S,C,p).y,5)] for k,p in G['ancore'](f).items()})
        json.dump(R_,open(a[1],'w'))
