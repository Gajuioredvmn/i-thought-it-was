import sys, asyncio, json, os, http.server, threading, functools
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(d,port):
    h=functools.partial(H,directory=d); s=http.server.ThreadingHTTPServer(('127.0.0.1',port),h); threading.Thread(target=s.serve_forever,daemon=True).start(); return s
ARGS=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--enable-webgl','--mute-audio']
if __name__=='__main__':
    s=serve('/home/claude/game/src',8123)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); 
        for a in sys.argv[1:]:
            out,q=a.split('=',1); pg=b.new_page(viewport={'width':412,'height':840}); logs=[]; pg.on('console',lambda m:logs.append(m.text)); pg.on('pageerror',lambda e:logs.append('PE '+str(e)))
            pg.goto('http://127.0.0.1:8123/test.html?'+q)
            try: pg.wait_for_function("document.title.startsWith('OK')||document.title.startsWith('ERR')",timeout=60000)
            except Exception as e: logs.append('timeout')
            pg.screenshot(path=f'/home/claude/game/prev/{out}.png'); print(out,pg.title(),[l[:600] for l in logs][:6]); pg.close()
        b.close()
