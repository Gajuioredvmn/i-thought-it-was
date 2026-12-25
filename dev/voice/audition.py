# the audition : one line per character over a still of the scene
import sys,os,json,subprocess; sys.path.insert(0,'/home/claude/game/voice'); import numpy as np,soundfile as sf
from PIL import Image,ImageDraw,ImageFont
from gen import *; import mix
P='/home/claude/vo/pic/'; T='/tmp/aud/'; os.makedirs(T,exist_ok=True); W,H=720,1280
S=[('list','老伴（字條）',[('grandma','買顆西瓜帶去',None)]),('mrt-ring_0_0','搖滾哥',[('rocker','……您到哪一站？',None)]),('mrt-ring_0_1','阿公',[('gramps','終點站。',None)]),('noodle-egg_0_0','雙胞胎阿伯（弟弟）',[('twinB','痛。',None)]),('noodle-egg_0_1','雙胞胎阿伯（哥哥）',[('twinA','……他夾的是我。',None)]),('fruit-melon_1_0','水果攤老闆',[('vendor','……還沒熟啦。',None)]),('office-wig_0_0','里長伯',[('chief','……今天天氣不錯。',None)]),('boss-nose_1_0','阿公',[('gramps','……沒有聲音？',None)]),('boss-nose_1_2','鼻塞大哥',[('boss','……嗶、嗶。',None)]),('boss-nose_0_0','鼻塞大哥（通了）',[('boss','……通了。',None)]),('pa_mrt','車站廣播',[('station','阿公，終點站到了。\n您坐過頭三次了，\n先去吃個飯吧。',None)]),('pa_noodle','麵攤老闆娘',[('lady','滷蛋三顆，三十塊。\n找里長？他下午才在，\n帶顆西瓜去吧。',3)]),('pa_boss','館內廣播',[('bath','不好意思，櫃檯睡著了。\n阿公先去休息室躺一下，\n裡面住了相撲隊，請小聲。',2)]),('paper','新聞主播',[('anchor','#h:mrt-ring:0',None),('anchor','#b:mrt-ring:0',11)]),('paper','阿公',[('gramps','#1:我以為是拉環',None)])]
by={(x['who'],x['shown']):x for x in L}; font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',40,index=3); parts=[]; snd=[]; t=0
for n,(pic,name,ls) in enumerate(S):
    a=[np.zeros(int(.35*mix.SR))]
    for who,s,seed in ls:
        x=by[(who,s)]; d=load(x); q=next((q for q in d['takes'] if q['seed']==seed),None) or min(d['takes'],key=lambda q:q.get('score',9)); w,sr=sf.read(O+q['f'],dtype='float32'); a+=[mix.finish(x,w,sr),np.zeros(int(.45*mix.SR))]
    a=np.concatenate(a); im=Image.open(P+pic+'.png').convert('RGB'); k=W/im.width; im=im.resize((W,round(im.height*k)),Image.LANCZOS); bg=Image.new('RGB',(W,H),(26,18,12)); bg.paste(im,(0,(H-im.height)//2+40 if im.height<H else H-im.height)); D=ImageDraw.Draw(bg); D.rectangle([0,0,W,78],fill=(26,18,12)); tw=D.textlength(name,font=font); D.text(((W-tw)/2,12),name,font=font,fill=(244,233,208)); bg.save(f'{T}{n}.png'); parts.append((f'{T}{n}.png',len(a)/mix.SR)); snd.append(a); t+=len(a)/mix.SR
sf.write(T+'a.wav',np.concatenate(snd),mix.SR,subtype='PCM_16'); open(T+'l.txt','w').write(''.join(f"file '{f}'\nduration {d:.3f}\n" for f,d in parts)+f"file '{parts[-1][0]}'\n")
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',T+'l.txt','-i',T+'a.wav','-vf','fps=25,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','20','-tune','stillimage','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',sys.argv[1]],check=True); print(round(t,1),'s',os.path.getsize(sys.argv[1])//1000,'KB')
