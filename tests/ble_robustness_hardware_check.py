"""Real fault/reboot/sleep recovery through the installed helper's USB bridge.

No OS keyboard events or cloud service calls. Saves only bounded diagnostic
metrics. The user has authorized flashing and repeated recovery testing.
"""
from pathlib import Path
import json,time,urllib.request,urllib.error,sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'test-results/ble-robustness-0.11.59';OUT.mkdir(exist_ok=True)
BASE='http://127.0.0.1:8781'
FIELDS=['version','reset_reason','uptime_s','fps','frames','display_errors','audio_rx_errors','audio_tx_errors','audio_overflows',
 'sleeping','effective_brightness','bluetooth_enabled','bluetooth_available','bluetooth_connected','bluetooth_encrypted',
 'bluetooth_startup_result','bluetooth_startup_guard','bluetooth_recovery_failures','bluetooth_recovery_retries','bluetooth_retry_in_s',
 'bluetooth_advertising_attempts','bluetooth_advertising_errors','bluetooth_advertising_result','bluetooth_notifications',
 'bluetooth_notify_errors','bluetooth_disconnects','bluetooth_host_resets','bluetooth_clock_updates','internal_free','internal_low_water','epoch']
report={'tests':[]};start=time.monotonic()
def save():
 (OUT/'recovery.json').write_text(json.dumps(report,indent=2)+'\n')
def status():
 return json.load(urllib.request.urlopen(BASE+'/status',timeout=4))
def brief(s):return {k:s[k] for k in FIELDS if k in s}
def action(tool,args=None):
 r=urllib.request.Request(BASE+'/action',data=json.dumps({'tool':tool,'arguments':args or {}}).encode(),headers={'Content-Type':'application/json'})
 return json.load(urllib.request.urlopen(r,timeout=8))
def wait(predicate,seconds=20):
 end=time.monotonic()+seconds;last={}
 while time.monotonic()<end:
  try:
   last=status()
   if predicate(last):return last
  except (OSError,ValueError):pass
  time.sleep(.2)
 raise AssertionError(('Timed out',brief(last)))
def ready(s):return s.get('bluetooth_connected') and s.get('bluetooth_encrypted') and s.get('bluetooth_enabled')
def record(name,s,**extra):
 report['tests'].append({'name':name,'at_s':round(time.monotonic()-start,2),'state':brief(s),**extra});save();print('PASS',name,json.dumps(extra),flush=True)
def idle():
 return wait(lambda s:not s['touch_down'] and not s['usb_recording'] and not s.get('remote_dictating') and not s.get('bluetooth_audio_active'),30)
try:
 s=wait(ready,30);assert s['version']=='0.11.59';idle();record('initial_connection',s)
 action('display.wake');a=status();time.sleep(5);b=status()
 fps=(b['frames']-a['frames'])/(b['uptime_s']-a['uptime_s']);assert fps>28,fps
 record('awake_frame_rate',b,measured_fps=fps)
 for n in range(10):
  a=idle();t=time.monotonic();action('debug.bluetooth.fault',{'kind':'disconnect'})
  b=wait(lambda s:ready(s) and s['bluetooth_disconnects']>a['bluetooth_disconnects'] and s['bluetooth_notifications']>a['bluetooth_notifications'],20)
  record(f'disconnect_{n+1}',b,reconnect_s=round(time.monotonic()-t,3))
 for n in range(3):
  a=idle();t=time.monotonic();action('debug.bluetooth.fault',{'kind':'advertising'})
  b=wait(lambda s:ready(s) and s['bluetooth_advertising_errors']>=a['bluetooth_advertising_errors']+2 and s['bluetooth_notifications']>a['bluetooth_notifications'],20)
  record(f'advertising_failure_{n+1}',b,recovery_s=round(time.monotonic()-t,3))
 # Intentional quick reboots must not be mistaken for a failed radio startup.
 for n in range(3):
  a=wait(lambda s:ready(s) and s['uptime_s']>8,25);idle();t=time.monotonic()
  action('system.reboot')
  b=wait(lambda s:ready(s) and s['uptime_s']<a['uptime_s']-1,30)
  assert b['bluetooth_startup_result']==0 and b['bluetooth_recovery_failures']==0
  record(f'quick_intentional_reboot_{n+1}',b,reconnect_s=round(time.monotonic()-t,3))
 # Exercise the real retained startup-fault branch without crashing the CPU.
 # Two consecutive faults should recover after 30 s and then 60 s, preserving
 # the enabled setting throughout. No manual bluetooth.start call is allowed.
 for n,delay in enumerate((30,60),1):
  idle();a=status();t=time.monotonic()
  action('debug.bluetooth.fault',{'kind':'startup'});action('system.reboot')
  q=wait(lambda s:s.get('bluetooth_startup_result')==5 and s.get('bluetooth_enabled'),20)
  assert not q['bluetooth_available'] and q['bluetooth_recovery_failures']==n
  record(f'startup_quarantine_{n}',q)
  b=wait(ready,delay+20)
  assert b['bluetooth_recovery_retries']==1 and b['bluetooth_recovery_failures']==n
  record(f'startup_automatic_recovery_{n}',b,recovery_s=round(time.monotonic()-t,3))
 b=wait(lambda s:ready(s) and not s['bluetooth_startup_guard'] and s['bluetooth_recovery_failures']==0,40)
 record('healthy_recovery_budget_reset',b)
 for n in range(3):
  # Feed a stationary IMU sample while entering standby, so incidental desk
  # vibration cannot turn this test into a wake-up test.
  action('display.sleep');until=time.monotonic()+2.5
  while time.monotonic()<until:
   action('debug.motion',{'acceleration':[0,0,1],'gyro':[0,0,0]});time.sleep(.08)
  a=status();assert a['sleeping'] and a['effective_brightness']==10
  if n==1:
   action('debug.bluetooth.fault',{'kind':'advertising'})
   a=wait(ready,20);assert a['sleeping'],'Radio recovery woke the display'
  action('display.wake');b=wait(lambda s:ready(s) and not s['sleeping'],5)
  record(f'sleep_wake_{n+1}',b)
 # Retain several minutes of live traffic across an ordinary idle/sleep cycle.
 samples=[];end=time.monotonic()+180
 while time.monotonic()<end:
  s=status();assert ready(s),brief(s)
  assert not s['display_errors'] and not s['audio_rx_errors'] and not s['audio_tx_errors'],brief(s)
  samples.append(brief(s));time.sleep(2)
 report['soak']=samples
 s=status();assert abs(s['epoch']-time.time())<3
 assert s['bluetooth_clock_updates']>0,'Mac did not synchronize over Bluetooth'
 record('three_minute_idle_soak_and_clock',s,samples=len(samples),clock_error_s=round(s['epoch']-time.time(),3))
 report['passed']=True;save()
except BaseException as e:
 report['passed']=False;report['error']=repr(e);save();raise
finally:
 try:action('display.wake')
 except Exception:pass
