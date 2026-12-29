"""클레이 도구 모음 — 재질·모양·팔다리·얼굴 조각. 모두 코드로 빚는다."""
import bpy, math, random
from math import sin, cos, pi, radians as R, sqrt
from mathutils import Vector, Euler, Matrix, Quaternion

COL = None
MATS = {}
BOIL = []            # 프레임마다 살짝 바뀌는 손자국(점토 애니메이션 느낌)
def reset():
    global COL
    bpy.ops.wm.read_factory_settings(use_empty=True)
    COL = bpy.context.scene.collection; MATS.clear(); BOIL.clear()
    return bpy.context.scene

# ── 셈
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ss(t, a, b):
    x = clamp((t - a) / (b - a)) if b != a else float(t >= a); return x*x*(3-2*x)
def lin(t, a, b): return clamp((t - a) / (b - a))
def mix(a, b, k): return a + (b - a)*k
def vmix(a, b, k): return tuple(mix(x, y, k) for x, y in zip(a, b))
def back(t, a, b, s=1.7):           # 살짝 넘쳤다 돌아오는 움직임
    x = clamp((t - a)/(b - a)) - 1; return x*x*((s+1)*x + s) + 1
def bounce(t, a, b):
    x = clamp((t-a)/(b-a))
    if x < .55: return (x/.55)**2
    y = (x-.55)/.45; return 1 - .16*sin(pi*min(1, y*1.6))*(1-y)
def keys(t, ks, ease=True):
    """[(시각, 값…)] 사이를 잇는다. 값은 숫자나 묶음."""
    if t <= ks[0][0]: r = ks[0][1:]
    elif t >= ks[-1][0]: r = ks[-1][1:]
    else:
        for a, b in zip(ks, ks[1:]):
            if t <= b[0]:
                k = ss(t, a[0], b[0]) if ease else lin(t, a[0], b[0])
                r = tuple(vmix(x, y, k) if isinstance(x, (tuple, list)) else mix(x, y, k) for x, y in zip(a[1:], b[1:])); break
    return r if len(r) > 1 else r[0]
