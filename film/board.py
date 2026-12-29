"""번호판 장면: 1688 - 8934. 여덟 사람이 번호를 들고 박자에 맞춰 폴짝, 가운데 줄표는 엎드린 백구.
python3 board.py 폴더 폭 spp 시작 끝 [칸 간격]"""
import os, sys
os.environ.setdefault('TURN', '81')
from walk import *
from nums import board
WHO = [('gran', 'purple', 'hot'), ('uncle', 'jean', None), ('kid', 'yel', None), ('lady', 'mint', None), ('gramp', 'green', None), ('kid', 'blue', None), ('gran', 'orange', 'purple'), ('uncle', 'red', None)]
TOP = 2.18
def longdog(loc):
    d = empty('dg', None, loc); rbox('b', (1.62, .36, .30), 'cream', .14, 6, parent=d, loc=(-.72, 0, .16)); h = empty('h', d, (.22, -.05, .26)); rbox('hd', (.46, .44, .42), 'cream', .17, 6, parent=h); ball('sn', .12, M('white'), (1.1, .8, .8), parent=h, loc=(0, -.22, -.06)); ball('ns', .045, M('black'), (1.2, .8, .9), parent=h, loc=(0, -.315, -.02)); mouth(h, 0, -.31, -.11, .05, 0.)
    for x in (-1, 1): eye(h, x*.12, -.215, .06, .034); prism('er', [(-.09, 0), (.09, 0), (0, .18)], .05, M('cream'), parent=h, loc=(x*.15, .02, .17), rot=(90, 0, 0)); tube('pw', [(.20*x-.02 if x > 0 else -1.35, -.12, .06), (.20*x+.10 if x > 0 else -1.52, -.26, .05)], [.07, .06], M('white'), n=10, seg=5, parent=d)
    e = empty('tail', d, (-1.50, 0, .20)); tube('tl', [(0, 0, 0), (-.22, 0, .10), (-.28, 0, .32)], [.06, .06, .03], M('cream'), n=10, seg=10, parent=e); return d, h, e
def stage():
    """잔치 무대: 낡은 널빤지, 위에 눈"""
    n = 6; hh = TOP/n
    for i in range(n): box('널', (4.62+rr.uniform(-.05, .05), .10, hh-.015), 'r_wood', bevel=.012, loc=(rr.uniform(-.02, .02), 1.12, hh*(i+.5)))
    box('속', (4.5, .8, TOP-.04), 'r_wood', bevel=.01, loc=(0, 1.58, (TOP-.04)/2)); box('윗널', (4.8, 1.06, .07), 'r_wood', bevel=.012, loc=(0, 1.55, TOP-.03)); blob('무대눈', 0, 1.20, TOP-.01, 4.76, .34, .12, nx=80, ny=12, edge=.6); blob('무대눈2', 0, 1.92, TOP-.01, 4.76, .40, .20, nx=80, ny=12, seed=3., edge=.6)
    box('선반', (2.55, .46, .08), 'r_wood', bevel=.012, loc=(0, .86, 1.60)); blob('선반눈', 0, .70, 1.63, 2.5, .16, .06, nx=50, ny=8, seed=5., edge=.7)
    for i in range(26):                                      # 처마 고드름
        x = rr.uniform(-2.3, 2.3); L = rr.uniform(.05, .20); lathe('고드름', [(.018, 0), (.010, -L*.5), (.001, -L)], 'r_ice', n=8, loc=(x, 1.04, TOP-.07), cap=False)
    C = ('red', 'yel', 'green', 'blue', 'pink', 'orange')     # 색종이 깃발 줄
    P = lambda u: Vector((-3.1+6.2*u, .55, 5.05-.62*sin(pi*u))); tube('줄', [P(i/12) for i in range(13)], .012, 'r_wire', n=6, seg=48)
    for i in range(17): p = P((i+.5)/17); prism('깃발', [(-.13, 0), (.13, 0), (0, -.30)], .012, M(C[i % 6]), bevel=.004, loc=p, rot=(90, 0, 0))
def shot(sc, W, spp):
    background(); sky(sc, float(os.environ['TURN'])); stage(); F = []
    for i, c in enumerate('16888934'):
        row, k = i//4, i % 4; w, col, v = WHO[i]; x = -1.62+1.08*k; y, z = (1.45, TOP+.05) if row == 0 else (x*0-.45, ground_h(x, -.45)[0]+.02)
        r, b = folk((x, y, z), 0, col, who=w, vest=v, up=(-.10, -.10), op=.9 if c == '8' else .5, skin='skinb' if i % 3 == 1 else 'skin'); board(b, c, .10); F.append((r, z, x))
    d, h, tail = longdog((.72, .86, 1.66)); fall = snowfall(200, 9); __import__('look').rest_all(); setup2(sc, W, W*16//9, spp, float(os.environ.get('EXP', .75)))
    cam = camera(sc, (0, -10.2, 2.3), (0, 0, 2.55), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8; cd.dof.focus_distance = 10.3; q = 60/BPM/2             # 반 박에 한 글자
    WHEN = [.10, .30, .50, .69, 1.00, 1.15, 1.29, 1.44] if os.environ.get('SONG') else [i*q for i in range(8)]; RT = 4*60/BPM
    def at(t):
        n = t/q
        for i, (r, z, x) in enumerate(F):
            u = t-WHEN[i]; k = (u % RT)/q if u >= 0 else 9; hop = .42*4*k/1.15*(1-k/1.15) if 0 <= k < 1.15 else 0; land = -.05*sin(pi*(k-1.15)/.6) if 1.15 <= k < 1.75 else 0; bob = .025*abs(sin(pi*n/2+i))
            r.location = (x, r.location.y, z+hop+bob*(hop == 0)); sq = 1+.10*(hop > .05)*.6+land*2.2; r.scale = (1/sq**.5, 1/sq**.5, sq); r.rotation_euler = (0, 0, R(5*sin(pi*n/2+i*.8)))
        h.rotation_euler = (0, R(9*sin(pi*n/2)), R(6*sin(pi*n/4))); tail.rotation_euler = (0, R(16*sin(pi*n)), 0); fall(t); k2 = ss(t, 0, 4.); cam.location = (.25-.5*k2, -10.4+.7*k2, 2.25); aim(cam, (0, 0, 1.92 if os.environ.get('SONG') else 2.42)); cd.dof.focus_distance = -cam.location.y-.2
    return at
if __name__ == '__main__':
    out, W, spp, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); st = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    os.makedirs(out, exist_ok=True); sc = reset(); mats(); rmats(); at = shot(sc, W, spp); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 94; sc.render.use_persistent_data = True
    for f in range(a, b, st):
        p = f'{out}/{f:04d}.jpg'
        if os.path.exists(p): continue
        at(f/FPS); __import__('look').rest_all(); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
