import sys,os,json,subprocess;Q=os.path.dirname(os.path.abspath(__file__));V=json.load(open(Q+'/tempi.json'))
sys.exit(subprocess.call([sys.executable,Q+'/../../comune/controlla.py',sys.argv[1],str(round((V[-1]['t1']+.75)*30/60)*60),','.join(str(v['t0']) for v in V)]))
