# the order slip lying beside his own bowl
import numpy as np, fontkit
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T='0123456789×點菜單陽春麵乾滷蛋青貢丸湯阿公自取請數量品名加三顆一二〇１２３四五六'
BK='/tmp/boku3.ttf'; print('miss',fontkit.build('yuji-boku',T,BK))
SM='/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'; SB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
F=lambda p,s: ImageFont.truetype(p,int(s),index=3 if p.endswith('ttc') else 0)
rng=np.random.RandomState(3); w,h=600,780
a=np.ones((h,w,3),np.float32)*np.array((250,244,226)); a+=rng.normal(0,2.5,(h,w,1)); im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
ink=(34,30,28); red=(206,24,18)
d.text((w/2,70),'點菜單',font=F(SB,86),fill=ink,anchor='mm'); d.line((36,132,w-36,132),fill=ink,width=7)
rows=[('陽春麵','1'),('滷蛋','3'),('青菜',''),('貢丸湯','')]
for i,(n,q) in enumerate(rows):
    y=205+i*128; d.text((58,y),n,font=F(SB,82),fill=ink,anchor='lm'); d.line((36,y+62,w-36,y+62),fill=(150,140,126),width=4)
    if q:
        if q=='1': d.line([(500,y-46),(497,y-10),(493,y+44)],fill=red,width=13,joint='curve')
        else: [d.text((492+k*2,y+k),q,font=F(BK,150),fill=red,anchor='mm') for k in range(3)]
# ringed twice in red pencil : these he has to fetch himself
for k in range(2):
    P=[]; 
    for t in np.linspace(-.3,6.45,60): P.append((300+(262+7*k)*np.cos(t+.1*k)+3*np.sin(3*t),333+(66+5*k)*np.sin(t+.1*k)))
    d.line(P,fill=red,width=8,joint='curve')
d.text((w/2,728),'滷蛋請自取',font=F(SB,56),fill=red,anchor='mm')
im=im.filter(ImageFilter.GaussianBlur(.7)); im.save('/tmp/s_slip.png'); print('ok')
