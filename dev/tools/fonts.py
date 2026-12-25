import re,glob,os,fontkit
src=''.join(open(f,encoding='utf8').read() for f in glob.glob('../src/js/*.js') if 'three' not in f)+open('../src/index.html',encoding='utf8').read()+open('../src/style.css',encoding='utf8').read()
cjk=''.join(sorted(set(re.findall(r'[\u2000-\u206f\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]',src)))); asc=''.join(map(chr,range(32,127)))
news=open('../src/js/news.js',encoding='utf8').read(); nc=''.join(sorted(set(re.findall(r'[\u2000-\u206f\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]',news))))
A='../src/a/'
def rep(n): print(n,os.path.getsize(A+n)//1024,'KB')
m=fontkit.build('wdxl-lubrifont-tc',cjk+asc,A+'lub.woff2',flavor='woff2'); rep('lub.woff2'); print('lub missing:',m)
stage=open('../src/js/stages.js',encoding='utf8').read(); names=''.join(re.findall(r"name:'([^']+)'",stage)); bk=names+'我以為是早上搭車中午吃麵下午買瓜傍晚洽公晚上泡湯終於有床又睡著了再來一次看錯簿休息一下…老伴留'
bk+=''.join(re.findall(r"MEMO=\[([^\]]+)\]",news))
m=fontkit.build('yuji-boku',''.join(set(bk)),A+'boku.woff2',flavor='woff2'); rep('boku.woff2'); print('boku missing:',m)
dl=''.join(re.findall(r"SHOUT=\{[^}]+\}",news))+'拉環滷蛋西瓜摸貓按鈕抓對了盲好快公分差？！哈啾還給我站起來不能退你誰啊嗯…82.0123456789'+asc
m=fontkit.build('dela-gothic-one',''.join(set(dl)),A+'dela.woff2',flavor='woff2'); rep('dela.woff2'); print('dela missing:',m)
main=open('../src/js/ui.js',encoding='utf8').read(); extra=''.join(set(re.findall(r'[\u2000-\u206f\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]',main+names)))
fontkit.noto('Serif','Black',nc+extra+asc,A+'serifb.woff2','woff2'); rep('serifb.woff2'); fontkit.noto('Serif','Medium',nc+extra+asc,A+'serifm.woff2','woff2'); rep('serifm.woff2')
fontkit.noto('Sans','Black',''.join(set(dl)),A+'sansb.woff2','woff2'); rep('sansb.woff2')
