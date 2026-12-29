"""움직이는 배우들. 몸은 한 번만 빚고, 입·팔·다리처럼 모양이 바뀌는 조각만 칸마다 다시 만든다."""
from walk import *
def rm(o):
    for c in list(o.children_recursive): bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.objects.remove(o, do_unlink=True)
def scarf(parent, loc, r=.27, m='red', s=1.):
    """백구 목도리: 눈밭에서도 백구가 보이게"""
    e = empty('scarf', parent, loc, (18, 0, 0), s); torus('sf', r, .062, M(m), n=30, k=10, parent=e, loc=(0, 0, 0), sc=(1, .9, 1)); prism('st', [(-.07, 0), (.07, 0), (.09, -.26), (-.05, -.28)], .04, M(m), parent=e, loc=(.13, -r*.86, -.02), rot=(90, 0, 12)); return e
class Boss(Chief):
    """이장님. pose(걸음)는 Chief 그대로, stand(...)는 제자리에서 말하고 춤출 때"""
    def __init__(self, mic=True, op=.6, arm=(.3, .3)):
        super().__init__(op=op, arm=arm, mic=mic); self.m = next(o for o in self.t.children if o.name.split('.')[0] == 'mouth'); self.eyes = [o for o in self.t.children if o.name.split('.')[0] == 'eye']; self.brows = [o for o in self.t.children if o.name.split('.')[0] == 'brow']; self.op = op; self.arms = []; self.mic = mic
    def say(self, op, blink=0., brow=0.):
        rm(self.m); self.m = mouth(self.t, 0, -.60, -.20, .10+.03*op, op)
        for e in self.eyes: e.scale = (1, 1, max(.08, 1-blink))
        for o in self.brows: o.location = (0, 0, .05*brow)
    def stand(self, x, y, z=None, rot=0., bob=0., tilt=0., lean=0., sq=1., twist=0., up=None, feet=0.):
        """up: 두 팔을 드는 정도(왼, 오른). None이면 원래 팔을 어깨에서만 돌린다"""
        for o in self.legs: bpy.data.objects.remove(o, do_unlink=True)
        self.legs = []; z = ground_h(x, y)[0]+.015 if z is None else z; self.r.location = (x, y, z); self.r.rotation_euler = (0, 0, R(rot)); self.b.location = (0, 0, .62+bob); self.b.rotation_euler = Euler((R(lean), R(tilt), R(twist))); self.b.scale = (1/sq**.5, 1/sq**.5, sq); self.t.rotation_euler = Euler((R(lean*.4), R(tilt*.5), R(twist*.4)))
        for s in (-1, 1):
            l = max(0, feet*s); g = self.boot[s]; g.location = (s*.32, 0, .16*l); g.rotation_euler = Euler((R(-10*l), 0, R(s*8))); hip = Vector((s*.30, 0, .66+bob)); foot = Vector((s*.32, 0, .30+.16*l)); self.legs.append(tube('leg', [hip, (hip+foot)/2+Vector((s*(.03+.05*l), -.05, 0)), foot], .075, M('wood'), n=12, seg=8, parent=self.r))
        if up is not None:
            if not self.arms:
                for s in (-1, 1):
                    if self.mic and s > 0: continue
                    for o in list(self.sh[s].children): rm(o)
            for o in self.arms: bpy.data.objects.remove(o, do_unlink=True)
            self.arms = []
            for s, u in ((-1, up[0]), (1, up[1])):
                if self.mic and s > 0: continue
                a = Vector((0, 0, 0)); T = Vector((s*(.32+.24*u), -.20, -.52+1.55*u)); k = (a+T)/2+Vector((s*.20, -.05, -.16+.10*u)); d = (k-T).normalized(); self.arms.append(tube('arm', [a, k, T], [.075, .07, .065], M('leaf'), n=12, seg=14, parent=self.sh[s])); self.arms.append(ball('hand', .155, M('white'), (1, .85, 1), parent=self.sh[s], loc=T)); self.arms.append(torus('cuff', .085, .035, M('red'), n=20, k=8, parent=self.sh[s], loc=T+d*.14, rot=tuple(math.degrees(q) for q in d.to_track_quat('Z', 'Y').to_euler())))
