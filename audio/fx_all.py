"""Make every effect and ambience: python audio/fx_all.py   (about three minutes). One family: python audio/fx_birds.py join falcon"""
import subprocess, sys, os
H=os.path.dirname(os.path.abspath(__file__))
for f in ('fx_wings','fx_birds','fx_events','fx_places'): print('----',f,flush=True); subprocess.check_call([sys.executable,os.path.join(H,f+'.py')])
