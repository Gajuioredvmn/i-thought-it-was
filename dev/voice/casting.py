# keep trying voices for a character until one fits : right sex, right age, right pitch, clear words
import sys,os,time,json; sys.path.insert(0,'/home/claude/game/voice'); import vt,vtl,age,numpy as np,soundfile as sf
R='/home/claude/vo/ref/'
T={ # descriptions, passage, sex, age, pitch, pace
'gramps':(['(老年男性，八十歲，聲音低沉沙啞蒼老，語速緩慢，台灣腔)','(An 80-year-old Taiwanese man, deep raspy weathered old male voice, slow, tired, gentle)','(八十五歲的老爺爺，男性，蒼老沙啞，牙齒漏風，氣音重，講話很慢，台灣國語口音)'],'哎呀，我這個眼睛啊，看什麼都霧霧的。早上搭車，中午吃麵。','m',(63,99),(105,175),(2.6,4.6)),
'twinA':(['(六十八歲的台灣老伯，男性，聲音乾啞，中低音，語氣平淡，台灣國語口音)','(A 68-year-old Taiwanese man, dry flat deadpan old male voice, Taiwanese Mandarin accent)'],'我們兩個一起來吃麵，吃了四十年了。他吃什麼，我就吃什麼。','m',(56,99),(100,165),(3.6,5.8)),
'chief':(['(六十歲的台灣里長，中老年男性，聲音圓潤宏亮，客套，官腔，台灣腔)','(A 60-year-old Taiwanese village chief, mature resonant male voice, polite and official, Taiwanese Mandarin accent)'],'各位里民大家好，有什麼事情儘管跟我說，不用客氣，請坐。','m',(48,99),(105,175),(3.8,6)),
'anchor':(['(五十歲的電視新聞男主播，中年男性，聲音低沉穩重，字正腔圓，非常正經嚴肅，台灣腔)','(A 50-year-old male TV news anchor, deep authoritative serious voice, clear diction, Taiwanese Mandarin accent)'],'各位觀眾晚安，歡迎收看晚間新聞。首先為您播報一則今天早上的消習。','m',(38,80),(90,145),(4.2,6)),
'lady':(['(五十五歲的台灣麵攤老闆娘，中年女性，嗓門大，爽朗，講話快，台灣國語口音)','(A 55-year-old Taiwanese noodle shop owner lady, loud cheerful brisk middle-aged female voice, Taiwanese Mandarin accent)'],'來來來，裡面坐，今天的滷蛋很入味。小菜自己拿，不要客氣啦。','f',(42,80),(170,290),(4.2,6.5)),
'grandma':(['(七十八歲的台灣老奶奶，老年女性，聲音蒼老沙啞，愛碎碎念，很溫暖，台灣國語口音)','(A 78-year-old Taiwanese grandma, aged raspy warm female voice, nagging lovingly, Taiwanese Mandarin accent)'],'你喔，出門要記得帶眼鏡。中午不要忘記吃飯，早一點回來睡覺。','f',(62,99),(140,240),(3.4,5.4)),
'vendor':(['(五十歲的台灣水果攤老闆，中年男性，嗓門粗，聲音低沉厚實，很睏，懶洋洋，台灣國語口音)'],'來喔，西瓜很甜，不甜不用錢。天氣這麼熱，我先瞇一下。','m',(42,75),(95,170),(3.2,5.2)),
'bath':(['(四十五歲的台灣中年女性，三溫暖館內廣播，聲音溫柔低沉，輕聲細語，台灣腔)'],'各位貴賓晚安，本館營業到凌晨兩點。泡湯之後，請多喝水。','f',(32,70),(150,235),(3.4,5.2)),
'crew':(['(三十五歲的台灣捷運站務員，男性，客氣，有點疲倦，台灣腔)'],'先生，不好意思，這裡是終點站了，請您先下車，謝謝。','m',(25,50),(95,170),(3.8,6)),
'citizen':(['(四十歲的台灣婦人，女性，講話認真，台灣國語口音)'],'我家門口的路燈壞了三天，我來跟里長講一下，他說會處理。','f',(32,70),(170,270),(3.8,6)),
'guest':(['(六十歲的台灣阿伯，男性，嗓門大，台灣國語口音，很驚訝)'],'哇，他在裡面坐了兩個小時，都沒有動，比我還厲害。','m',(48,90),(110,200),(3.6,6)),
}
def fit(k,w,sr):
    p,t,sex,(a0,a1),(f0,f1),(c0,c1)=T[k]; a,g,h=age.age(w,sr); m=vt.meas(w,sr); per=vt.per(t,vt.hear(w,sr)[0]); c=len(vt.py(t))/max(.1,m['off']-m['on']); o=lambda x,a,b:max(0,a-x,x-b)
    s=(1-(g[1] if sex=='m' else g[0]))*6+o(a,a0,a1)*.09+o(m['f0'],f0,f1)*.03+o(c,c0,c1)*1.2+per*8
    return dict(s=round(float(s),2),age=round(a),sex=g,f0=float(m['f0']),cps=round(float(c),1),per=round(per,2),dur=round(m['dur'],1))
if __name__=='__main__':
    who=sys.argv[1].split(','); n=int(sys.argv[2]); s0=int(sys.argv[3]) if len(sys.argv)>3 else 21; best={}
    for r in range(n):
        for k in who:
            if k in best and best[k][0]<=.12: continue
            P=T[k][0]; d=P[r%len(P)]; s=s0+r; f=f'{R}{k}_{s}.wav'; t0=time.time()
            if os.path.exists(f): w,sr=sf.read(f,dtype='float32')
            else: w,sr=vt.say(d+T[k][1],seed=s); sf.write(f,w,sr)
            q=fit(k,w,sr); print(k,s,q,round(time.time()-t0),flush=True)
            if k not in best or q['s']<best[k][0]: best[k]=(q['s'],s)
    print('BEST',best)
