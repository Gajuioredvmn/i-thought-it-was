from play import *
from PIL import Image
def st(pg,pump):
    pg.evaluate("async()=>{ window.__skip=1; const m=await import('./js/news.js'); const c=document.createElement('canvas'); c.width=91;c.height=162; const x=c.getContext('2d'); x.fillStyle='#998'; x.fillRect(0,0,91,162); const p=c.toDataURL('image/jpeg'); m.ORDER.forEach((k,i)=>{ if(i%5!==4)__game.save.clips[k]={n:1+i%3,v:i%3,p}; }); }"); pg.click('#menu [data-act=album]'); pg.wait_for_timeout(300); ims=[]
    for y in(0,560,1120,1680,2240): pg.evaluate("(y)=>document.querySelector('.book').scrollTo(0,y)",y); pg.wait_for_timeout(80); pg.screenshot(path='/home/claude/game/prev/_t.png'); ims.append(Image.open('/home/claude/game/prev/_t.png').convert('RGB'))
    w,h=ims[0].size; W=Image.new('RGB',(w*len(ims),h)); [W.paste(x,(k*w,0)) for k,x in enumerate(ims)]; W.save('/home/claude/game/prev/album.jpg',quality=85)
run(st,w=390,h=700,dpr=1.0,port=8301)
