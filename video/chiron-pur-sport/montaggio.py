"""Upscale a 1080p, bagliore, scritte e audio.
 python montaggio.py it|en out.mp4            (video intero)
 python montaggio.py it|en --prova f1,f2 out.jpg [cartella_png]"""
import sys,os,json,subprocess as sp,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
Q=os.path.dirname(os.path.abspath(__file__));P=lambda *a:os.path.join(Q,*a);W,H,FPS,NF=1080,1920,24,1080
LG=0 if sys.argv[1]=='it' else 1;A=json.load(open(P('lavoro','ancore.json')));A8=lambda s:np.array(s,np.float32)
F=lambda w,s:ImageFont.truetype(P('..','..','comune','font',f'Inter-{w}.ttf'),s)
SC=(238,240,244);GR=(168,174,184);AR=(255,104,18);AS=(255,146,70)
TIT=[ # t0,t1,titolo,sottotitolo
 (.5,3.75,('Bugatti Chiron Pur Sport','Bugatti Chiron Pur Sport'),("Com'è fatta",'How it is built'),72),
 (4.3,7.85,('Sotto la carrozzeria','Under the bodywork'),None,58),(8.3,19.8,('Motore W16 8.0, quattro turbo','8.0 quad-turbo W16'),None,58),
 (20.3,27.8,('Doppia frizione, 7 marce','7-speed dual clutch'),None,58),(28.3,32.8,('Sospensioni e freni','Suspension and brakes'),None,58),
 (33.3,36.7,('Aerodinamica','Aerodynamics'),None,58),(37.,38.85,('Telaio','Chassis'),None,58)]
VEL={1:90,2:145,3:185,4:230,5:280}   # km/h, scheda tecnica Chiron Pur Sport
def marcia(t):
    n=[g for t0,g in ((20,1),(21.9,2),(23.3,3),(24.7,4),(26.3,5)) if t>=t0][-1];o={1:'st',2:'nd',3:'rd'}.get(n,'th');return (f"{n}ª, fino a {VEL[n]} km/h",f'{n}{o}, up to {VEL[n]} km/h')
NOTE=[(8.4,19.8,('Ricostruito da foto e dati Bugatti','Rebuilt from Bugatti photos and data')),(20.4,27.8,('Schema dal disegno Bugatti del 2004 (Veyron)','Layout from Bugatti’s 2004 drawing (Veyron)')),(28.4,32.8,('Forme indicative, dati Bugatti','Indicative shapes, Bugatti data')),(33.4,36.7,('Flussi d’aria illustrativi','Illustrative airflow')),(37.1,38.8,('Forma indicativa','Indicative shape'))]
ETI=[ # t0,t1,ancora,(x,y) testo,allineamento,nome,dato
 (4.8,6.2,'w16',(70,560),'l',('Motore W16','W16 engine'),None),(4.7,6.2,'dsg',(600,560),'l',('Cambio','Gearbox'),None),(4.9,6.2,'mono',(470,1420),'l',('Monoscocca in carbonio','Carbon monocoque'),None),
 (8.7,10.0,'plenum',(470,480),'l',('Collettori in carbonio','Carbon intake manifolds'),None),
 (10.4,12.1,'blocco',(70,1420),'l',('Potenza e coppia','Power and torque'),('1.500 CV, 1.600 Nm','1,500 PS, 1,600 Nm')),(10.6,12.1,'interc',(560,520),'l',('Intercooler','Intercooler'),None),
 (14.1,16.3,'valvole',(600,480),'l',('Valvole','Valves'),('64, quattro per cilindro','64, four per cylinder')),
 (14.3,16.3,'albero',(64,1370),'l',('Albero motore','Crankshaft'),('Uno scoppio ogni 45°','One firing every 45°')),
 (14.5,16.3,'titanio',(560,1520),'l',('Bielle in titanio','Titanium rods'),('Corsa 86 mm','86 mm stroke')),
 (17.8,19.7,'turbo',(70,1440),'l',('Turbocompressori','Turbochargers'),('2 sempre attivi, 2 da 3.800 giri','2 always on, 2 from 3,800 rpm')),(18.0,19.7,'scarico',(70,1260),'l',('Scarico in titanio','Titanium exhaust'),None),
 (20.6,24.1,'dispari',(70,540),'l',('Marce 1, 3, 5, 7','Gears 1, 3, 5, 7'),None),(20.8,24.1,'pari',(560,540),'l',('Marce 2, 4, 6 e R','Gears 2, 4, 6 and R'),None),(21.0,24.1,'uscita',(70,1400),'l',('Alle ruote posteriori','To the rear wheels'),None),(21.2,24.1,'fronte',(560,1500),'l',('Alle ruote anteriori','To the front wheels'),None),
 (24.4,27.75,'frizione',(70,520),'l',('Doppia frizione','Dual clutch'),('A bagno d’olio','Wet')),(24.6,27.75,'centralina',(640,520),'l',('Comando idraulico','Hydraulic control'),None),(24.5,27.75,'marcia',(400,1440),'l',('Marcia inserita','Gear engaged'),marcia),
 (29.1,31.1,'molla',(70,480),'l',('Molle anteriori','Front springs'),('166 N/mm, 100 sulla Chiron','166 N/mm, 100 on the Chiron')),(29.4,31.1,'triangolo',(480,1460),'l',('Doppi triangoli','Double wishbones'),('Acciaio inox','Stainless steel')),
 (31.65,32.85,'pinza',(70,1330),'l',('Pinza freno','Brake caliper'),('8 pistoncini','8 pistons')),(31.75,32.85,'disco',(500,1500),'l',('Disco carboceramico','Carbon-ceramic disc'),('420 mm','420 mm')),
 (33.8,36.4,'ala',(70,540),'l',('Alettone fisso','Fixed rear wing'),('Largo 1,90 m','1.90 m wide')),(34.0,36.4,'splitter',(560,1420),'l',('Splitter anteriore','Front splitter'),None),
 (34.4,36.4,'cerchio',(70,1470),'l',('Cerchi in magnesio','Magnesium wheels'),('16 kg in meno','16 kg lighter')),
 (37.2,38.8,'monoscocca',(70,1440),'l',('Monoscocca in carbonio','Carbon monocoque'),('50.000 Nm per grado','50,000 Nm per degree'))]
