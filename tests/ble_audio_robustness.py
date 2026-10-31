"""Wireless microphone cadence under USB polling and moving-avatar load.

Quit the menu-bar helper first; this fixture starts a temporary USB bridge and
uses the same installed, signed app's BLE probe. Raw audio is scratch-only.
"""
from pathlib import Path
import argparse,json,subprocess,sys,time,os,urllib.request,math,struct
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from storage_hygiene import scratch_directory
OUT=ROOT/'test-results/ble-robustness-0.11.59';OUT.mkdir(exist_ok=True)
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--stress',action='store_true',help='Add aggressive USB polling and injected avatar motion')
parser.add_argument('--seconds',type=int,default=90)
args=parser.parse_args()
prefix='audio-stress' if args.stress else 'audio-normal'
APP=Path('/Applications/Ditto Remote.app/Contents/MacOS/ScoutRemote')
assert subprocess.run(['pgrep','-x','ScoutRemote'],capture_output=True).returncode!=0,'Quit the normal helper first'
env=os.environ.copy();env['SCOUT_OUTPUT_DIR']=str(Path.home()/'Library/Application Support/Ditto Remote')
env['PYTHONDONTWRITEBYTECODE']='1'
def get():return json.load(urllib.request.urlopen('http://127.0.0.1:8781/status',timeout=3))
def action(tool,args=None):
 r=urllib.request.Request('http://127.0.0.1:8781/action',data=json.dumps({'tool':tool,'arguments':args or {}}).encode(),headers={'Content-Type':'application/json'})
 return json.load(urllib.request.urlopen(r,timeout=4))
probe=None
with (OUT/f'{prefix}-bridge.log').open('w') as bridge_log:
 bridge=subprocess.Popen([sys.executable,str(ROOT/'host/bridge.py')],cwd=ROOT,env=env,stdout=bridge_log,stderr=bridge_log)
 try:
  for _ in range(60):
   try:s=get();break
   except Exception:time.sleep(.25)
  else:raise AssertionError('USB bridge did not connect')
  assert not s['touch_down'] and not s['usb_recording']
  action('display.wake');before=get()
  with scratch_directory('ble-audio-robustness',reserve_mib=16) as scratch:
   with (OUT/f'{prefix}-probe.jsonl').open('w') as log:
    probe=subprocess.Popen([str(APP),'--bluetooth-probe',str(args.seconds),'--audio','--pcm',str(scratch/'capture.pcm')],stdout=log,stderr=subprocess.STDOUT)
    start=time.monotonic();last_status=-10;next_wake=20;rows=[];polls=0
    while probe.poll() is None:
     t=time.monotonic()-start
     if t>args.seconds+25:probe.kill();raise AssertionError('BLE audio probe hung')
     action('input.remote',{'after':0});polls+=1
     if args.stress and 25<t<45:
      action('debug.motion',{'acceleration':[.25*math.sin(t*8),.20*math.cos(t*8),1], 'gyro':[0,0,.3*math.sin(t*8)]})
     if t>=next_wake:action('display.wake');next_wake+=20
     if t-last_status>=2:
      s=get();rows.append({k:s[k] for k in ['uptime_s','frames','fps','bluetooth_connected','bluetooth_audio_packets','bluetooth_audio_drops','audio_rx_errors','audio_tx_errors','display_errors','internal_free']});last_status=t
     time.sleep(.02 if args.stress else .04)
    after=get();assert probe.returncode==0
   events=[]
   for line in (OUT/f'{prefix}-probe.jsonl').read_text().splitlines():
    try:events.append(json.loads(line))
    except ValueError:pass
   audio=next(e for e in events if 'audio_lost' in e);final=next(e for e in events if e.get('final'))
   pcm=(scratch/'capture.pcm').read_bytes();values=struct.unpack('<'+'h'*(len(pcm)//2),pcm)
   signal={'samples':len(values),'rms':math.sqrt(sum(v*v for v in values)/max(1,len(values))), 'peak':max(map(abs,values),default=0),'clipped':sum(abs(v)>=32760 for v in values)}
   summary={'workload':'stress' if args.stress else 'normal','seconds':args.seconds,'returncode':probe.returncode,'audio':audio,'control':final,'usb_polls':polls,'signal':signal,'samples':rows,
    'measured_fps':(after['frames']-before['frames'])/(after['uptime_s']-before['uptime_s'])}
   summary['checks']={
    'audio_integrity':audio['audio_lost']==0 and audio['audio_overflows']==0,
    'hardware_audio_errors_unchanged':after['audio_rx_errors']==before['audio_rx_errors'] and after['audio_tx_errors']==before['audio_tx_errors'],
    'display_errors_unchanged':after['display_errors']==before['display_errors'],
    'fps_above_28':summary['measured_fps']>28}
   (OUT/f'{prefix}-result.json').write_text(json.dumps(summary,indent=2)+'\n')
   assert audio['audio_lost']==0 and audio['audio_overflows']==0,audio
   assert after['audio_rx_errors']==before['audio_rx_errors'] and after['audio_tx_errors']==before['audio_tx_errors']
   assert after['display_errors']==before['display_errors']
   if not args.stress:assert summary['measured_fps']>28,summary['measured_fps']
   print(json.dumps({k:v for k,v in summary.items() if k!='samples'},indent=2),flush=True)
 finally:
  if probe is not None and probe.poll() is None:
   probe.terminate()
   try:probe.wait(timeout=5)
   except subprocess.TimeoutExpired:probe.kill();probe.wait()
  bridge.terminate()
  try:bridge.wait(timeout=5)
  except subprocess.TimeoutExpired:bridge.kill();bridge.wait()
