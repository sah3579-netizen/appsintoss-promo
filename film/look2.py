"""python3 look2.py 장면 폴더 폭 spp 초 초 초 …  : 고른 때만 그려 본다"""
import sys, os
os.environ.setdefault('PH', '/home/claude/ph_dl/x/ph'); os.environ.setdefault('FPS', '24')
import final as F
from final import *
s, out, W, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(out, exist_ok=True)
sc = reset(); mats(); rmats(); at = F.SHOTS[s](sc, W, spp); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.render.use_persistent_data = True
for x in sys.argv[5:]: at(float(x)); __import__('look').rest_all(); sc.render.filepath = f'{out}/{s}_{float(x):05.2f}.jpg'; bpy.ops.render.render(write_still=True)
