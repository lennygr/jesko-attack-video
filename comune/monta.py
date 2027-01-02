"""Sottotitoli a parole, etichette, bagliore e audio: parte comune. Il montaggio.py di ogni video chiama monta(...).
 python montaggio.py en out.mp4   |   python montaggio.py en --prova f1,f2 out.jpg cartella_png"""
import sys,os,json,subprocess as sp,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30;BL=60
Q0=os.path.dirname(os.path.abspath(__file__))
F=lambda w,s:ImageFont.truetype(os.path.join(Q0,'font',f'Inter-{w}.ttf'),s)
BI=(245,246,248);AR=(255,122,30);AZ=(90,205,255);GR=(150,158,170);es=lambda t,a,b:float(np.clip((t-a)/(b-a),0,1)**2*(3-2*np.clip((t-a)/(b-a),0,1)))
f7=F(700,82);_c={}
def parola(s,col):
    k=(s,col)
    if k not in _c:
        l=int(f7.getlength(s))+28;im=Image.new('L',(l,124),0);bo=Image.new('L',(l,124),0);ImageDraw.Draw(im).text((14,8),s,font=f7,fill=255);ImageDraw.Draw(bo).text((14,8),s,font=f7,fill=255,stroke_width=7)
        o=cv2.GaussianBlur(np.asarray(bo,np.uint8),(0,0),2.2);_c[k]=(np.asarray(im,np.float32)[...,None]/255,o.astype(np.float32)[...,None]/255*.86,np.array(col,np.float32),l-28)
    return _c[k]
def metti(im,m,o,c,x,y,a,k=1.):
    if k!=1.: sz=(int(m.shape[1]*k),int(m.shape[0]*k));x-=(sz[0]-m.shape[1])/2;y-=(sz[1]-m.shape[0])/2;m=cv2.resize(m,sz)[...,None];o=cv2.resize(o,sz)[...,None]
    x,y=int(round(x)),int(round(y));x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+m.shape[1]),min(H,y+m.shape[0])
    if x1<=x0 or y1<=y0: return
    s=np.s_[y0-y:y1-y,x0-x:x1-x];r=im[y0:y1,x0:x1].astype(np.float32);r=r*(1-o[s]*a);r=r*(1-m[s]*a)+c*m[s]*a;im[y0:y1,x0:x1]=(r+.5).astype(np.uint8)
def scritta(im,s,w,sz,col,x,y,a,centro=False):
    k=('t',s,w,sz,col)
    if k not in _c: f=F(w,sz);l=int(f.getlength(s))+20;i=Image.new('L',(l,int(sz*1.5)),0);b=Image.new('L',i.size,0);ImageDraw.Draw(i).text((10,4),s,font=f,fill=255);ImageDraw.Draw(b).text((10,4),s,font=f,fill=255,stroke_width=4);_c[k]=(np.asarray(i,np.float32)[...,None]/255,cv2.GaussianBlur(np.asarray(b,np.uint8),(0,0),1.8).astype(np.float32)[...,None]/255*.8,np.array(col,np.float32),l-20)
    m,o,c,l=_c[k];metti(im,m,o,c,x-10-(l/2 if centro else 0),y,a);return l
