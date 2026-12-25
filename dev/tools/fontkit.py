import os,glob,sys,io
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.merge import Merger
R='/home/claude/game/fonts/node_modules/@fontsource/'
def build(name,chars,out,weight='400',flavor=None):
    fs=sorted(glob.glob(f'{R}{name}/files/{name}-*-{weight}-normal.woff2')); need=set(map(ord,chars)); parts=[]
    fs=[f for f in fs if not any(x in os.path.basename(f) for x in('latin-ext','cyrillic','vietnamese'))]
    for f in fs:
        if not need: break
        ft=TTFont(f); cm=set(ft.getBestCmap()); hit=need&cm
        if not hit: continue
        o=subset.Options(); o.layout_features=[]; o.name_IDs=['*']; o.notdef_outline=True; o.drop_tables+=['GSUB','GPOS','GDEF','vhea','vmtx','VORG','BASE']; s=subset.Subsetter(o); s.populate(unicodes=hit); s.subset(ft); ft.flavor=None; p=f'/tmp/_sub{len(parts)}.ttf'; ft.save(p); parts.append(p); need-=hit
    if len(parts)==1: m=TTFont(parts[0])
    else: m=Merger().merge(parts)
    if flavor: m.flavor=flavor
    m.save(out); return ''.join(map(chr,sorted(need)))
def noto(kind,weight,chars,out,flavor=None):
    p=f'/usr/share/fonts/opentype/noto/Noto{kind}CJK-{weight}.ttc'; from fontTools.ttLib import TTCollection
    n=[i for i,f in enumerate(TTCollection(p).fonts) if 'TC' in f['name'].getDebugName(1)][0]
    ft=TTFont(p,fontNumber=n); o=subset.Options(); o.layout_features=['palt','halt','vert'] if False else []; o.desubroutinize=True; o.hinting=False; s=subset.Subsetter(o); s.populate(text=chars); s.subset(ft); ft.flavor=flavor; ft.save(out)
if __name__=='__main__':
    t='緊急按鈕我以為是熱昏頭請勿觸碰他人湯極0123456789分計。「」'
    print('miss dela:',build('dela-gothic-one',t,'/tmp/dela.ttf')); print('miss lub:',build('wdxl-lubrifont-tc',t,'/tmp/lub.ttf')); print('miss boku:',build('yuji-boku',t,'/tmp/boku.ttf'))
