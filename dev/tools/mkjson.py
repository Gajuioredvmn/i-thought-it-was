# src/a/*.bin -> *.json (base64), only where the .bin is newer
import json,base64,os,glob
for b in glob.glob('/home/claude/game/src/a/*.bin'):
    j=b[:-3]+'json'
    if os.path.exists(j) and os.path.getmtime(j)>=os.path.getmtime(b): continue
    json.dump({'about':'3D shapes and baked colours for the game, quantised, base64','name':os.path.basename(b)[:-4],'data':base64.b64encode(open(b,'rb').read()).decode()},open(j,'w'),separators=(',',':')); print('json',os.path.basename(b))
