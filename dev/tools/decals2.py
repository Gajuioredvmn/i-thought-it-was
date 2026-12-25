import numpy as np, fontkit
from PIL import Image, ImageDraw, ImageFont, ImageFilter
fontkit.build('dela-gothic-one','搖滾不死里長ROCK吼',"/tmp/dela2.ttf"); 
D=lambda s: ImageFont.truetype('/tmp/dela2.ttf',int(s)); SB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
def crack(a,seed,amt=.5):
    r=np.random.RandomState(seed); h,w=a.shape; n=np.zeros((h,w),np.float32)
    for o in(6,14,34,80): q=np.asarray(Image.fromarray((r.rand(max(2,h//(h//o+1)*0+o),o)*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),np.float32)/255; n+=np.abs(q-.5)*2/4
    return np.clip(a*(np.clip((n-(.16*amt))/.05,0,1)),0,1)
# rocker : lightning through a ring, brush type
W,H=680,720; im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im); cx,cy=W,H*.80
d.ellipse((cx-430,cy-430,cx+430,cy+430),outline=255,width=30)
bolt=[(90,-520),(-250,60),(-40,60),(-150,520),(260,-110),(40,-110),(190,-520)]; d.polygon([(cx+x,cy+y) for x,y in bolt],fill=0); im2=Image.new('L',im.size,0); d2=ImageDraw.Draw(im2); d2.polygon([(cx+x*.90+4,cy+y*.92) for x,y in bolt],fill=255)
t=Image.new('L',im.size,0); dt=ImageDraw.Draw(t); f=D(250); dt.text((W,H*2-210),'搖滾不死',font=f,fill=255,anchor='mm')
base=np.maximum(np.asarray(im,np.float32),np.asarray(t,np.float32))/255; b2=np.asarray(im2,np.float32)/255
a=crack(np.maximum(base,b2),3); rgb=np.zeros((H*2,W*2,3),np.float32); rgb[:]=(214,206,190); rgb[b2>.5]=(238,190,38); o=np.concatenate([rgb,(a*235)[...,None]],-1).clip(0,255).astype(np.uint8); Image.fromarray(o,'RGBA').resize((W,H),Image.LANCZOS).save('../src/a/d_rocker.webp',quality=88,method=6,exact=True)
# chief : name patch on the vest
W,H=300,300; im=Image.new('RGBA',(W,H),(255,255,255,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((14,70,W-14,H-76),16,fill=(246,240,222,255)); d.rounded_rectangle((22,78,W-22,H-84),11,outline=(24,70,48,255),width=6); d.text((W/2,H/2-4),'里長',font=ImageFont.truetype(SB,104,index=3),fill=(24,70,48,255),anchor='mm'); im.save('../src/a/d_chief.webp',quality=92,method=6,exact=True)
