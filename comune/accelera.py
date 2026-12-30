"""Accorcia la voce senza cambiare tono. python accelera.py cartella_voce cartella_video fattore"""
import sys,json,subprocess
a,b,k=sys.argv[1],sys.argv[2],float(sys.argv[3]);subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',a+'/voce.wav','-af',f'rubberband=tempo={k}:formant=preserved:pitchq=quality:transients=smooth' if 'rubberband' in subprocess.check_output(['ffmpeg','-hide_banner','-filters'],text=True) else f'atempo={k}','-ac','1','-c:a','pcm_s16le',b+'/voce.wav'])
V=json.load(open(a+'/tempi.json'))
for v in V: v['t0']=round(v['t0']/k,3);v['t1']=round(v['t1']/k,3);v['parole']=[[w,round(x/k,3),round(y/k,3)] for w,x,y in v['parole']]
json.dump(V,open(b+'/tempi.json','w'));print('fine',V[-1]['t1'])
