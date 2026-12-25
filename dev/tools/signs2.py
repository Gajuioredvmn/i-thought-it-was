import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import fontkit
SB='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; SM='/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'; SE='/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc'
BK='/tmp/boku2.ttf'; LB='/tmp/lub2.ttf'
def F(p,s): return ImageFont.truetype(p,int(s),index=3 if p.endswith('ttc') else 0)
T='陽春麵乾滷蛋豆腐海帶湯小菜四十五元包甜不免錢請勿敲打一顆百兩西瓜鳳梨大里長服務鄉功在民古道熱腸為先看清楚再摸老花眼鏡牌假牙體操讓座博愛下站麵攤水果辦公室三溫暖往謝光臨本日公休貢丸餛飩魯肉飯燙青菜今特價產地直送很的賣完為止也掉0123456789 '
def mk(): print('boku miss',fontkit.build('yuji-boku',T,BK),'lub miss',fontkit.build('wdxl-lubrifont-tc',T,LB))
rng=np.random.RandomState(4)
def paper(w,h,c,n=6): a=np.ones((h,w,3),np.float32)*np.array(c); a+=rng.normal(0,n,(h,w,1)); y,x=np.mgrid[0:h,0:w]; a+= (np.sin(x*.013+1)*np.sin(y*.017))[...,None]*5; return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def vstrip(path,t,price=None,c=(205,38,30),fg=(22,14,12),w=150,h=620,f=BK):
    im=paper(w,h,c); d=ImageDraw.Draw(im); s=w*.66; n=len(t); y=h*.09
    lh=min(s*1.06,(h*(.66 if price else .86))/n)
    for ch in t: d.text((w/2,y+lh/2),ch,font=F(f,s),fill=fg,anchor='mm'); y+=lh
    if price: 
        for ch in price: d.text((w/2,y+lh*.55),ch,font=F(f,s*.86),fill=fg,anchor='mm'); y+=lh*.86
    im.save(path)
def card(path,l1,l2=None,w=420,h=280,c=(196,158,104),fg=(190,18,12),fg2=(24,20,18)):
    im=paper(w,h,c,9); d=ImageDraw.Draw(im)
    for i in range(0,w,11): d.line((i,0,i,h),fill=tuple(int(q*.96) for q in c),width=2)
    d.text((w/2,h*(.36 if l2 else .5)),l1,font=F(BK,h*(.52 if l2 else .66) if len(l1)<4 else w/len(l1)*.98),fill=fg,anchor='mm')
    if l2: d.text((w/2,h*.78),l2,font=F(BK,min(h*.32,w/len(l2)*.92)),fill=fg2,anchor='mm')
    im.save(path)
def plaque(path,t,w=720,h=300):
    im=paper(w,h,(150,16,14),4); d=ImageDraw.Draw(im); g=(226,178,74); d.rectangle((14,14,w-15,h-15),outline=g,width=9); d.rectangle((32,32,w-33,h-33),outline=g,width=3); n=len(t)
    for i,ch in enumerate(t): d.text((w*(.5+(i-(n-1)/2)*.205),h*.5),ch,font=F(SE,h*.46),fill=g,anchor='mm')
    im.save(path)
def ad(path,big,small,bg,fg,w=620,h=260):
    im=paper(w,h,bg,2); d=ImageDraw.Draw(im); d.text((w*.05,h*.36),big,font=F(LB,h*.44),fill=fg,anchor='lm'); d.text((w*.05,h*.76),small,font=F(LB,h*.24),fill=fg,anchor='lm')
    if '眼鏡' in big: 
        for s in(0,1): d.rounded_rectangle((w*(.66+s*.155),h*.36,w*(.79+s*.155),h*.66),24,outline=fg,width=11)
        d.line((w*.79,h*.47,w*.815,h*.47),fill=fg,width=11)
    if '假牙' in big: d.rounded_rectangle((w*.66,h*.30,w*.94,h*.72),40,fill=(226,96,92)); [d.rounded_rectangle((w*(.685+i*.0395),h*.40,w*(.720+i*.0395),h*.62),8,fill=(252,248,236)) for i in range(6)]
    if '西瓜' in big: d.pieslice((w*.66,h*.02,w*.96,h*.92),20,160,fill=(26,110,58)); d.pieslice((w*.68,h*.05,w*.94,h*.84),20,160,fill=(222,44,48)); [d.ellipse((w*(.75+i*.045),h*(.56+.07*(i%2)),w*(.758+i*.045),h*(.60+.07*(i%2))),fill=(20,14,12)) for i in range(4)]
    im.save(path)
