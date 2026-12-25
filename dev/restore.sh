#!/bin/sh
# puts the repository back into the folders the tools expect
set -e
R=$(cd "$(dirname "$0")/.." && pwd); G=${1:-/home/claude/game}; V=${2:-/home/claude/vo}
if [ -e "$G/src" ]; then echo "$G/src already exists, nothing was changed"; exit 1; fi
mkdir -p "$G/src" "$G/prev" "$G/bak" "$V/cast"
cp -r "$R/index.html" "$R/style.css" "$R/js" "$R/a" "$G/src/"
cp -r "$R/dev/tools" "$R/dev/sim" "$G/"; mkdir -p "$G/voice"; cp "$R"/dev/voice/*.py "$R"/dev/voice/*.json "$G/voice/"
printf '{"name":"game","private":true,"dependencies":{"three":"0.180.0"}}\n' > "$G/package.json"
python3 - "$G/src/a" <<'P'
import sys,glob,json,base64,os
for f in glob.glob(sys.argv[1]+'/*.json'):
    d=json.load(open(f,encoding='utf8'))
    if isinstance(d,dict) and 'data' in d and 'about' in d: open(f[:-5]+'.bin','wb').write(base64.b64decode(d['data']))
P
if command -v gcc >/dev/null; then gcc -O3 -march=native -ffast-math -shared -fPIC -fopenmp -o "$G/tools/libsdf.so" "$G/tools/sdf.c" -lm || echo "sdf.c was not compiled"; fi
if command -v ffmpeg >/dev/null; then for f in "$R"/dev/voice/cast/*.flac; do ffmpeg -y -v error -i "$f" "$V/cast/$(basename "$f" .flac).wav"; done; fi
echo "done: $G"
