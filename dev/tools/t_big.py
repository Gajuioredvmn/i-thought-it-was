# one moment of one reaction, large : t_big.py out key v side seconds
from play import *
import sys
from PIL import Image
out,key=sys.argv[1],sys.argv[2]; v,sg=int(sys.argv[3]),int(sys.argv[4]); t0=float(sys.argv[5]); ID=['mrt','noodle','fruit','office','boss']
exec(open('t_take.py').read().split('def st(')[0].split('big=')[1].split('\n',1)[1])
src=open('t_seq.py').read(); body=src[src.index('def st(pg,pump):'):src.index("    ims=[]\n")]; exec(body+"    pg.evaluate('()=>{window.__skip=0}'); pump(1,8); pg.wait_for_timeout(60); pg.screenshot(path=f'/home/claude/game/prev/{out}.png')\n")
run(st,w=412,h=800,dpr=2.0,port=8296)
