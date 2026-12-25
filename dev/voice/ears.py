# ask a listening model what a clip sounds like. ears.py file... [-q question]
import sys,json,base64,urllib.request,time
def ask(f,q,port=9940,n=160):
    b=base64.b64encode(open(f,'rb').read()).decode()
    d=dict(messages=[{'role':'user','content':[{'type':'input_audio','input_audio':{'data':b,'format':'wav'}},{'type':'text','text':q}]}],max_tokens=n,temperature=0)
    r=urllib.request.Request(f'http://127.0.0.1:{port}/v1/chat/completions',json.dumps(d).encode(),{'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r,timeout=900) as x: return json.loads(x.read())['choices'][0]['message']['content']
if __name__=='__main__':
    a=sys.argv[1:]; q='听这段录音，只描述说话人的声音，不要转写内容。用一行回答：性别；大概年龄；音色；语速；情绪；口音（例如台湾腔、北京腔、标准普通话）；听起来像真人还是机器合成。'
    if '-q' in a: i=a.index('-q'); q=a[i+1]; a=a[:i]+a[i+2:]
    for f in a: t=time.time(); print(f.split('/')[-1],'|',ask(f,q).replace('\n',' '),'|',round(time.time()-t),'s',flush=True)
