"""진짜 같은 눈 마을 + 장난감 사람들. 사람과 이장님은 vill.py 그대로, 배경만 무료 3D 자료(폴리헤이븐, CC0)와 코드로 다시 짓는다."""
import os, sys, random, math, glob
os.environ['STYLE'] = '3d'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, kit, vill
from kit import *
from vill import *
from mathutils import noise as nz
from math import sin, cos, pi
PH = os.environ.get('PH', '/home/claude/ph_dl/x/ph')
rr = random.Random(4)

def N3(x, y, z=0.): return nz.noise(Vector((x, y, z)))
# ── 재질
def tex(name, folder, scale=1., bump=.35, tint=(1, 1, 1), rough=None, sat=1., val=1., snow=0.):
    """사진 재질을 상자 모양으로 입힌다. snow: 위를 보는 면에 눈이 앉는 정도"""
    m = bpy.data.materials.new(name); MATS[name] = m; m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    d = [f for f in glob.glob(f'{PH}/textures/{folder}/*') if 'diff' in f][0]; ro = [f for f in glob.glob(f'{PH}/textures/{folder}/*') if 'rough' in f][0]
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,)*3; L.new(tc.outputs['Object'], mp.inputs[0])
    def im(p, c):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True); t.projection = 'BOX'; t.projection_blend = .25; t.image.colorspace_settings.name = c; L.new(mp.outputs[0], t.inputs[0]); return t
    td, tr = im(d, 'sRGB'), im(ro, 'Non-Color'); hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val; L.new(td.outputs[0], hs.inputs['Color'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.; L.new(hs.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); out = mx.outputs[2]
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02; bw = N.new('ShaderNodeRGBToBW'); L.new(td.outputs[0], bw.inputs[0]); L.new(bw.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    if rough is None: L.new(tr.outputs[0], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough
    if snow:
        g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'], s.inputs[0]); ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 5.; L.new(tc.outputs['Object'], ns.inputs['Vector'])
        a = N.new('ShaderNodeMath'); a.operation = 'ADD'; L.new(s.outputs[2], a.inputs[0]); L.new(ns.outputs[0], a.inputs[1]); rp = N.new('ShaderNodeMapRange'); rp.inputs['From Min'].default_value = 1.15-snow*.5; rp.inputs['From Max'].default_value = 1.30-snow*.5; L.new(a.outputs[0], rp.inputs[0])
        m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; L.new(rp.outputs[0], m2.inputs['Factor']); L.new(out, m2.inputs[6]); m2.inputs[7].default_value = (.86, .89, .94, 1); out = m2.outputs[2]
    L.new(out, b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value = .3; return m
def snow_mat(name='r_snow', path=False):
    """눈: 고운 알갱이 요철 + 살짝 반짝임. path 이면 밟힌 길이 섞인다"""
    m = bpy.data.materials.new(name); MATS[name] = m; m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); tc = N.new('ShaderNodeTexCoord')
    b.inputs['Base Color'].default_value = (.83, .87, .94, 1); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .35; b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.06, .08, .10); b.inputs['Subsurface Scale'].default_value = .5
    last = None
    for sc, st, di in ((1.6, .45, .10), (9., .35, .03), (70., .5, .006)):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 3.; L.new(tc.outputs['Object'], n.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = st; bp.inputs['Distance'].default_value = di; L.new(n.outputs[0], bp.inputs['Height'])
        if last: L.new(last.outputs[0], bp.inputs['Normal'])
        last = bp
    L.new(last.outputs[0], b.inputs['Normal'])
    if path:
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'way'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.27,)*3; mp.inputs['Rotation'].default_value = (0, 0, .6); L.new(tc.outputs['Object'], mp.inputs[0])
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(glob.glob(f'{PH}/textures/snow_03/*diff*')[0], check_existing=True); L.new(mp.outputs[0], t.inputs[0]); ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.1; ns.inputs['Detail'].default_value = 5.; L.new(tc.outputs['Object'], ns.inputs['Vector'])
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; L.new(a.outputs['Fac'], mu.inputs[0]); mu.inputs[1].default_value = 1.1; mu.inputs[2].default_value = -.55; ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(mu.outputs[0], ad.inputs[0]); L.new(ns.outputs[0], ad.inputs[1])
        rp = N.new('ShaderNodeMapRange'); rp.inputs['From Min'].default_value = .74; rp.inputs['From Max'].default_value = 1.22; L.new(ad.outputs[0], rp.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(rp.outputs[0], mx.inputs['Factor']); mx.inputs[6].default_value = (.83, .87, .94, 1)
        lt = N.new('ShaderNodeMix'); lt.data_type = 'RGBA'; lt.inputs['Factor'].default_value = .42; L.new(t.outputs[0], lt.inputs[6]); lt.inputs[7].default_value = (.80, .83, .90, 1); L.new(lt.outputs[2], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color'])      # 밟힌 자리가 너무 누렇지 않게
    return m
def plain(name, col, rough=.6, metal=0., noise_=.12, sc=3., coat=0., bump=.15):
    m = bpy.data.materials.new(name); MATS[name] = m; m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); c = hexc(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 6.; n.inputs['Roughness'].default_value = .65; L.new(tc.outputs['Object'], n.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .30; e[1].position = .66
    e[0].color = tuple(x*(1-noise_*2.2) for x in c[:3])+(1,); e[1].color = tuple(min(1, x*(1+noise_)) for x in c[:3])+(1,); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02; L.new(n.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m
def ice():
    m = bpy.data.materials.new('r_ice'); MATS['r_ice'] = m; m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.9, .96, 1, 1); b.inputs['Roughness'].default_value = .08; b.inputs['Transmission Weight'].default_value = .85; b.inputs['IOR'].default_value = 1.31; return m

# ── 받아 둔 물건
KEEP = {}
def asset(name, parts=None):
    """폴리헤이븐 물건을 한 번만 읽고 모양을 나눠 쓴다"""
    if name not in KEEP:
        f = glob.glob(f'{PH}/models/{name}/*.blend')[0]
        with bpy.data.libraries.load(f, link=False) as (a, b): b.objects = list(a.objects)
        KEEP[name] = {o.name.split('.')[0]: o for o in b.objects if o and o.type == 'MESH'}
    return KEEP[name]
def place(name, part=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.):
    A = asset(name); src = A[part] if part else next(iter(A.values())); o = bpy.data.objects.new(name, src.data); kit.COL.objects.link(o); o.location = loc; o.rotation_euler = Euler([R(a) for a in rot]); o.scale = (s,)*3; return o

# ── 땅
def ground_h(x, y):
    w = 1.55 + max(0, -y)*.03; e = clamp((abs(x)-w)/.55); k = e*e*(3-2*e)
    h = .10*N3(x*.35, y*.35) + .05*N3(x*1.3, y*1.3, 3.)
    bank = .16*math.exp(-((abs(x)-w-.55)/.38)**2)*(1+.6*N3(x*.8, y*.9, 5.))
    rut = -.05*(math.exp(-((abs(x)-.62)/.20)**2))*(1+.5*N3(x*2, y*2, 9.)) + .022*N3(x*4.2, y*4.2, 2.)
    far = max(0, y-13)**1.25*.17*clamp((abs(x)+2)/8) if y > 13 else 0
    return k*(h+.10+bank) + (1-k)*(rut) + far, 1-k
def ground2():
    X = [i*.10-11 for i in range(221)]; Y = [-12+j*.12 for j in range(300)]
    v, way = [], []
    for y in Y:
        for x in X: h, w = ground_h(x, y); v.append((x, y, h)); way.append(w)
    n = len(X); f = [(j*n+i, j*n+i+1, (j+1)*n+i+1, (j+1)*n+i) for j in range(len(Y)-1) for i in range(n-1)]
    o = mesh('땅', v, f); a = o.data.attributes.new('way', 'FLOAT', 'POINT'); a.data.foreach_set('value', way); link(o, 'r_way'); o.data.shade_smooth()
def blob(name, cx, cy, z, w, d, t, m='r_snow', nx=30, ny=20, seed=0., rot=0, edge=.35):
    """얹힌 눈: 가장자리가 둥글게 처지는 두툼한 판"""
    v = []; 
    for j in range(ny+1):
        for i in range(nx+1):
            u, q = 2*i/nx-1, 2*j/ny-1; r = max(abs(u), abs(q)); f_ = (1-clamp((r-(1-edge))/edge)**2.4)**.5 if r < 1 else 0
            x, y = u*w/2, q*d/2; jx = .06*N3(x*2+seed, y*2, 1.); v.append((x*(1+jx*.6), y*(1+jx), z*0+t*f_*(1+.35*N3(x*1.6+seed, y*1.6, seed))))
    f = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    return link(mesh(name, v, f), m, loc=(cx, cy, z), rot=(0, 0, rot))
# ── 시골집: 파란 골함석 지붕, 미닫이 새시, 처마 고드름
def rhouse(loc, rot=0, s=1., roof='r_blue', wall='r_wall', w=4.6, d=3.2, h=1.75, rise=.85, seed=1.):
    r = empty('집', None, loc, (0, 0, rot), s); ov = .42
    box('기초', (w+.10, d+.10, 1.6), 'r_block', bevel=.01, parent=r, loc=(0, 0, .22-.8)); box('벽', (w, d, h), wall, bevel=.01, parent=r, loc=(0, 0, .2+h/2))
    # 지붕 두 면(골함석): 용마루는 x 방향
    nx, ny = 230, 10
    for sg in (-1, 1):
        v = []
        for j in range(ny+1):
            for i in range(nx+1):
                x = (i/nx-.5)*(w+ov*2); t = j/ny; y = sg*t*(d/2+ov); z = rise*(1-t*(d/2)/(d/2+ov)*1.0-(t*(ov/(d/2+ov)))*1.0) if False else rise - t*(rise*(d/2+ov)/(d/2)); v.append((x, y, .2+h+z+.022*sin(i*2*pi/8)))
        f = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; link(mesh('지붕', v, f), roof, parent=r)
        # 지붕 눈: 앞쪽 끝은 조금 녹아 들쭉날쭉
        v = []; mx, my = 70, 26; sl = rise*(d/2+ov)/(d/2)
        for j in range(my+1):
            for i in range(mx+1):
                u = 2*i/mx-1; t = j/my; x = u*(w/2+ov-.04); lim = .97-.10*(.5+N3(x*1.1+seed, sg*3., 2.))-(.06 if sg < 0 else 0); tt = t*lim; e = clamp((t-.86)/.14); eu = clamp((abs(u)-.95)/.05); th = (.24+.09*N3(x*.8+seed, t*2, 4.))*(1-e**2.2)**.5*(1-eu**2.2)**.5 if e < 1 and eu < 1 else 0
                v.append((x, sg*tt*(d/2+ov), .2+h+rise-tt*sl+.02+th))
        f = [(j*(mx+1)+i, j*(mx+1)+i+1, (j+1)*(mx+1)+i+1, (j+1)*(mx+1)+i) for j in range(my) for i in range(mx)]; link(mesh('지붕눈', v, f), 'r_snow', parent=r)
    for sg in (-1, 1): prism('박공', [(-d/2, 0), (d/2, 0), (0, rise-.02)], .10, wall, bevel=0, parent=r, loc=(sg*(w/2-.05), 0, .2+h), rot=(90, 0, 90))
    ez = .2+h+rise-rise*(d/2+ov)/(d/2)
    for i in range(34):
        x = rr.uniform(-w/2-ov+.1, w/2+ov-.1); L = rr.uniform(.05, .34)*rr.random()**.5; lathe('고드름', [(.024*(.6+L), 0), (.014*(.6+L), -L*.5), (.001, -L)], 'r_ice', n=8, parent=r, loc=(x, -(d/2+ov)+.01, ez+.01), cap=False)
    # 새시 문과 창
    y = -d/2
    for cx, ww, z0, hh, pn in ((-.95, 1.7, .24, 1.45, 3), (1.25, 1.1, .92, .74, 2)):
        box('틀', (ww+.12, .10, hh+.10), 'r_alu', bevel=.01, parent=r, loc=(cx, y-.02, z0+hh/2)); 
        for k in range(pn):
            pw = ww/pn; px = cx-ww/2+pw*(k+.5); box('유리', (pw-.07, .04, hh-.08), 'r_glass', bevel=.004, parent=r, loc=(px, y-.075, z0+hh/2)); box('살', (.035, .06, hh), 'r_alu', bevel=.004, parent=r, loc=(px+pw/2, y-.075, z0+hh/2)); box('가로살', (pw, .055, .035), 'r_alu', bevel=.004, parent=r, loc=(px, y-.077, z0+hh*.42))
    box('섬돌', (1.5, .42, .16), 'r_block', bevel=.02, parent=r, loc=(-.95, y-.34, .18)); blob_ = blob('섬돌눈', 0, 0, 0, .5, .3, .05); blob_.parent = r; blob_.location = (-.45, y-.36, .26)
    return r
def wall_(p, q, h=.62, seed=0.):
    """블록 담 + 위에 앉은 눈"""
    a, b = Vector((*p, 0)), Vector((*q, 0)); L = (b-a).length; m_ = (a+b)/2; ang = math.degrees(math.atan2(b.y-a.y, b.x-a.x)); g = ground_h(m_.x, m_.y)[0]-.1
    box('담', (L, .17, h), 'r_block', bevel=.01, loc=(m_.x, m_.y, g+h/2), rot=(0, 0, ang)); box('담갓', (L+.04, .25, .06), 'r_cap', bevel=.01, loc=(m_.x, m_.y, g+h+.03), rot=(0, 0, ang)); blob('담눈', m_.x, m_.y, g+h+.05, L+.02, .31, .17, nx=int(L*14), ny=12, seed=seed, rot=ang, edge=.55)
def twig(p, d, r, n, L, out):
    """가지 뻗기"""
    q = p + d*L; out.append((p, p+d*L*.5+Vector((rr.uniform(-.05, .05), rr.uniform(-.05, .05), rr.uniform(-.02, .05)))*L, q, r, r*.62))
    if n == 0: return
    for k in range(2 if n < 3 else 3):
        a = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-.25, .75))); nd = (d*1.05+a*.82).normalized(); twig(q if k else p+d*L*.72, nd, r*.60, n-1, L*rr.uniform(.62, .84), out)
def kaki_tree(loc, s=1., seed=3, fruit=26):
    rr.seed(seed); B = []; twig(Vector((0, 0, -.1)), Vector((.05, 0, 1)).normalized(), .15, 5, 1.25, B); r = empty('감나무', None, loc, (0, 0, rr.uniform(0, 360)), s)
    for a, b, c, r0, r1 in B:
        tube('가지', [a, b, c], [r0, (r0+r1)/2, r1], 'r_bark', n=9 if r0 > .04 else 6, seg=7 if r0 > .04 else 4, parent=r); d = (c-a).normalized()
        if abs(d.z) < .82 and r0 > .009: up = Vector((0, 0, 1)); tube('가지눈', [a+up*r0*.75, b+up*(r0+r1)*.42, c+up*r1*.75], [r0*.72, (r0+r1)*.42, r1*.6], 'r_snow', n=8, seg=5, parent=r)
    tips = [c for a, b, c, r0, r1 in B if r1 < .02]; rr.shuffle(tips)
    for c in tips[:fruit]: ball('감', .062, 'r_kaki', (1, 1, .86), n=18, k=12, parent=r, loc=c-Vector((0, 0, .06))); blob_ = ball('감눈', .045, 'r_snow', (1, 1, .5), n=12, k=8, parent=r, loc=c-Vector((0, 0, .012)))
    return r
def jars(loc, seed=5):
    rr.seed(seed)
    for x, y, q in ((0, 0, 1.15), (.62, .10, .95), (-.60, .12, .88), (.30, -.44, .66), (-.32, -.42, .58), (.92, -.36, .5), (-.05, .55, 1.0), (.65, .70, .8)):
        z = ground_h(loc[0]+x, loc[1]+y)[0]-.03; lathe('독', [(.17, 0), (.24, .10), (.32, .30), (.345, .46), (.32, .62), (.24, .74), (.215, .77), (.245, .80), (.245, .83)], 'r_jar', n=48, loc=(loc[0]+x, loc[1]+y, z), scale=q); lathe('뚜껑', [(.265, .82), (.27, .86), (.20, .90), (.06, .93), (.05, .97), (0, .98)], 'r_jar', n=40, loc=(loc[0]+x, loc[1]+y, z), scale=q, cap=False)
        lathe('독눈', [(.275, .855), (.285, .90), (.25, 1.00), (.16, 1.075), (0, 1.10)], 'r_snow', n=36, loc=(loc[0]+x, loc[1]+y, z), scale=q, cap=False)
def poles():
    for i, (x, y) in enumerate(((3.9, 3.2), (4.6, 11.5), (5.2, 20.))):
        z = ground_h(x, y)[0]-.1
        for n, o in asset('modular_electricity_poles').items():
            if n.startswith('preset_02_'): p = bpy.data.objects.new('전봇대', o.data); kit.COL.objects.link(p); p.location = (x+(o.location.x+4.5), y+o.location.y, z+o.location.z); p.rotation_euler = o.rotation_euler; p.scale = o.scale
    for dx in (-.5, .02, .5):
        for (x0, y0), (x1, y1) in (((3.9, 3.2), (4.6, 11.5)), ((4.6, 11.5), (5.2, 20.)), ((3.4, -8.), (3.9, 3.2))): tube('전깃줄', [(x0+dx, y0, 6.12), ((x0+x1)/2+dx, (y0+y1)/2, 5.72), (x1+dx, y1, 6.12)], .011, 'r_wire', n=6, seg=24)
def woods():
    """먼 산: 눈 쌓인 비탈에 앙상한 나무를 심는다(모양 셋을 나눠 씀)"""
    kinds = []
    for sd in (11, 12, 13):
        rr.seed(sd); B = []; twig(Vector((0, 0, 0)), Vector((0, 0, 1)), .10, 4, 1.7, B); v, f = [], []
        for a, b, c, r0, r1 in B:
            d = (c-a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); o = len(v)
            for p, q in ((a, r0), (c, r1)): v += [p+(u*cos(2*pi*k/4)+w*sin(2*pi*k/4))*q for k in range(4)]
            f += [(o+k, o+(k+1) % 4, o+4+(k+1) % 4, o+4+k) for k in range(4)]
        me = bpy.data.meshes.new('숲'); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(MATS['r_far']); me.update(); kinds.append(me)
    for x, y, rx, h in ((-13, 34, 13, 7.5), (2, 42, 18, 10.5), (17, 36, 14, 8.6)):
        v = []; n = 60
        for j in range(n+1):
            for i in range(n+1): u, q = 2*i/n-1, 2*j/n-1; r = min(1, (u*u+q*q)**.5); v.append((x+u*rx, y+q*9, h*(1-r*r)**1.2*(1+.18*N3(u*3+x, q*3, 1.))-.5))
        link(mesh('산', v, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)]), 'r_snow'); rr.seed(int(x)+50)
        for k in range(230):
            u, q = rr.uniform(-.92, .92), rr.uniform(-.95, .25); r = (u*u+q*q)**.5
            if r > .95: continue
            o = bpy.data.objects.new('숲나무', kinds[k % 3]); kit.COL.objects.link(o); o.location = (x+u*rx, y+q*9, h*(1-r*r)**1.2*(1+.18*N3(u*3+x, q*3, 1.))-.6); o.rotation_euler = (0, 0, rr.uniform(0, 6)); o.scale = (rr.uniform(.32, .52),)*3
def sky(sc, turn=0., power=1.):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, R(turn)); t = nt.nodes.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(f'{PH}/hdris/snowy_field/snowy_field_2k.hdr'); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = power
def rmats():
    snow_mat(); snow_mat('r_way', True); tex('r_block', 'concrete_block_wall', .55, .5, (1.9, 1.85, 1.8), sat=.35, snow=.0); plain('r_cap', '#8f8d88', .85); tex('r_bark', 'bark_brown_02', 1.2, .8, (.8, .74, .70), sat=.5); tex('r_wood', 'weathered_planks', .5, .5)
    plain('r_wall', '#e9e3d4', .85, noise_=.10, sc=1.4, bump=.25); plain('r_wall2', '#d9e2dc', .85, noise_=.10, sc=1.4); plain('r_wall3', '#e8d3bd', .85, noise_=.12, sc=1.4); plain('r_blue', '#2f62ad', .45, .25, .16, 2.2); plain('r_orange', '#b5542f', .5, .2, .18, 2.2); plain('r_green', '#3c7a5a', .5, .2, .16, 2.2)
    plain('r_alu', '#c9ccd0', .35, .85, .05); plain('r_jar', '#3a2015', .24, 0., .35, 4., coat=.5); plain('r_kaki', '#e2611a', .35, 0., .12, 6., coat=.2); plain('r_wire', '#1a1a1c', .6); plain('r_far', '#4d433c', .9); ice()
    m = plain('r_glass', '#6f8794', .12, 0., .08, 1.); next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = .8
