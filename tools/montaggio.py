"""Upscale a 1080p, bagliore, scritte e audio.
 python montaggio.py it|en out.mp4            (video intero)
 python montaggio.py it|en --prova f1,f2 out.jpg [cartella_png]"""
import sys,os,json,subprocess as sp,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
Q=os.path.dirname(os.path.abspath(__file__));P=lambda *a:os.path.join(Q,'..',*a);W,H,FPS,NF=1920,1080,24,1080
LG=0 if sys.argv[1]=='it' else 1;A=json.load(open(P('montaggio','ancore.json')));A8=lambda s:np.array(s,np.float32)
F=lambda w,s:ImageFont.truetype(P('montaggio','font',f'Inter-{w}.ttf'),s)
SC=(38,40,44);GR=(96,100,108);AR=(240,92,8);AS=(206,70,0)
TIT=[ # t0,t1,titolo,sottotitolo
 (.5,3.75,('Koenigsegg Jesko Attack','Koenigsegg Jesko Attack'),("Com'è fatta",'How it is built'),84),
 (4.3,7.85,('Sotto la carrozzeria','Under the bodywork'),None,58),(8.3,19.8,('Motore V8 biturbo 5.0','5.0 twin-turbo V8'),None,58),
 (20.3,27.8,('Cambio Light Speed Transmission','Light Speed Transmission'),None,58),(28.3,32.8,('Sospensioni Triplex e freni','Triplex suspension and brakes'),None,58),
 (33.3,36.7,('Aerodinamica','Aerodynamics'),None,58),(37.,38.85,('Telaio','Chassis'),None,58)]
m=lambda t:('7ª → 4ª' if 0 else None)
def marcia(t):
    n=[g for t0,g in ((20,1),(21.9,2),(23.3,3),(24.7,7),(26.3,4)) if t>=t0][-1];return (f'{n}ª di 9',f'{n} of 9')
ETI=[ # t0,t1,ancora,(x,y) testo,allineamento,nome,dato
 (4.9,6.5,'v8',(330,930),'l',('Motore V8','V8 engine'),None),(5.0,6.5,'mono',(860,960),'l',('Monoscocca in carbonio','Carbon monocoque'),None),(4.8,6.5,'lst',(110,800),'l',('Cambio','Gearbox'),None),
 (8.7,10.0,'plenum',(1130,850),'l',('Aspirazione in carbonio','Carbon intake manifold'),None),
 (10.9,13.6,'plenum',(110,250),'l',('Potenza','Power output'),('1.280 CV a benzina, 1.600 CV con E85','1,280 hp on petrol, 1,600 hp on E85')),
 (14.1,16.5,'valvole',(1440,230),'l',('Valvole','Valves'),('4 per cilindro','4 per cylinder')),
 (14.4,16.5,'albero',(1430,840),'l',('Albero motore piatto a 180°','180° flat-plane crankshaft'),('12,5 kg','12.5 kg')),
 (14.7,16.5,'pistone',(110,900),'l',('Pistoni e bielle','Pistons and rods'),('Fino a 8.500 giri/min','Up to 8,500 rpm')),
 (17.4,19.7,'turbo',(110,900),'l',('Turbocompressore','Turbocharger'),('Uno dei due','One of two')),
 (20.6,24.1,'alberoA',(1440,300),'l',('Albero d’ingresso','Input shaft'),None),(20.8,24.1,'alberoB',(1440,560),'l',('Albero intermedio','Intermediate shaft'),None),(21.0,24.1,'alberoC',(110,900),'l',('Albero d’uscita','Output shaft'),None),
 (24.4,27.75,'frizione',(1440,820),'l',('Frizioni multidisco','Multi-disc clutches'),('7 in tutto','7 in total')),(24.5,27.75,'marcia',(110,900),'l',('Marcia inserita','Gear engaged'),marcia),(24.6,27.75,'cassa',(1440,300),'l',('Peso del cambio','Gearbox weight'),('90 kg','90 kg')),
 (29.1,31.1,'triplex',(1280,190),'l',('Ammortizzatore Triplex','Triplex damper'),('Contrasta lo schiacciamento','Resists squat under load')),(29.3,31.1,'ammortizzatore',(150,330),'l',('Ammortizzatore ruota','Wheel damper'),None),
 (31.75,32.85,'disco',(1370,860),'l',('Disco carboceramico','Carbon-ceramic disc'),None),(31.65,32.85,'pinza',(110,900),'l',('Pinza freno','Brake caliper'),None),
 (33.8,36.4,'ala',(110,330),'l',('Ala posteriore attiva','Active rear wing'),None),(34.0,36.4,'splitter',(1390,880),'l',('Splitter anteriore','Front splitter'),None),
 (34.8,36.4,'carico',(1180,180),'l',('Carico aerodinamico','Downforce'),('Fino a 1.400 kg','Up to 1,400 kg')),
 (37.2,38.8,'monoscocca',(1240,870),'l',('Monoscocca in carbonio','Carbon monocoque'),None)]
