# copies only what the page really uses into dist/ and proves it by loading everything from there
import os,shutil,glob,sys
S='/home/claude/game/src/'; D='/home/claude/game/dist/'
shutil.rmtree(D,ignore_errors=True); os.makedirs(D+'js'); os.makedirs(D+'a')
for f in('index.html','style.css'): shutil.copy(S+f,D+f)
for f in glob.glob(S+'js/*.js'): shutil.copy(f,D+'js/')
use=['arm.bin','arm_chop.bin','arm_knock.bin','arm_pet.bin','button.bin','cat.bin','wig.bin']+[c+'.bin' for c in('rocker','twinA','twinB','vendor','chief','boss','sumo')]+[f'room_{r}.{e}' for r in('mrt','noodle','fruit','office','tile','lounge') for e in('webp','bin')]+[f'front_{r}.webp' for r in('noodle','fruit','office')]+['d_rocker.webp','d_chief.webp','d_boss.webp','drops.webp','noise.webp']+[f+'.woff2' for f in('lub','boku','dela','sansb','serifb','serifm')]+['voice.json']+[f'v_{p}.mp3' for p in __import__('json').load(open(S+'a/voice.json'))['packs']]
import json,base64
for f in use:
    if f.endswith('.bin'):
        j=f[:-3]+'json'; json.dump({'about':'3D shapes and baked colours for the game, quantised, base64','name':f[:-4],'data':base64.b64encode(open(S+'a/'+f,'rb').read()).decode()},open(S+'a/'+j,'w'),separators=(',',':')); f=j
    shutil.copy(S+'a/'+f,D+'a/'+f)
n=sum(len(fs) for _,_,fs in os.walk(D)); b=sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(D) for f in fs); print(n,'files',round(b/1e6,2),'MB')
from playwright.sync_api import sync_playwright; from shot import serve,ARGS
s=serve(D[:-1],8301); bad=[];got=set()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARGS); pg=b.new_page(viewport={'width':240,'height':460}); pg.on('response',lambda r:(got.add(r.url.split('8301/')[-1]),bad.append((r.status,r.url)) if r.status>=400 else None)); pg.on('pageerror',lambda e:print('PE',e)); pg.on('console',lambda m:print(m.type,m.text[:200]) if m.type=='error' else None)
    pg.goto('http://127.0.0.1:8301/index.html'); pg.wait_for_function('window.__all===true',timeout=120000); pg.wait_for_timeout(1500); pg.evaluate("async()=>{const v=await import('./js/voice.js'); await v.need('n_mrt','n_noodle','n_fruit','n_office','n_boss','endless','end');}"); print('log',pg.evaluate('window.__log')); b.close()
s.shutdown(); print('bad',bad); allf={os.path.relpath(os.path.join(r,f),D) for r,_,fs in os.walk(D) for f in fs}; print('never loaded:',sorted(allf-got)); print('outside:',sorted(got-allf))