def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple((x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c) + (1,)

# ── 재질
import os
STYLE = os.environ.get('STYLE', 'clay')                     # clay 점토 / 3d 매끈한 3D
def clay(name, color, rough=.62, var=.10, dent=.35, print_=.25, scale=3.2, metal=0., emit=0., ecol=None, coat=0., spec=.35):
    """점토: 얼룩(var) + 손으로 눌린 자국(dent) + 지문 결(print_)"""
    if name in MATS: return MATS[name]
    if STYLE == '3d': import look; return look.film(name, color, rough, metal, emit, ecol, coat, spec, hexc, MATS)
    m = bpy.data.materials.new(name); MATS[name] = m; m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); c = hexc(color)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Specular IOR Level'].default_value = spec
    if emit or ecol:
        b.inputs['Emission Color'].default_value = hexc(ecol or color); b.inputs['Emission Strength'].default_value = emit
    if var or dent or print_:
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); BOIL.append(mp)
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 2.; L.new(mp.outputs[0], n.inputs['Vector'])
        if var:
            cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
            e[0].position = .32; e[1].position = .68
            e[0].color = tuple(x*(1-var*1.5) for x in c[:3]) + (1,); e[1].color = tuple(min(1, x*(1+var)) for x in c[:3]) + (1,)
            L.new(n.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Base Color'])
        last = None
        if dent:
            bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = dent; bp.inputs['Distance'].default_value = .06; L.new(n.outputs[0], bp.inputs['Height']); last = bp
        if print_:
            w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = scale*5.5; w.inputs['Distortion'].default_value = 5.; w.inputs['Detail'].default_value = 0.; L.new(mp.outputs[0], w.inputs['Vector'])
            b2 = N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = print_; b2.inputs['Distance'].default_value = .008; L.new(w.outputs[1], b2.inputs['Height'])
            if last: L.new(last.outputs[0], b2.inputs['Normal'])
            last = b2
        if last: L.new(last.outputs[0], b.inputs['Normal'])
    m.cycles.emission_sampling = 'NONE' if emit and emit < 20 else 'AUTO'
    return m
def bsdf(name): return next(n for n in MATS[name].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def emit(name, v, col=None):
    b = bsdf(name); b.inputs['Emission Strength'].default_value = v
    if col: b.inputs['Emission Color'].default_value = hexc(col) if isinstance(col, str) else col
def boil(k):
    """k번째 그림: 자국 위치를 조금 옮긴다(4가지를 돌려 씀)"""
    if STYLE == '3d': import fur; fur.refresh(); return
    q = k % 4
    for i, mp in enumerate(BOIL): mp.inputs['Location'].default_value = (.045*q, .03*((q*2+i) % 4), .02*q)
def image_mat(name, path, rough=.6, emit_=0., alpha=False):
    m = bpy.data.materials.new(name); MATS[name] = m; m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .25
    if emit_: nt.links.new(tx.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit_; m.cycles.emission_sampling = 'NONE'
    return m

# ── 물체
def link(ob, m=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=True, bevel=0., seg=2, sub=0, scale=None):
    COL.objects.link(ob)
    if m is not None and ob.data is not None: ob.data.materials.append(MATS[m] if isinstance(m, str) else m)
    ob.location = loc; ob.rotation_euler = Euler([R(a) for a in rot])
    if scale is not None: ob.scale = scale if isinstance(scale, (tuple, list)) else (scale,)*3
    if parent is not None: ob.parent = parent
    if bevel:
        md = ob.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'; md.angle_limit = R(35)
    if sub: md = ob.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = sub
    if smooth and ob.type == 'MESH':
        ob.data.shade_smooth()
        if not sub: ob.data.set_sharp_from_angle(angle=R(42))
    return ob
def mesh(name, v, f):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.validate(); me.update(); return bpy.data.objects.new(name, me)
def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    e = bpy.data.objects.new(name, None); COL.objects.link(e); e.location = loc; e.rotation_euler = Euler([R(a) for a in rot]); e.parent = parent
    if scale is not None: e.scale = scale if isinstance(scale, (tuple, list)) else (scale,)*3
    return e
_rng = random.Random(3)
def wob(p, amt, seed):
    """손으로 빚은 듯 조금 찌그러뜨리기"""
    x, y, z = p; s = seed
    return (x + amt*sin(3.1*y + 2.3*z + s), y + amt*sin(2.7*z + 3.3*x + s*1.7), z + amt*sin(2.9*x + 2.1*y + s*2.3))
def ball(name, r, m, sc=(1, 1, 1), n=28, k=16, wobble=.02, seed=None, **kw):
    if STYLE == '3d': wobble = 0; n = max(n, 26) if n >= 14 else n; k = max(k, 16) if k >= 9 else k
    seed = _rng.random()*9 if seed is None else seed; v = []; f = []
    v.append((0, 0, -r))
    for j in range(1, k):
        a = pi*j/k
        for i in range(n):
            b = 2*pi*i/n; v.append((r*sin(a)*cos(b), r*sin(a)*sin(b), -r*cos(a)))
    v.append((0, 0, r)); top = len(v)-1
    for i in range(n):
        f.append((0, 1+(i+1) % n, 1+i)); f.append((top, top-n+i, top-n+(i+1) % n))
    for j in range(k-2):
        for i in range(n): a0 = 1+j*n; f.append((a0+i, a0+(i+1) % n, a0+n+(i+1) % n, a0+n+i))
    if wobble: v = [tuple(r*q for q in wob(tuple(c/r for c in p), wobble, seed)) for p in v]
    v = [(p[0]*sc[0], p[1]*sc[1], p[2]*sc[2]) for p in v]
    return link(mesh(name, v, f), m, **kw)
def lathe(name, prof, m, n=40, flute=0, famp=0., wobble=0., cap=True, **kw):
    """prof (반지름, 높이) 를 z축으로 돌린다. flute 는 기둥 홈 수"""
    v = []; f = []; wobble = 0 if STYLE == '3d' else wobble
    for r, z in prof:
        for i in range(n):
            a = 2*pi*i/n; rr = r*(1 - famp*abs(cos(flute*a/2)) if flute else 1); p = (rr*cos(a), rr*sin(a), z)
            v.append(wob(p, wobble, 1.3) if wobble else p)
    for j in range(len(prof)-1):
        for i in range(n): f.append((j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i))
    if cap: f.append(tuple(range(n))[::-1]); f.append(tuple((len(prof)-1)*n+i for i in range(n)))
    return link(mesh(name, v, f), m, **kw)
def cyl(name, r, h, m, n=28, bevel=.02, **kw): return lathe(name, [(r, -h/2), (r, h/2)], m, n, bevel=bevel, **kw)
def box(name, size, m, bevel=.03, taper=1., **kw):
    x, y, z = (s/2 for s in size)
    v = [(a*(taper if c > 0 else 1), b*(taper if c > 0 else 1), c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return link(mesh(name, v, f), m, bevel=bevel, seg=kw.pop('seg', 3), **kw)
def prism(name, pts, h, m, bevel=.02, **kw):
    n = len(pts); v = [(x, y, -h/2) for x, y in pts] + [(x, y, h/2) for x, y in pts]
    f = [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    return link(mesh(name, v, f), m, bevel=bevel, **kw)
def gear(name, r, teeth, h, m, **kw):
    p = []
    for i in range(teeth):
        a = 2*pi*i/teeth; d = 2*pi/teeth
        for q, rr in ((-.32, r*.82), (-.2, r), (.2, r), (.32, r*.82)): p.append((rr*cos(a+q*d), rr*sin(a+q*d)))
    return prism(name, p, h, m, bevel=.015, **kw)
def torus(name, R0, r, m, n=40, k=10, arc=(0, 360), sc=(1, 1, 1), **kw):
    full = abs(arc[1]-arc[0]) >= 360; nn = n if full else n+1
    v = [((R0+r*cos(b))*cos(a)*sc[0], (R0+r*cos(b))*sin(a)*sc[1], r*sin(b)*sc[2]) for a in (R(arc[0] + (arc[1]-arc[0])*i/n) for i in range(nn)) for b in (2*pi*j/k for j in range(k))]
    f = [(i*k+j, ((i+1) % nn)*k+j, ((i+1) % nn)*k+(j+1) % k, i*k+(j+1) % k) for i in range(n) for j in range(k)]
    if not full: f += [tuple(range(k)), tuple((nn-1)*k+j for j in range(k))[::-1]]
    return link(mesh(name, v, f), m, **kw)

class Noodle:
    """구부러지는 점토 줄기(팔·다리·꼬리·끈). set(점들, 굵기들)로 매 그림 모양을 바꾼다."""
    def __init__(s, name, m, npt=3, n=14, seg=10, parent=None):
        s.n, s.seg = n, seg; rings = seg+1
        v = [(0, 0, i*.01) for i in range(rings) for _ in range(n)] + [(0, 0, 0), (0, 0, 0)]
        f = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(seg) for i in range(n)]
        a, b = rings*n, rings*n+1
        f += [(a, (i+1) % n, i) for i in range(n)] + [(b, seg*n+i, seg*n+(i+1) % n) for i in range(n)]
        me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.update(); s.ob = link(bpy.data.objects.new(name, me), m, parent=parent)
    def set(s, pts, rad):
        P = [Vector(p) for p in pts]; seg, n = s.seg, s.n; q = []
        ext = [P[0]*2-P[1]] + P + [P[-1]*2-P[-2]]
        def cr(u):
            u = min(u, len(P)-1-1e-6); i = int(u); t = u-i; a, b, c, d = ext[i:i+4]
            return .5*((2*b) + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t*t*t)
        C = [cr((len(P)-1)*j/seg) for j in range(seg+1)]
        up = Vector((0, 0, 1)); co = []; prev = None
        for j in range(seg+1):
            d = (C[min(seg, j+1)] - C[max(0, j-1)]); d = d.normalized() if d.length > 1e-6 else Vector((0, 0, 1))
            if prev is None:
                x = d.cross(up); x = x if x.length > .05 else d.cross(Vector((1, 0, 0))); x.normalize()
            else: x = (prev - d*prev.dot(d)); x = x.normalized() if x.length > 1e-6 else d.orthogonal().normalized()
            prev = x; y = d.cross(x); u = (len(rad)-1)*j/seg; i = min(int(u), len(rad)-2) if len(rad) > 1 else 0
            r = rad[0] if len(rad) == 1 else mix(rad[i], rad[i+1], u-i)
            for k in range(n): a = 2*pi*k/n; co.append(C[j] + (x*cos(a) + y*sin(a))*r)
        co += [C[0], C[-1]]
        s.ob.data.vertices.foreach_set('co', [c for p in co for c in p]); s.ob.data.update()
def tube(name, pts, rad, m, n=12, seg=None, parent=None, **kw):
    nd = Noodle(name, m, n=n, seg=seg or max(6, 4*(len(pts)-1)), parent=parent); nd.set(pts, rad if isinstance(rad, (list, tuple)) else [rad]); o = nd.ob
    if kw.get('loc'): o.location = kw['loc']
    if kw.get('rot'): o.rotation_euler = Euler([R(a) for a in kw['rot']])
    return o

def ik(S, T, l1, l2, pole):
    """두 마디 관절. 어깨 S, 손 T, 팔꿈치 쪽 방향 pole → 팔꿈치 자리와 (닿을 수 있게 줄인) 손 자리"""
    S, T, pole = Vector(S), Vector(T), Vector(pole); d = T-S; L = d.length; mx = (l1+l2)*.995
    if L > mx:                                   # 점토라서 조금은 늘어난다(최대 1.45배)
        k = min(1.45, L/mx); l1, l2, mx = l1*k, l2*k, mx*k; T = S + d*(min(L, mx)/L); d = T-S; L = min(L, mx)
    L = max(L, abs(l1-l2)*1.02+1e-4); u = d.normalized(); a = (l1*l1 - l2*l2 + L*L)/(2*L); h = sqrt(max(0, l1*l1-a*a))
    p = pole - u*pole.dot(u); p = p.normalized() if p.length > 1e-5 else u.orthogonal().normalized()
    return S + u*a + p*h, T

# ── 얼굴 조각: 타원체 겉면에 붙는 그림
class Face:
    """타원체(중심 c, 반지름 r) 겉면. (가로각, 세로각) 도 단위로 자리를 정한다. 앞 = -Y"""
    def __init__(s, c, r, parent): s.c, s.r, s.parent = Vector(c), Vector(r), parent
    def at(s, u, v, off=0.):
        u, v = R(u), R(v); n = Vector((sin(u)*cos(v), -cos(u)*cos(v), sin(v))); p = Vector((n.x*s.r.x, n.y*s.r.y, n.z*s.r.z))
        q = Vector((n.x/s.r.x, n.y/s.r.y, n.z/s.r.z)).normalized(); return s.c + p + q*off
    def patch(s, name, pts, m, off=.012, thick=.02, rings=4, dome=0., center=None):
        """평면 도형 pts(도 단위)를 겉면에 붙인 조각"""
        cx, cy = center or (sum(p[0] for p in pts)/len(pts), sum(p[1] for p in pts)/len(pts)); n = len(pts); v = [s.at(cx, cy, off+thick+dome)]; f = []
        for j in range(1, rings+1):
            k = j/rings
            for x, y in pts: v.append(s.at(cx+(x-cx)*k, cy+(y-cy)*k, off + thick*sqrt(max(0, 1-(k*.96)**6)) + dome*(1-k*k)))
        for x, y in pts: v.append(s.at(x, y, off-thick-.03))
        for i in range(n): f.append((0, 1+i, 1+(i+1) % n))
        for j in range(rings):
            for i in range(n): a = 1+j*n; f.append((a+i, a+n+i, a+n+(i+1) % n, a+(i+1) % n))
        o = link(mesh(name, v, f), m, parent=s.parent); o.data.set_sharp_from_angle(angle=R(80))
        if m == 'blush' and STYLE == '3d': q = o.data.attributes.new('edge', 'FLOAT', 'POINT'); q.data.foreach_set('value', [0.] + [j/rings for j in range(1, rings+1) for _ in range(n)] + [1.]*n)
        return o
    def stroke(s, name, pts, rad, m, off=.005, n=10, seg=None):
        P = [s.at(u, v, off) for u, v in pts]; return tube(name, P, rad, m, n=n, seg=seg or 5*(len(pts)-1), parent=s.parent)

def show(ob, on):
    ob.hide_render = not on; ob.hide_viewport = not on
    for c in ob.children_recursive: c.hide_render = not on; c.hide_viewport = not on
def light(name, kind, power, color, size, loc=(0, 0, 0), tgt=None, parent=None, spread=None):
    l = bpy.data.lights.new(name, kind); l.energy = power; l.color = hexc(color)[:3]
    if kind == 'AREA': l.size = size; l.shape = 'DISK'
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    if spread and kind == 'AREA': l.spread = R(spread)
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.location = loc; o.parent = parent
    if tgt is not None: aim(o, tgt)
    return o
def aim(o, tgt): o.rotation_euler = (Vector(tgt) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