def background():
    ground2(); woods(); poles()
    rhouse((-5.3, 7.4, .05), 16, 1.12, 'r_blue', 'r_wall', seed=1.); rhouse((5.5, 9.4, .05), -14, 1.10, 'r_orange', 'r_wall3', w=4.2, seed=5.); rhouse((-3.6, 15.5, .12), 6, 1.1, 'r_green', 'r_wall2', seed=9.); rhouse((6.8, 18.5, .42), -8, 1.1, 'r_blue', 'r_wall', seed=12.); rhouse((1.2, 21.5, .30), 2, 1.2, 'r_orange', 'r_wall', seed=15.)
    wall_((-3.55, 1.2), (-3.6, 4.6), seed=1.); wall_((-3.3, 9.6), (-2.7, 12.6), seed=2.); wall_((2.85, 4.0), (3.05, 7.0), seed=3.); wall_((3.1, 8.8), (2.7, 13.), seed=4.); wall_((-3.55, 1.2), (-7., .8), seed=6.)
    kaki_tree((-2.95, 4.9, .05), 1.12, 3, 34); kaki_tree((4.6, 5.8, .05), .9, 8, 14); jars((-2.75, 2.35)); speaker((2.45, 5.2, .05), -8, 1.12)
    z = lambda x, y: ground_h(x, y)[0]
    place('plastic_monobloc_chair_01', None, (3.15, 1.6, z(3.15, 1.6)-.02), (0, 0, -35), 1.15); place('wooden_ladder', None, (3.35, 2.75, z(3.35, 2.75)-.05), (0, 0, 20), .95); place('wooden_broom', None, (-2.62, 1.45, z(-2.6, 1.4)+.02), (-9, 4, 10), .9); place('rusted_spade_01', None, (-2.95, 1.40, z(-2.95, 1.4)+.02), (-10, -5, 30), 1.1)
    for i in range(2): place('propane_tank', None, (-6.9+.45*i, 5.15+.1*i, .12), (0, 0, 40*i), 1.5)
    place('exterior_aircon_unit', 'exterior_aircon_unit', (3.55, 6.95, .2), (0, 0, -14), .85); place('Barrel_01', None, (3.0, 3.2, z(3., 3.2)-.03), (0, 0, 20), .95)
    b = place('wicker_basket_01', None, (-2.35, .95, z(-2.35, .95)+.0), (0, 0, 25), 1.5); rr.seed(2)
    for i in range(16): ball('바구니감', .062, 'r_kaki', (1, 1, .86), n=18, k=12, loc=(-2.35+rr.uniform(-.17, .17), .95+rr.uniform(-.12, .12), b.location.z+.10+rr.uniform(0, .10)))
