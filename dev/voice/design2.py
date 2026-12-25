# many voices at once : design2.py who n firstseed   -> ref/<who>_<seed>.wav, then judged
import sys,os; sys.path.insert(0,'/home/claude/game/voice'); from gen import spoken; import soundfile as sf,re
src=open('/home/claude/game/voice/casting.py').read(); ns={}; exec(src[src.index("T={"):src.index("def fit")],ns); T=ns['T']
MORE={'gramps':(['(八十五歲的老爺爺，男性，聲音蒼老沙啞，氣息虛弱，說話慢吞吞，很慈祥)','(老年男性，八十多歲，嗓音沙啞低沉，有點顫抖，語速很慢，迷迷糊糊)','(An 85-year-old grandfather, raspy trembling aged male voice, slow, sleepy, kind)','(八十歲的台灣阿公，男性，老人嗓音，沙啞，慢條斯理，咬字清楚)'],'哎呀，我這個眼睛啊，看什麼都霧霧的。早上搭車，中午吃麵。'),
'lady':(['(五十五歲的台灣麵攤老闆娘，中年婦女，嗓門大，聲音沙啞，爽朗，咬字清楚)','(五十歲的婦人，市場裡賣麵的老闆娘，聲音厚實響亮，熱情，講話俐落，台灣腔)'],'來來來，裡面坐，今天的魯蛋很入味。小菜自己拿，不要客氣啦。'),
'guest':(['(六十歲的台灣阿伯，男性，嗓門大，聲音沙啞，很驚訝，咬字清楚)'],'哇，他在裡面坐了兩個小時，都沒有動，比我還厲害。'),
'sumo':(['(三十五歲的相撲選手，身材非常巨大的男性，聲音極度低沉渾厚，說話很慢，很溫柔，咬字清楚)','(A gigantic sumo wrestler, extremely deep booming slow gentle male voice)'],'今天練習，很累。我先躺一下。沒有關係，你睡吧，我不會動。'),
'chief':(['(六十歲的台灣里長，中老年男性，聲音圓潤宏亮，客套，官腔，咬字清楚，台灣腔)','(六十二歲的地方官員，男性，聲音渾厚，說話客氣周到，慢條斯理，台灣腔)'],'各位里民大家好，有什麼事情儘管跟我說，不用客氣，請坐。'),
'boss':(['(五十五歲的台灣黑道大哥，男性，聲音非常低沉沙啞，感冒鼻塞，鼻音很重，講得很慢，咬字清楚)'],'我沒事，只是感冒。鼻子塞了三天，來這裡蒸一蒸。你不用怕我。')}
if __name__=='__main__':
    import pyvox; v=pyvox.Vox()
    for job in sys.argv[1:]:
        k,n,s0=job.split(':'); P,t=(MORE.get(k) or T[k])[:2]; rows=[dict(text=spoken(P[i%len(P)]+t),ref=None,seed=int(s0)+i,n=int(len(re.sub(r'[^\u4e00-\u9fff]','',t))*2.6+12)) for i in range(int(n))]
        for a in range(0,len(rows),20):
            W,e=v.say(rows[a:a+20])
            for r,w in zip(rows[a:a+20],W): sf.write(f"/home/claude/vo/ref/{k}_{r['seed']}.wav",w,v.sr,subtype='PCM_16')
        print(k,n,'done',flush=True)