_c={}
def targa(im,x0,y0,x1,y1,a,r=10):
    x0,y0,x1,y1=[int(v) for v in (max(0,x0),max(0,y0),min(W,x1),min(H,y1))]
    if a<=.01 or x1-x0<4: return
    k=('t',x1-x0,y1-y0)
    if k not in _c:
        im_=Image.new('L',((x1-x0)*2,(y1-y0)*2),0);ImageDraw.Draw(im_).rounded_rectangle((0,0,(x1-x0)*2-1,(y1-y0)*2-1),r*2,fill=255);_c[k]=np.asarray(im_.resize((x1-x0,y1-y0),Image.LANCZOS),np.float32)[...,None]/255
    m=_c[k]*(.74*a);R=im[y0:y1,x0:x1].astype(np.float32);im[y0:y1,x0:x1]=(R*(1-m)+A8((17,20,26))*m+.5).astype(np.uint8)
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
        lw=max(testo(n,600,40,SC)[0].shape[1],testo(d,700,44,AS)[0].shape[1] if d else 0);tx=min(tx,W-64-lw);xm=A[int((t0+t1)/2*FPS)][an][0]*W;ex=tx if xm<tx+lw/2 else tx+lw;vv.append((x,y,tx,ty,lw,q,a,u,n,d,ex))
    for x,y,tx,ty,lw,q,a,u,n,d,ex in vv: targa(im,tx-16,ty-6,tx+lw+14,ty+(132 if d else 72),a)
    if vv:
        lay=np.zeros((H,W),np.uint8);Z=16;pt=lambda x,y:(int(round(x*Z)),int(round(y*Z)))
        for x,y,tx,ty,lw,q,a,u,n,d,ex in vv:
            by=ty+62;ox=tx+lw if ex==tx else tx;c=int(255*u)
            l1=np.hypot(ex-x,by-y);l2=lw;tot=l1+l2;z=q*tot;k=min(1,z/l1);cv2.line(lay,pt(x,y),pt(x+(ex-x)*k,y+(by-y)*k),c,3,cv2.LINE_AA,4)
            if z>l1: k=(z-l1)/l2;cv2.line(lay,pt(ex,by),pt(ex+(ox-ex)*k,by),c,3,cv2.LINE_AA,4)
            cv2.circle(lay,pt(x,y),int(8*Z*min(1,q*3)),c,-1,cv2.LINE_AA,4)
        al=cv2.resize(cv2.GaussianBlur(cv2.resize(lay,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3.2),(W,H));al=cv2.min(cv2.multiply(al,1.5),150)
        m=cv2.max(al,lay);ys=np.where(m.any(1))[0];xs=np.where(m.any(0))[0]
        if len(ys):
            S=np.s_[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1];R=im[S].astype(np.float32)
            for mk,co in ((al,(255,120,30)),(lay,AR)): k=(mk[S].astype(np.float32)/255)[...,None];R=R*(1-k)+A8(co)*k
            im[S]=(R+.5).astype(np.uint8)
        for x,y,tx,ty,lw,q,a,u,n,d,ex in vv:
            metti(im,n,600,40,SC,tx,ty+6,a)
            if d: metti(im,d,700,44,AS,tx,ty+70,a)
    for t0,t1,ti,su,sz in TIT:
        if t0<=t<=t1:
            a=es(t,t0,t0+.5)*(1-es(t,t1-.3,t1));dx=22*(1-es(t,t0,t0+.6));y=230;h=int(sz*1.12+(52 if su else 0));k=es(t,t0,t0+.4)*(1-es(t,t1-.3,t1));lt=max(testo(ti[LG],700,sz,SC)[0].shape[1],testo(su[LG],400,42,GR)[0].shape[1] if su else 0);targa(im,52,y-12,100+lt+20,y+h+22,a);cv2.rectangle(im,(70,y+6),(76,y+6+int((h-6)*k)),AR,-1)
            metti(im,ti[LG],700,sz,SC,100+dx,y-4,a)
            if su: metti(im,su[LG],400,42,GR,102+dx,y+sz*1.16,a)
    for t0,t1,nn in NOTE: metti(im,nn[LG],400,28,GR,70,342,es(t,t0,t0+.5)*(1-es(t,t1-.3,t1)))
    a=es(t,.7,1.2)*(1-es(t,3.45,3.75))   # crediti in apertura, insieme al titolo
    for i,s in enumerate((('Modello auto: "2021 Bugatti Chiron Pur Sport"','Car model: "2021 Bugatti Chiron Pur Sport"'),('di Ddiaz Design (Sketchfab), CC BY-NC-SA 4.0, modificato','by Ddiaz Design (Sketchfab), CC BY-NC-SA 4.0, modified'),('Progetto indipendente, non affiliato a Bugatti','Independent project, not affiliated with Bugatti'))): metti(im,s[LG],400,26,GR,70,1490+i*36,a)
    # passaggi morbidi tra le scene
    v=max([max(0,1-abs(f+.5-c*FPS)/6) for c in TAG]+[0,1-f/12 if f<12 else 0]);
    if v>0: im=cv2.addWeighted(im,1-v,np.broadcast_to(np.array((15,18,23),np.uint8),im.shape).copy(),v,0)
    v=es(t,44.45,44.96)
    if v>0: im=cv2.convertScaleAbs(im,alpha=1-v)
    return im
if __name__=='__main__':
    if sys.argv[2]=='--prova':
        L=[int(x) for x in sys.argv[3].split(',')];D=sys.argv[5] if len(sys.argv)>5 else None;T=[]
        for f in L:
            if D: im=cv2.cvtColor(cv2.imread(f'{D}/f{f:04d}.png'),cv2.COLOR_BGR2RGB)
            else:
                r=sp.run(['ffmpeg','-loglevel','error','-ss',str((f%60)/24),'-i',P('lavoro',f'b{f//60:02d}.mp4'),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout;im=np.frombuffer(r,np.uint8).reshape(1280,720,3)
            T.append(cv2.resize(fotogramma(im,f),(540,960),interpolation=cv2.INTER_AREA))
        n=6;T+= [np.zeros_like(T[0])]*(-len(T)%n);cv2.imwrite(sys.argv[4],cv2.cvtColor(np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]),cv2.COLOR_RGB2BGR),[1,88])
    else:
        open('/tmp/l.txt','w').write(''.join(f"file '{os.path.abspath(P('lavoro','b%02d.mp4'%i))}'\n" for i in range(18)))
        i=sp.Popen(['ffmpeg','-loglevel','error','-f','concat','-safe','0','-i','/tmp/l.txt','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
        o=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i',P('lavoro','musica.wav'),'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t','45',sys.argv[2]],stdin=sp.PIPE)
        for f in range(NF):
            b=i.stdout.read(1280*720*3);assert len(b)==1280*720*3,f
            o.stdin.write(fotogramma(np.frombuffer(b,np.uint8).reshape(1280,720,3),f).tobytes())
        assert not i.stdout.read(1);o.stdin.close();o.wait();print('fatto',sys.argv[2])