YS=1395
nudo=lambda x:x.lower().strip('.,?!:')
def monta(Q,etichette,CALDE,FREDDE,unisci={},contatori=lambda V:[]):
    """unisci: {('eighteen','fifty-four,'):'1854,'} parole della voce scritte in altro modo"""
    P=lambda *a:os.path.join(Q,*a);V=json.load(open(P('tempi.json')));A=json.load(open(P('lavoro','ancore.json')));NF=len(A)
    for v in V:
        L=v['parole']
        for k,x in unisci.items():
            for i in range(len(L)-len(k)+1):
                if tuple(p[0] for p in L[i:i+len(k)])==tuple(k): L[i:i+len(k)]=[[x,L[i][1],L[i+len(k)-1][2]]];break
    ETI=etichette(V);CON=contatori(V)      # contatori: (inizio, fine, funzione(t)->(numero, unita, colore), x, y)
    # gruppi di al massimo 3 parole, spezzati sulla punteggiatura
    G=[]
    for v in V:
        c=[]
        for p in v['parole']:
            c.append(p)
            if len(c)==3 or p[0][-1] in '.,?:': G.append(c);c=[]
        if c: G.append(c)
    for i,g in enumerate(G):
        if len(g)==1 and i and G[i-1] and G[i-1][-1][0][-1] not in '.,?:' and len(G[i-1])<4 and sum(len(p[0]) for p in G[i-1]+g)<17: G[i-1]+=g;G[i]=None
    G=[g for g in G if g]
    def fotogramma(im,f):
        t=f/FPS
        if im.shape[1]!=W: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
        im=im.copy();s=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA);r,g,b=[c.astype(np.int16) for c in cv2.split(s)]
        k1=(np.clip((r-b-120)*3,0,255)*(r>228)).astype(np.uint8);k2=(np.clip((b-r-70)*3,0,255)*(b>215)).astype(np.uint8);gl=cv2.GaussianBlur(cv2.merge([k1,cv2.add(k1//2,k2//2+k2//4),cv2.add(k1//6,k2)]),(0,0),7)
        im=cv2.add(im,cv2.resize(cv2.convertScaleAbs(gl,alpha=.30),(W,H),interpolation=cv2.INTER_LINEAR))
        for t0,t1,an,s1,s2,co,(tx,ty) in ETI:
            if not t0<=t<=t1: continue
            a=es(t,t0,t0+.2)*(1-es(t,t1-.15,t1))
            if an is None: scritta(im,s1,600,s2 or 34,co,tx,ty,a,True);continue   # senza linea: s2 = misura del testo
            x,y=A[f][an][0]*W,A[f][an][1]*H;l=scritta(im,s1,700,64,co,tx,ty,a)
            if s2: scritta(im,s2,600,36,BI,tx+2,ty-46,a)
            q=es(t,t0,t0+.3);yb=ty+86;o=im.copy();cv2.line(o,(int(tx),yb),(int(tx+l*q),yb),co,5,cv2.LINE_AA);cv2.line(o,(int(tx),yb),(int(tx+(x-tx)*q),int(yb+(y-yb)*q)),co,5,cv2.LINE_AA);cv2.circle(o,(int(x),int(y)),int(11*q),co,-1,cv2.LINE_AA);im=cv2.addWeighted(o,a,im,1-a,0)
        for t0,t1,fn,cx,cy in CON:
            if t0<=t<=t1:
                a=es(t,t0,t0+.12)*(1-es(t,t1-.2,t1));n,un,co=fn(t);n=str(n);l1=F(700,150).getlength(n);l2=F(600,54).getlength(un);x=cx-(l1+18+l2)/2;scritta(im,n,700,150,co,x,cy,a);scritta(im,un,600,54,co,x+l1+18,cy+92,a)
        for i,g in enumerate(G):
            fine=min(g[-1][2]+.18,G[i+1][0][1]-.03 if i+1<len(G) else 99)
            if not g[0][1]-.03<=t<fine: continue
            L=[parola(p[0],BI)[3] for p in g];sp_=27;R_=[[]];ll=0
            for p,l in zip(g,L):
                if ll+l>900 and R_[-1]: R_.append([]);ll=0
                R_[-1].append((p,l));ll+=l+sp_
            for j,riga in enumerate(R_):
                tot=sum(l for _,l in riga)+sp_*(len(riga)-1);x=(W-tot)/2;y=YS+(j-(len(R_)-1)/2)*104
                for p,l in riga:
                    on=t>=p[1]-.03;u=es(t,p[1]-.03,p[1]+.08);co=(AZ if nudo(p[0]) in FREDDE else AR if nudo(p[0]) in CALDE else BI)
                    m,o,c,_=parola(p[0],co if on else BI);metti(im,m,o,c,x-14,y,1. if on else .42,1+.05*np.sin(np.pi*np.clip((t-p[1]+.03)/.16,0,1)) if on else 1.);x+=l+sp_
        scritta(im,'xrayanything',600,32,GR,W/2,1700,.8,True)
        return im
    if 1:
        if sys.argv[2]=='--prova':
            T=[cv2.resize(fotogramma(cv2.cvtColor(cv2.imread(f'{sys.argv[5]}/f{f:04d}.png'),cv2.COLOR_BGR2RGB),f),(540,960),interpolation=cv2.INTER_AREA) for f in (int(x) for x in sys.argv[3].split(','))]
            n=6;T+=[np.zeros_like(T[0])]*(-len(T)%n);cv2.imwrite(sys.argv[4],cv2.cvtColor(np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]),cv2.COLOR_RGB2BGR),[1,88])
        else:
            # durata e misura dei blocchi si leggono dai file (720x1280 o 1080x1920, 60 o 30 fotogrammi)
            import glob
            B_=sorted(glob.glob(P('lavoro','b[0-9][0-9].mp4')));assert B_ and [os.path.basename(b) for b in B_]==['b%02d.mp4'%i for i in range(len(B_))],'blocchi mancanti'
            LA,AL=[int(x) for x in sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',B_[0]],text=True).strip().split(',')[:2]]
            open('/tmp/l.txt','w').write(''.join(f"file '{os.path.abspath(b)}'\n" for b in B_))
            i=sp.Popen(['ffmpeg','-loglevel','error','-f','concat','-safe','0','-i','/tmp/l.txt','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
            o=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',P('lavoro','musica.wav'),'-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',str(NF/FPS),sys.argv[2]],stdin=sp.PIPE)
            for f in range(NF):
                b=i.stdout.read(LA*AL*3);assert len(b)==LA*AL*3,f
                o.stdin.write(fotogramma(np.frombuffer(b,np.uint8).reshape(AL,LA,3),f).tobytes())
            assert not i.stdout.read(1);o.stdin.close();o.wait();print('fatto',sys.argv[2])