_c={}
def targa(im,x0,y0,x1,y1,a,r=10):
    x0,y0,x1,y1=[int(v) for v in (max(0,x0),max(0,y0),min(W,x1),min(H,y1))]
    if a<=.01 or x1-x0<4: return
    k=('t',x1-x0,y1-y0)
    if k not in _c:
        im_=Image.new('L',((x1-x0)*2,(y1-y0)*2),0);ImageDraw.Draw(im_).rounded_rectangle((0,0,(x1-x0)*2-1,(y1-y0)*2-1),r*2,fill=255);_c[k]=np.asarray(im_.resize((x1-x0,y1-y0),Image.LANCZOS),np.float32)[...,None]/255
    m=_c[k]*(.84*a);R=im[y0:y1,x0:x1].astype(np.float32);im[y0:y1,x0:x1]=(R*(1-m)+A8((244,245,247))*m+.5).astype(np.uint8)
def testo(s,w,sz,col):
    k=(s,w,sz,col)
    if k not in _c:
        f=F(w,sz);b=f.getbbox(s);im=Image.new('L',(b[2]+6,int(sz*1.35)),0);ImageDraw.Draw(im).text((0,0),s,font=f,fill=255);_c[k]=(np.asarray(im,np.uint8),A8(col))
    return _c[k]
def metti(im,s,w,sz,col,x,y,a):
    if a<=.003 or not s: return 0
    m,c=testo(s,w,sz,col);h,l=m.shape;x,y=int(round(x)),int(round(y));x1,y1=min(W,x+l),min(H,y+h)
    if x<0 or y<0: return l
    r=im[y:y1,x:x1].astype(np.float32);k=(m[:y1-y,:x1-x].astype(np.float32)*(a/255))[...,None];im[y:y1,x:x1]=(r*(1-k)+c*k+.5).astype(np.uint8);return l
