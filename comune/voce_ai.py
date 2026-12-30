"""Voce naturale su GitHub Actions + tempi reali delle parole (Whisper).
 python voce_ai.py testo.json motore cartella_uscita      motore: qwen-Ryan | qwen-Aiden | chatterbox"""
import sys,json,re,os,numpy as np,soundfile as sf,torch
F=json.load(open(sys.argv[1]));M=sys.argv[2];O=sys.argv[3];os.makedirs(O,exist_ok=True);torch.manual_seed(7)
if M.startswith('qwen'):
    from qwen_tts import Qwen3TTSModel
    m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice',device_map='cpu',dtype=torch.float32,attn_implementation='sdpa')
    I='Documentary narrator of short engineering videos: natural, confident, curious, conversational, brisk pace, slight suspense. Not theatrical.'
    def dici(s): w,r=m.generate_custom_voice(text=s,language='English',speaker=M.split('-')[1],instruct=I);return np.asarray(w[0],np.float32).ravel(),r
else:
    from chatterbox.tts import ChatterboxTTS
    m=ChatterboxTTS.from_pretrained(device='cpu')
    def dici(s): return m.generate(s,exaggeration=.55,cfg_weight=.4).squeeze().cpu().numpy(),m.sr
from faster_whisper import WhisperModel
W=WhisperModel('small.en',device='cpu',compute_type='int8');import librosa,difflib
norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
A=[];t=.12;T=[];R=None
for s,p in F:
    best=None
    for prova in range(3):      # si tiene la lettura che Whisper riconosce meglio
        a,r=dici(s);n=np.where(np.abs(a)>.02*np.abs(a).max())[0];a=a[max(0,n[0]-int(.02*r)):n[-1]+int(.06*r)]
        seg,_=W.transcribe(librosa.resample(a,orig_sr=r,target_sr=16000),word_timestamps=True,language='en',beam_size=5);H=[w for g in seg for w in g.words]
        q=difflib.SequenceMatcher(None,norm(s),norm(''.join(w.word for w in H))).ratio()
        if best is None or q>best[0]+.01: best=(q,a,H,r)
        if q>.97: break
    q,a,H,R=best;d=len(a)/R;S=s.split();h=[norm(w.word) for w in H];c=[None]*len(S)
    for i,j,k in difflib.SequenceMatcher(None,[norm(x) for x in S],h).get_matching_blocks():
        for z in range(k): c[i+z]=(H[j+z].start,H[j+z].end)
    i=0
    while i<len(S):             # parole non riconosciute (numeri): spazio diviso in base alla lunghezza
        if c[i]: i+=1;continue
        j=i
        while j<len(S) and not c[j]: j+=1
        x=c[i-1][1] if i else 0.;y=c[j][0] if j<len(S) else d;l=np.array([len(z)+1. for z in S[i:j]]);l=np.r_[0,np.cumsum(l)/l.sum()]*(y-x)+x
        for z in range(i,j): c[z]=(float(l[z-i]),float(l[z-i+1]))
        i=j
    print(round(q,3),round(d,2),s,'|',''.join(w.word for w in H),flush=True)
    a=a*(.09/np.sqrt((a**2).mean()))
    T.append({'t0':round(t,3),'t1':round(t+d,3),'parole':[[w,round(t+min(d,u),3),round(t+min(d,v),3)] for w,(u,v) in zip(S,c)]});A.append((t,a));t+=d+p
y=np.zeros(int((t+.5)*R),np.float32)
for u,a in A: k=int(u*R);y[k:k+len(a)]+=a
sf.write(O+'/voce.wav',y*.89/np.abs(y).max(),R,subtype='PCM_16');json.dump(T,open(O+'/tempi.json','w'));print('totale',round(t,2),'Hz',R)