def route(path,w=1500,h=190):
    im=paper(w,h,(238,240,240),2); d=ImageDraw.Draw(im); y=h*.62; d.line((60,y,w-60,y),fill=(212,58,36),width=16); st=['捷運','麵攤','水果攤','里長辦公室','三溫暖','休息室']; st=['家','麵攤','水果攤','里長辦公室','三溫暖','休息'] if False else ['大里','麵攤','水果攤','里長辦公室','三溫暖','下站']
    for i,s in enumerate(st): x=60+(w-120)*i/5; d.ellipse((x-17,y-17,x+17,y+17),fill=(255,255,255),outline=(40,40,44),width=6); d.text((min(max(x,80),w-90),h*.28),s,font=F(SM,36),fill=(30,30,34),anchor='mm')
    im.save(path)
def frame_photo(path,k,w=300,h=380):
    r=np.random.RandomState(k); im=paper(w,h,(238,232,216),2); d=ImageDraw.Draw(im); bg=[(120,150,170),(170,140,110),(130,160,120)][k%3]; d.rectangle((24,24,w-24,h-24),fill=bg); d.ellipse((w*.34,h*.24,w*.66,h*.54),fill=(222,178,146)); d.pieslice((w*.16,h*.54,w*.84,h*1.2),180,360,fill=[(40,60,110),(140,40,36),(60,64,70)][k%3]); d.rectangle((24,h-24,w-24,h),fill=(238,232,216)); im.filter(ImageFilter.GaussianBlur(1.2)).save(path)
if __name__=='__main__':
    mk(); P='/tmp/s_'
    for i,(t,p) in enumerate((('陽春麵','四十'),('乾麵','四十五'),('滷蛋','十元'),('貢丸湯','三十'),('青菜','四十'),('魯肉飯','三十'))): vstrip(P+f'menu{i}.png',t,p,c=(206,44,34) if i%2==0 else (238,212,120))
    card(P+'sweet.png','包甜','不甜免錢'); card(P+'noknock.png','請勿敲打',None,w=460,h=170); card(P+'price.png','一顆','一百五',w=300,h=260); card(P+'pine.png','鳳梨','三顆百元',w=300,h=230,c=(226,214,182))
    plaque(P+'pl1.png','服務鄉里'); plaque(P+'pl2.png','古道熱腸'); 
    ad(P+'ad1.png','老花眼鏡','看清楚再摸',(24,86,124),(248,240,214)); ad(P+'ad2.png','老牌假牙','體操也不掉',(240,206,84),(120,24,16)); ad(P+'ad3.png','西瓜大特價','今日賣完為止',(236,240,226),(24,104,56)); route(P+'route.png')
    for k in range(3): frame_photo(P+f'ph{k}.png',k)
    im=paper(640,260,(28,38,36),3); d=ImageDraw.Draw(im); d.text((320,96),'休 息 室',font=F(SE,104),fill=(226,186,110),anchor='mm'); d.text((320,206),'請輕聲細語，看清楚再躺',font=F(SM,40),fill=(206,196,170),anchor='mm'); im.save(P+'quiet.png')
    im=paper(520,170,(120,72,34),5); d=ImageDraw.Draw(im); d.rectangle((8,8,511,161),outline=(214,170,80),width=5); d.text((260,82),'里　長',font=F(SE,100),fill=(236,196,104),anchor='mm'); im.save(P+'name.png')
    im=paper(360,480,(250,248,240),2); d=ImageDraw.Draw(im); d.rectangle((0,0,360,90),fill=(196,30,24)); d.text((180,46),'十二月',font=F(SB,58),fill=(255,250,240),anchor='mm'); d.text((180,270),'23',font=F(SB,210),fill=(196,30,24),anchor='mm'); d.text((180,430),'宜看清楚',font=F(SB,44),fill=(40,36,34),anchor='mm'); im.save(P+'cal.png')