def setup2(sc, w, h, spp, exp=0.):
    setup(sc, w, h, spp); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = os.environ.get('LOOK', 'AgX - Medium High Contrast'); sc.view_settings.exposure = exp; cy = sc.cycles; cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.transmission_bounces = 3; cy.adaptive_threshold = .04; cy.sample_clamp_indirect = 4.
if __name__ == '__main__':
    import time; t = time.time(); out, W, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); what = sys.argv[4] if len(sys.argv) > 4 else 'all'
    sc = reset(); mats(); rmats(); background(); sky(sc, float(os.environ.get('TURN', 0)))
    if what != 'empty':
        chief((0, 0, .02), 0, .85, arm=(1.0, .55)); folk((-1.95, .35, .02), 18, 'purple', who='gran', vest='hot', up=(1., 1.)); folk((1.95, .30, .02), -18, 'jean', who='uncle', up=(1., .9), skin='skinb'); folk((-1.2, -1.25, .0), 14, 'yel', who='kid', up=(1., 1.), s=.82) if False else None; dog((1.35, -1.0, .02), -24, .95)
    __import__('look').rest_all(); H = W*16//9; setup2(sc, W, H, spp, float(os.environ.get('EXP', .9))); camera(sc, (0, -9.4, 1.95), (0, 0, 2.05), 40); c = sc.camera.data; c.dof.use_dof = True; c.dof.focus_distance = 9.2; c.dof.aperture_fstop = 2.0
    sc.render.filepath = out; print('짓기', round(time.time()-t)); bpy.ops.render.render(write_still=True); print('모두', round(time.time()-t), '초')
