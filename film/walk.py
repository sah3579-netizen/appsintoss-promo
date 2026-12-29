"""첫 장면: 화환 이장님이 눈길을 걸어온다. python3 walk.py 폴더 폭 spp 시작 끝 [칸 간격]   (15fps, 124bpm: 한 박에 한 걸음)"""
import os, sys
os.environ.setdefault('TURN', '81')
from real import *
import real
FPS, BPM = int(__import__('os').environ.get('FPS', 15)), 124
def snowfall(n=260, seed=7):
    """떨어지는 눈: 같은 공을 나눠 쓴다. 자리는 시각으로만 정해져서 어느 칸부터 그려도 이어진다"""
    q = random.Random(seed); me = ball('눈송이', .021, 'r_snow', n=8, k=5).data; bpy.data.objects.remove(bpy.data.objects['눈송이'], do_unlink=True); L = []
    for i in range(n):
        o = bpy.data.objects.new('송이', me); kit.COL.objects.link(o); s = q.uniform(.5, 1.25); o.scale = (s, s, s); L.append((o, q.uniform(-4, 4), q.uniform(-7.2, 6), q.uniform(0, 6.5), q.uniform(.55, 1.0), q.uniform(0, 6.28), q.uniform(.12, .35)))
    def at(t):
        for o, x, y, z, v, p, a in L: o.location = (x+a*sin(t*1.3+p), y+a*.5*cos(t*1.1+p), (z-v*t) % 6.5)
    return at
class Chief:
    """걷는 이장님. 몸은 한 번만 만들고, 다리와 장화, 기울기만 칸마다 바꾼다"""
    def __init__(self, op=.35, arm=(.55, .1), mic=False):
        self.r, self.b, self.t = chief((0, 0, 0), 0, op, arm=arm, mic=mic); self.legs = []
        gone = [o for o in self.r.children if o.name.split('.')[0] in ('leg', 'boot')]; gone += [c for o in gone for c in o.children_recursive]
        for o in gone: bpy.data.objects.remove(o, do_unlink=True)
        self.boot = {}
        for s in (-1, 1):
            g = empty('boot', self.r); lathe('bo', [(.135, .06), (.15, .10), (.145, .34), (.16, .36), (.16, .40)], M('red'), n=26, parent=g, cap=True); ball('toe', .17, M('red'), (.92, 1.45, .62), parent=g, loc=(0, -.10, .10)); rbox('sole', (.30, .48, .05), 'cream', .02, 2, parent=g, loc=(0, -.09, .02)); self.boot[s] = g
        # 팔은 어깨에서 흔든다
        self.sh = {}
        for s in (-1, 1):
            e = empty('어깨', self.b, (s*.92, -.22, 1.62)); self.sh[s] = e
        for o in list(self.b.children):
            n = o.name.split('.')[0]
            if n in ('arm', 'hand', 'cuff'):
                x = o.location.x if n != 'arm' else sum(v.co.x for v in o.data.vertices)/len(o.data.vertices); e = self.sh[-1 if x < 0 else 1]; m = Matrix.Translation(-e.location); o.parent = e; o.matrix_parent_inverse = m
    def pose(self, y, ph, x=0., rot=0., amp=1.):
        """ph: 걸음(한 걸음 = 1). 발이 땅에 있는 동안은 미끄러지지 않는다"""
        for o in self.legs: bpy.data.objects.remove(o, do_unlink=True)
        self.legs = []; bob = .055*abs(sin(pi*ph))*amp; sway = sin(pi*ph)*amp; self.r.location = (x, y, ground_h(x, y)[0]+.015); self.r.rotation_euler = (0, 0, R(rot))
        self.b.location = (-.045*sway, 0, .62+bob); self.b.rotation_euler = Euler((R(1.5*sin(2*pi*ph)), R(4.2*sway), R(3.*cos(pi*ph)))); sq = 1+.016*sin(2*pi*ph+.6); self.b.scale = (1/sq**.5, 1/sq**.5, sq)
        self.t.rotation_euler = Euler((R(1.8*sin(2*pi*ph-.9)), R(-2.6*sin(pi*ph-.5)*amp), 0))
        for s in (-1, 1): self.sh[s].rotation_euler = Euler((R(s*30*cos(pi*ph)*amp), R(s*(-6+5*sin(2*pi*ph))), 0))
        S = .46*amp
        for s in (-1, 1):
            p = (ph + (0 if s > 0 else 1)) % 2                       # 0~1 디딤, 1~2 내딛음
            if p < 1: fy, fz, ang = -S*(.5-p), 0., 0.                 # 몸이 앞(-y)으로 가니 디딘 발은 뒤로 밀린다
            else: k = p-1; e = k*k*(3-2*k); fy, fz, ang = S*(.5-e), .17*sin(pi*k), -24*sin(pi*min(1, k*1.25))+(14*max(0, (k-.6)/.4))
            fy = -fy if p < 1 else fy; g = self.boot[s]; g.location = (s*.30, (S*(p-.5) if p < 1 else S*(.5-e)), fz); g.rotation_euler = Euler((R(-ang), 0, R(s*7)))
            hip = Vector((s*.30-.045*sway, 0, .66+bob)); foot = Vector((s*.30, g.location.y, .30+fz)); kn = (hip+foot)/2+Vector((s*.03, -.07-(.12*sin(pi*(p-1)) if p > 1 else 0), .02)); o = tube('leg', [hip, kn, foot], .075, M('wood'), n=12, seg=8, parent=self.r); self.legs.append(o)
def shot(sc, W, spp):
    background(); sky(sc, float(os.environ['TURN'])); c = Chief(op=.0, arm=(.30, .30)); d = dog((1.15, 0, 0), 0, .95, op=.5); __import__('actors').scarf(d, (0, -.16, .50)); fall = snowfall(); __import__('look').rest_all()
    setup2(sc, W, W*16//9, spp, float(os.environ.get('EXP', .75))); cam = camera(sc, (0, -7.6, .95), (0, 0, 1.75), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.2
    spb = 60/BPM
    def at(t):
        ph = t/spb; v = .46/spb; y = 4.9-v*t; c.pose(y, ph); k = 2*pi*ph; run_ = 1.15*max(0, t-.9)**1.25; d.location = (1.34+.10*t+.05*sin(k/2), y-.75-run_, ground_h(1.34, y-.75-run_)[0]+.02+.12*abs(sin(k/2))); d.rotation_euler = (R(7*sin(k)), 0, R(6*sin(k/2)))
        fall(t); k2 = ss(t, 0, 4.); cam.location = (-.62+.30*k2, -7.7+2.35*k2, .80+.10*k2); aim(cam, (.04, y*.35, 1.62+.10*k2)); cd.dof.focus_distance = (Vector((0, y-.5, 1.7))-cam.location).length
    return at
if __name__ == '__main__':
    out, W, spp, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); st = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    os.makedirs(out, exist_ok=True); sc = reset(); mats(); rmats(); at = shot(sc, W, spp); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 94; sc.render.use_persistent_data = True
    for f in range(a, b, st): 
        p = f'{out}/{f:04d}.jpg'
        if os.path.exists(p): continue
        at(f/FPS); __import__('look').rest_all(); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