class Folk:
    """마을 사람. pose로 팔(-.1 내림 ~ 1 만세), 입, 눈, 고개를 바꾼다"""
    def __init__(self, x, y, c, who, vest=None, skin='skin', s=1., rot=0, z=None):
        self.x, self.y, self.z = x, y, z; self.c, self.skin, self.rot, self.s = c, skin, rot, s; self.r, self.b = folk((x, y, 0), rot, c, skin, who=who, vest=vest, op=.5, up=(0, 0), s=s)
        k = lambda n: [o for o in self.b.children if o.name.split('.')[0] == n]
        for o in k('ar')+k('hn'): bpy.data.objects.remove(o, do_unlink=True)
        self.m = k('mouth')[0]; self.eyes = k('eye'); self.arm = []; self.hand = {}; self.hats = [o for o in self.b.children if o.name.split('.')[0] in ('bn', 'bb', 'pp', 'gc', 'gp')]; self.hat0 = [o.location.copy() for o in self.hats]
        # 머리만 숙일 수 있게 목을 만든다
        self.neck = empty('neck', self.b, (0, 0, .60)); keep = ('bd', 'vs', 'ar', 'hn', 'ft', 'i', 'tw', 'neck')
        for o in list(self.b.children):
            if o.name.split('.')[0] in keep: continue
            o.parent = self.neck; o.matrix_parent_inverse = Matrix.Translation((0, 0, -.60))
    def pose(self, up=(0, 0), op=.5, hop=0., rot=None, tilt=0., nod=0., sq=1., blink=0., look=(0, 0), hat=0., fwd=(0, 0), dx=0., dy=0.):
        for o in self.arm: bpy.data.objects.remove(o, do_unlink=True)
        self.arm = []; x, y = self.x+dx, self.y+dy; z = (ground_h(x, y)[0]+.02 if self.z is None else self.z)+hop; self.r.location = (x, y, z); self.r.rotation_euler = (0, R(tilt), R(self.rot if rot is None else rot)); self.r.scale = (self.s/sq**.5, self.s/sq**.5, self.s*sq); self.neck.rotation_euler = Euler((R(nod), 0, R(look[0])))
        for i, s in enumerate((-1, 1)):
            u = up[i]; a = Vector((s*.41, -.04, .56)); T = Vector((s*(.60+.02*u)*(1-.55*fwd[i]), -.14-.42*fwd[i], .22+1.05*u)); self.arm.append(tube('ar', [a, (a+T)/2+Vector((s*.07, -.03, 0)), T], .085, M(self.c), n=12, seg=10, parent=self.b)); h = ball('hn', .115, M(self.skin), parent=self.b, loc=T); self.arm.append(h); self.hand[s] = T
        rm(self.m); self.m = mouth(self.neck, 0, -.318, .245, .085, op)
        for e in self.eyes: e.scale = (1, 1, max(.08, 1-blink))
        for o, p in zip(self.hats, self.hat0): o.location = p+Vector((0, -.55*hat*0, .34*hat))
def screen_mat(name, draw):
    """휴대폰 화면 그림. draw(그림판, 폭, 높이)"""
    from PIL import Image, ImageDraw
    p = f'/tmp/scr_{name}.png'; im = Image.new('RGB', (360, 640), '#ffffff'); draw(im, ImageDraw.Draw(im)); im.save(p); return image_mat('scr_'+name, p, rough=.55)
def phone(parent, loc, rot, mat, s=1.):
    e = empty('phone', parent, loc, rot, s); rbox('pb', (.36, .05, .64), 'black', .045, 4, parent=e); v = [(-.155, -.0265, -.29), (.155, -.0265, -.29), (.155, -.0265, .29), (-.155, -.0265, .29)]; me = bpy.data.meshes.new('scr'); me.from_pydata(v, [], [(0, 1, 2, 3)]); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.update(); link(bpy.data.objects.new('scr', me), mat, parent=e, smooth=False); return e
def beat(t): return t*BPM/60
def run(shot, argv):
    out, W, spp, a, b = argv[1], int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]); st = int(argv[6]) if len(argv) > 6 else 1
    os.makedirs(out, exist_ok=True); sc = reset(); mats(); rmats(); at = shot(sc, W, spp); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 94; sc.render.use_persistent_data = True
    for f in range(a, b, st):
        p = f'{out}/{f:04d}.jpg'
        if os.path.exists(p): continue
        at(f/FPS); __import__('look').rest_all(); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
