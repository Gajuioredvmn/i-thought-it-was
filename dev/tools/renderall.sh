for r in wood tile; do python3 rooms.py $r 1120 1600 36 /tmp/room_$r.exr 2.2 2>&1 | grep -E "render [0-9]|rror"; done
echo ALLDONE
