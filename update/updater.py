import json, urllib.request, re, hashlib, zipfile, io, shutil, sys, os, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
VERSION='6.2.0'
REPO='nakhinphontue-design/AA-Drop-Tracker'
FILES={'tracker.py','auth.py','updater.py','web/index.html','web/dashboard.js','web/style.css','web/login.html','tray.py','assets/tray_icon.png','start.bat','test.bat'}
def version(s):
 if not re.fullmatch(r'v?\d+\.\d+\.\d+',s): raise ValueError('Invalid version')
 return tuple(map(int,s.lstrip('v').split('.')))
def fetch(url,limit):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'AA-Tracker'}),timeout=15) as r:
  b=r.read(limit+1)
 if len(b)>limit: raise ValueError('Download too large')
 return b
def check():
 try: j=json.loads(fetch('https://api.github.com/repos/'+REPO+'/releases/latest',1000000))
 except urllib.error.HTTPError as e:
  if e.code==404:return {'current':VERSION,'available':False,'message':'No release published yet'}
  raise
 tag=j['tag_name']; a=next((a for a in j['assets'] if a['name']=='AA-update.zip'),None)
 return {'current':VERSION,'latest':tag,'available':bool(a and version(tag)>version(VERSION)),'message':str(j.get('body') or '')[:3000]}
def stage():
 j=json.loads(fetch('https://api.github.com/repos/'+REPO+'/releases/latest',1000000)); tag=j['tag_name']
 if version(tag)<=version(VERSION):raise ValueError('No newer release')
 a=next(a for a in j['assets'] if a['name']=='AA-update.zip'); digest=a.get('digest','')
 if not digest or not re.fullmatch(r'sha256:[0-9a-f]{64}',digest):raise ValueError('Missing release checksum')
 b=fetch('https://github.com/'+REPO+'/releases/download/'+tag+'/AA-update.zip',10000000)
 if hashlib.sha256(b).hexdigest()!=digest[7:]:raise ValueError('Checksum mismatch')
 validate(b); (ROOT/'aa_pending.zip').write_bytes(b)
def validate(b):
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  names=z.namelist()
  if len(names)!=len(set(names)) or not names or not set(names)<=FILES or sum(i.file_size for i in z.infolist())>20000000:raise ValueError('Invalid package files')
  for n in names:
   if n.endswith('.py'):compile(z.read(n),n,'exec')
def apply(b):
 validate(b); backup=ROOT/'aa_update_backup'; backup.mkdir(exist_ok=True)
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  names=z.namelist(); previous={n:(ROOT/n).read_bytes() if (ROOT/n).exists() else None for n in names}
  with zipfile.ZipFile(backup/'previous.zip','w') as out:
   for n,data in previous.items():
    if data is not None:out.writestr(n,data)
  try:
   for n in names:
    p=ROOT/n;p.parent.mkdir(exist_ok=True,parents=True);tmp=p.with_suffix(p.suffix+'.new');tmp.write_bytes(z.read(n));os.replace(tmp,p)
  except Exception:
   for n,data in previous.items():
    p=ROOT/n
    if data is None:p.unlink(missing_ok=True)
    else:p.write_bytes(data)
   raise
if __name__=='__main__':
 if '--rollback' in sys.argv:
  p=ROOT/'aa_update_backup/previous.zip'; b=p.read_bytes();apply(b);print('Rollback complete')
 else:
  p=ROOT/'aa_pending.zip'
  if p.exists():apply(p.read_bytes());p.unlink();print('Update installed')
