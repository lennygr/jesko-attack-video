"""Voce naturale in un'unica ripresa (niente frasi incollate) + tempi reali delle parole (Whisper). Gira su GitHub Actions.
 python voce_ai.py testo.json motore cartella_uscita
 motori: kokoro-af_bella | vox-uomo | vox-narratore | vox-donna | qwen-Aiden | qwen-Ryan | chatterbox"""
import sys,json,re,os,difflib,numpy as np,soundfile as sf
try: import torch
except ImportError: torch=None
F=json.load(open(sys.argv[1]));F=[x if isinstance(x,str) else x[0] for x in F];M=sys.argv[2];O=sys.argv[3];os.makedirs(O,exist_ok=True);TUTTO=' '.join(F)
if M.startswith('vox'):
    from voxcpm import VoxCPM
    m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False)
    D={'uomo':'A man in his early thirties, American accent, casual and friendly, talking to a friend about something fascinating, natural pace, relaxed, conversational',
       'narratore':'A middle-aged American man, warm low voice, calm confident science documentary narrator, natural pace, subtle curiosity',
       'donna':'A young American woman, clear warm voice, curious and lively, explaining something surprising to a friend, natural pace'}[M.split('-')[1]]
    def dici(k): torch.manual_seed(11+k);np.random.seed(11+k);return np.asarray(m.generate(text=f'({D}){TUTTO}',cfg_value=2.0,inference_timesteps=10),np.float32).ravel(),m.tts_model.sample_rate
elif M.startswith('kokoro'):      # kokoro-af_bella: la voce scelta per gli shorts
    from kokoro_onnx import Kokoro
    from anni import anno
    m=Kokoro('/tmp/kokoro-v1.0.onnx','/tmp/voices-v1.0.bin')
    def dici(k): a,r=m.create(re.sub(r'\b(1[0-9]{3}|20[0-9]{2})\b',lambda x:anno(int(x[1])),TUTTO),voice=M.split('-')[1],speed=1.09+.02*k,lang='en-us');return np.asarray(a,np.float32).ravel(),r
elif M.startswith('qwen'):
    from qwen_tts import Qwen3TTSModel
    m=Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice',device_map='cpu',dtype=torch.float32,attn_implementation='sdpa')
    def dici(k): torch.manual_seed(11+k);w,r=m.generate_custom_voice(text=TUTTO,language='English',speaker=M.split('-')[1],instruct='Casual, like telling a friend something surprising. Fast natural pace.');return np.asarray(w[0],np.float32).ravel(),r
else:
    from chatterbox.tts import ChatterboxTTS
    m=ChatterboxTTS.from_pretrained(device='cpu')
    def dici(k): torch.manual_seed(11+k);return m.generate(TUTTO,exaggeration=.5,cfg_weight=.5).squeeze().cpu().numpy(),m.sr
import librosa
from faster_whisper import WhisperModel
W=WhisperModel('small.en',device='cpu',compute_type='int8');norm=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
def ascolta(a,r):
    g,_=W.transcribe(librosa.resample(a,orig_sr=r,target_sr=16000),word_timestamps=True,language='en',beam_size=5);H=[w for s in g for w in s.words];return H,difflib.SequenceMatcher(None,norm(TUTTO),norm(''.join(w.word for w in H)),autojunk=False).ratio()
def pause(a,r,mx=.34):
    """accorcia le pause oltre mx secondi, con dissolvenza: il respiro resta naturale"""
    n=int(.01*r);e=np.array([np.sqrt((a[i:i+n]**2).mean()) for i in range(0,len(a)-n,n)]);s=e<.02*np.percentile(e,95)*1.5;P=[];i=j=0
    while i<len(s):
        j=i
        while j<len(s) and s[j]: j+=1
        if j-i>mx*100: P.append((i*n,j*n))
        i=max(j,i+1)
    out=a;f=int(.02*r)
    for u,v in P[::-1]:
        c=u+int(mx*r*.6);d=v-int(mx*r*.4)
        if u==0: out=out[max(0,v-int(.08*r)):];continue
        if v>=len(a)-2*n: out=out[:u+int(.12*r)];continue
        w=np.linspace(0,1,f);x=out[c:c+f]*(1-w)+out[d:d+f]*w;out=np.r_[out[:c],x,out[d+f:]]
    return out
best=None
for k in range(3):
    a,r=dici(k);a=pause(a,r,.26 if M.startswith('kokoro') else .34);H,q=ascolta(a,r);d=len(a)/r;print('ripresa',k,'riconosciuto',round(q,3),'durata',round(d,1),'|',''.join(w.word for w in H),flush=True)
    if best is None or q>best[0]+.01: best=(q,a,H,r)
    if q>.985: break
q,a,H,R=best;S=TUTTO.split();h=[norm(w.word) for w in H];c=[None]*len(S);d=len(a)/R
for i,j,k in difflib.SequenceMatcher(None,[norm(x) for x in S],h,autojunk=False).get_matching_blocks():
    for z in range(k): c[i+z]=(float(H[j+z].start),float(H[j+z].end))
i=0
while i<len(S):
    if c[i]: i+=1;continue
    j=i
    while j<len(S) and not c[j]: j+=1
    x=c[i-1][1] if i else 0.;y=c[j][0] if j<len(S) else d;l=np.array([len(z)+1. for z in S[i:j]]);l=np.r_[0,np.cumsum(l)/l.sum()]*(y-x)+x
    for z in range(i,j): c[z]=(float(l[z-i]),float(l[z-i+1]))
    i=j
T=[];i=0;o=.10
for s in F: n=len(s.split());T.append({'t0':round(c[i][0]+o,3),'t1':round(c[i+n-1][1]+o,3),'parole':[[w,round(u+o,3),round(v+o,3)] for w,(u,v) in zip(s.split(),c[i:i+n])]});i+=n
y=np.r_[np.zeros(int(o*R),np.float32),a,np.zeros(int(.6*R),np.float32)]
sf.write(O+'/voce.wav',y*.89/np.abs(y).max(),R,subtype='PCM_16');json.dump(T,open(O+'/tempi.json','w'));print('ESITO',M,'riconosciuto',round(q,3),'fine',T[-1]['t1'],'Hz',R)
