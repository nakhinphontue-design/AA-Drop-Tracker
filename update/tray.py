import os, sys, threading, webbrowser, traceback, asyncio
from pathlib import Path
import tkinter as tk
from tkinter import messagebox
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
log=open(ROOT/'tray.log','a',encoding='utf-8',buffering=1)
sys.stdout=sys.stderr=log
try:
 import msvcrt
 lock=open(ROOT/'tray.lock','a+b');lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
 try: msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
 except OSError:
  webbrowser.open('http://127.0.0.1:8765');sys.exit(0)
 import updater
 updater_pending=ROOT/'aa_pending.zip'
 if updater_pending.exists():
  updater.apply(updater_pending.read_bytes());updater_pending.unlink()
 import pystray
 from PIL import Image
 import tracker
 from tkinter import simpledialog
 root=tk.Tk();root.withdraw()
 token=(simpledialog.askstring('AA Tracker','Enter Bot Token:',show='*',parent=root) or '').strip()
 if not token: root.destroy();sys.exit(0)
 if not tracker.auth.has_owner():
  while True:
   u=simpledialog.askstring('AA Tracker','Owner username:',parent=root)
   if u is None: sys.exit(0)
   pw=simpledialog.askstring('AA Tracker','Owner password (12+ characters):',show='*',parent=root)
   if pw is None: sys.exit(0)
   confirm=simpledialog.askstring('AA Tracker','Repeat password:',show='*',parent=root)
   if confirm is None: sys.exit(0)
   try:
    if pw!=confirm: raise ValueError('Passwords do not match')
    tracker.auth.create(u,pw,'owner');break
   except Exception as e: messagebox.showerror('Setup',str(e),parent=root)
 root.destroy()
 server=tracker.ThreadingHTTPServer(('127.0.0.1',8765),tracker.Handler)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 loop=asyncio.new_event_loop(); stopping=threading.Event()
 def worker():
  asyncio.set_event_loop(loop)
  async def run():
   async with tracker.client: await tracker.client.start(token)
  try: loop.run_until_complete(run())
  except Exception:
   traceback.print_exc();icon.notify('Bot disconnected. See tray.log.','AA Tracker')
  finally: loop.close()
 def quit_app(icon,item):
  if stopping.is_set(): return
  stopping.set()
  if loop.is_running():
   try: asyncio.run_coroutine_threadsafe(tracker.client.close(),loop).result(timeout=10)
   except Exception: traceback.print_exc()
  server.shutdown();server.server_close();icon.stop()
 def open_web(icon,item): webbrowser.open('http://127.0.0.1:8765')
 icon=pystray.Icon('AA Tracker',Image.open(ROOT/'assets'/'tray_icon.png'), 'AA Tracker '+('TEST' if tracker.TEST_DROPS else 'LIVE'),pystray.Menu(pystray.MenuItem('Open dashboard',open_web,default=True),pystray.MenuItem('Exit tracker',quit_app)))
 def setup(icon):
  icon.visible=True;threading.Thread(target=worker,daemon=True).start();webbrowser.open('http://127.0.0.1:8765')
 icon.run(setup=setup)
except Exception:
 traceback.print_exc()
 r=tk.Tk();r.withdraw();messagebox.showerror('AA Tracker','Startup failed. See tray.log in the tracker folder.');r.destroy()
