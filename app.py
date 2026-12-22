import json,os,shutil,subprocess,time
from http.server import BaseHTTPRequestHandler,HTTPServer
START=time.time()
def read(p):
 try:
  with open(p) as f: return f.read().strip()
 except Exception as e: return str(e)
def probe():
 ov=shutil.which('openvpn')
 ver=''
 if ov:
  try: ver=subprocess.run([ov,'--version'],capture_output=True,text=True,timeout=5).stdout.splitlines()[0]
  except Exception as e: ver=str(e)
 mem={}
 for line in read('/proc/meminfo').splitlines()[:3]:
  k,v=line.split(':',1); mem[k]=v.strip()
 status=read('/proc/self/status')
 cap=[l for l in status.splitlines() if l.startswith('CapEff')]
 return {'ok':True,'openvpn_path':ov,'openvpn_version':ver,'tun_device_exists':os.path.exists('/dev/net/tun'),'interfaces':sorted(os.listdir('/sys/class/net')) if os.path.exists('/sys/class/net') else [],'memory':mem,'uptime_proc':read('/proc/uptime'),'process_uptime_seconds':round(time.time()-START,1),'uid':os.getuid(),'cap_eff':cap,'port':os.environ.get('PORT','8080')}
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  data=json.dumps(probe(),indent=2).encode() if self.path.startswith('/probe') else b'ok /probe'
  self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
 def log_message(self,*a): pass
HTTPServer(('0.0.0.0',int(os.environ.get('PORT','8080'))),H).serve_forever()