es=lambda t,a,b:float(np.clip((t-a)/(b-a),0,1)**2*(3-2*np.clip((t-a)/(b-a),0,1)))
TAG=[8,20,28,33,39]
def fotogramma(im,f):
    t=f/FPS;im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(im,(0,0),1.3);im=cv2.addWeighted(im,1.45,b,-.45,0)
    # bagliore arancione leggero (a un quarto di risoluzione)
    s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);r,g,bl=[c.astype(np.int16) for c in cv2.split(s)]
    k=np.clip((r-bl-120)*3,0,255)*(r>225);k=k.astype(np.uint8)
    if t>42: k=np.maximum(k//2,((np.minimum(np.minimum(r,g),bl)>236)*200).astype(np.uint8))
    g_=cv2.GaussianBlur(cv2.merge([k,k,k]),(0,0),7);g_=cv2.multiply(g_,np.array([1.,.5,.16,0]) if t<=42 else np.array([1.,.95,.85,0]),scale=.34 if t<=42 else .9);im=cv2.add(im,cv2.resize(g_,(W,H),interpolation=cv2.INTER_LINEAR))
    # linee e punti
    vv=[]
    for e in ETI:
        t0,t1,an,(tx,ty),al,no,da=e
        if not t0<=t<=t1: continue
        q=es(t,t0,t0+.45);a=es(t,t0+.25,t0+.6)*(1-es(t,t1-.25,t1));u=1-es(t,t1-.25,t1);x,y=A[f][an];x*=W;y*=H
        n=no[LG];d=da(t)[LG] if callable(da) else da[LG] if da else None
        lw=max(testo(n,600,34,SC)[0].shape[1],testo(d,700,38,AS)[0].shape[1] if d else 0);tx=min(tx,W-70-lw);vv.append((x,y,tx,ty,lw,q,a,u,n,d))
    for x,y,tx,ty,lw,q,a,u,n,d in vv: targa(im,tx-16,ty-6,tx+lw+14,ty+(118 if d else 62),a)
    if vv:
        lay=np.zeros((H,W),np.uint8);Z=16;pt=lambda x,y:(int(round(x*Z)),int(round(y*Z)))
        for x,y,tx,ty,lw,q,a,u,n,d in vv:
            by=ty+54;ex=tx if x<tx+lw/2 else tx+lw;ox=tx+lw if ex==tx else tx;c=int(255*u)
            l1=np.hypot(ex-x,by-y);l2=lw;tot=l1+l2;z=q*tot;k=min(1,z/l1);cv2.line(lay,pt(x,y),pt(x+(ex-x)*k,y+(by-y)*k),c,3,cv2.LINE_AA,4)
            if z>l1: k=(z-l1)/l2;cv2.line(lay,pt(ex,by),pt(ex+(ox-ex)*k,by),c,3,cv2.LINE_AA,4)
            cv2.circle(lay,pt(x,y),int(8*Z*min(1,q*3)),c,-1,cv2.LINE_AA,4)
        al=cv2.resize(cv2.GaussianBlur(cv2.resize(lay,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3.2),(W,H));al=cv2.min(cv2.multiply(al,1.5),150)
        m=cv2.max(al,lay);ys=np.where(m.any(1))[0];xs=np.where(m.any(0))[0]
        if len(ys):
            S=np.s_[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1];R=im[S].astype(np.float32)
            for mk,co in ((al,(255,140,60)),(lay,AR)): k=(mk[S].astype(np.float32)/255)[...,None];R=R*(1-k)+A8(co)*k
            im[S]=(R+.5).astype(np.uint8)
        for x,y,tx,ty,lw,q,a,u,n,d in vv:
            metti(im,n,600,34,SC,tx,ty+6,a)
            if d: metti(im,d,700,38,AS,tx,ty+64,a)
    for t0,t1,ti,su,sz in TIT:
        if t0<=t<=t1:
            a=es(t,t0,t0+.5)*(1-es(t,t1-.3,t1));dx=22*(1-es(t,t0,t0+.6));y=74;h=int(sz*1.12+(52 if su else 0));k=es(t,t0,t0+.4)*(1-es(t,t1-.3,t1));lt=max(testo(ti[LG],700,sz,SC)[0].shape[1],testo(su[LG],400,42,GR)[0].shape[1] if su else 0);targa(im,80,y-12,124+lt+20,y+h+22,a);cv2.rectangle(im,(96,y+6),(101,y+6+int((h-6)*k)),AR,-1)
            metti(im,ti[LG],700,sz,SC,124+dx,y-4,a)
            if su: metti(im,su[LG],400,42,GR,128+dx,y+sz*1.16,a)
    a=es(t,8.4,8.9)*(1-es(t,38.5,38.9))
    s=('Rappresentazione semplificata','Simplified representation')[LG];targa(im,W-108-testo(s,400,24,GR)[0].shape[1],1014,W-86,1060,a*.8,8);metti(im,s,400,24,GR,W-96-testo(s,400,24,GR)[0].shape[1],1022,a)
    a=es(t,43.3,43.8);lim=(236,237,239)
    for i,s in enumerate((('Modello auto: "2020 Konigsegg Jesko" di SRT Performance (Sketchfab), CC BY 4.0, modificato','Car model: "2020 Konigsegg Jesko" by SRT Performance (Sketchfab), CC BY 4.0, modified'),('Progetto indipendente, non affiliato a Koenigsegg','Independent project, not affiliated with Koenigsegg'))): metti(im,s[LG],400,26,lim,96,950+i*38,a)
    # passaggi morbidi tra le scene
    v=max([max(0,1-abs(f+.5-c*FPS)/6) for c in TAG]+[0,1-f/12 if f<12 else 0]);
    if v>0: im=cv2.addWeighted(im,1-v,np.full_like(im,205),v,0)
    v=es(t,44.45,44.96)
    if v>0: im=cv2.convertScaleAbs(im,alpha=1-v)
    return im
if __name__=='__main__':
    if sys.argv[2]=='--prova':
        L=[int(x) for x in sys.argv[3].split(',')];D=sys.argv[5] if len(sys.argv)>5 else None;T=[]
        for f in L:
            if D: im=cv2.cvtColor(cv2.imread(f'{D}/f{f:04d}.png'),cv2.COLOR_BGR2RGB)
            else:
                r=sp.run(['ffmpeg','-loglevel','error','-ss',str((f%60)/24),'-i',P('grezzi',f'b{f//60:02d}.mp4'),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout;im=np.frombuffer(r,np.uint8).reshape(720,1280,3)
            T.append(cv2.resize(fotogramma(im,f),(960,540),interpolation=cv2.INTER_AREA))
        n=2;T+= [np.zeros_like(T[0])]*(-len(T)%n);cv2.imwrite(sys.argv[4],cv2.cvtColor(np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]),cv2.COLOR_RGB2BGR),[1,88])
    else:
        open('/tmp/l.txt','w').write(''.join(f"file '{os.path.abspath(P('grezzi','b%02d.mp4'%i))}'\n" for i in range(18)))
        i=sp.Popen(['ffmpeg','-loglevel','error','-f','concat','-safe','0','-i','/tmp/l.txt','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
        o=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-i',P('finale','musica.wav'),'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t','45',sys.argv[2]],stdin=sp.PIPE)
        for f in range(NF):
            b=i.stdout.read(1280*720*3);assert len(b)==1280*720*3,f
            o.stdin.write(fotogramma(np.frombuffer(b,np.uint8).reshape(720,1280,3),f).tobytes())
        assert not i.stdout.read(1);o.stdin.close();o.wait();print('fatto',sys.argv[2])
