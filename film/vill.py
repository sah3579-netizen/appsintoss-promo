"""이 마을에서는 이장님이 화환임 — 장난감 마을. 사람은 둥근 네모 한 덩어리(두부 사람), 이장님은 3단 화환. 모두 코드로 빚는다."""
import os, sys, random
os.environ['STYLE'] = '3d'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, kit
from kit import *
from math import sin, cos, pi
rnd = random.Random(8)
PAL = dict(ground='#8fbf5a', path='#e9d3a4', snow='#fbfdff', wall='#fff3dc', wall2='#ffe0c2', roofb='#3f7fd6', roofo='#f07a3a', roofg='#3fa06a', wood='#a56a3c', woodd='#6f4426', leaf='#3f9a4a', leafd='#2a7440', pink='#ff6fa5', hot='#f0437f', white='#ffffff',
           yel='#ffc93c', red='#e5372f', black='#23222a', skin='#ffe3c4', skinb='#ffd0a6', blue='#4d8df0', navy='#30457f', green='#3aa655', grey='#b8bec9', dark='#565b68', gold='#ffb52e', cream='#fff8ea', purple='#9d78e0', mint='#7fd6c2', orange='#ff9a3d', pot='#7a4a34', jean='#5a7fb8')
def mats():
    for k, v in PAL.items(): clay('p_'+k, v, rough=.46, coat=.22, spec=.5)
    clay('p_snow', PAL['snow'], rough=.6); clay('p_ground', PAL['ground'], rough=.8, coat=0.); clay('p_path', PAL['path'], rough=.8, coat=0.)
def M(k): return 'p_'+k
def rbox(name, size, m, r=.12, seg=5, **kw): return box(name, size, M(m) if not m.startswith('p_') else m, bevel=r, seg=seg, **kw)

# ── 꽃 한 송이(같은 모양을 나눠 씀)
FL = {}
def flower_mesh(col, cen, n=11):
    key = (col, cen)
    if key in FL: return FL[key]
    v, f, mi = [], [], []
    def add(vs, fs, m):
        o = len(v); v.extend(vs); f.extend([tuple(i+o for i in q) for q in fs]); mi.extend([m]*len(fs))
    def ell(c, r, rot, m, a=8, b=5):
        vs = [(0, 0, -1)] + [(sin(pi*j/b)*cos(2*pi*i/a), sin(pi*j/b)*sin(2*pi*i/a), -cos(pi*j/b)) for j in range(1, b) for i in range(a)] + [(0, 0, 1)]
        fs = [(0, 1+(i+1) % a, 1+i) for i in range(a)] + [(len(vs)-1, len(vs)-1-a+i, len(vs)-1-a+(i+1) % a) for i in range(a)] + [(1+j*a+i, 1+j*a+(i+1) % a, 1+(j+1)*a+(i+1) % a, 1+(j+1)*a+i) for j in range(b-2) for i in range(a)]
        out = []
        for x, y, z in vs:
            x, y, z = x*r[0], y*r[1], z*r[2]; z += .10*(x+r[0])**2/r[0]
            x += r[0]*.92; q = rot; X = x*cos(q)-y*sin(q); Y = x*sin(q)+y*cos(q); out.append((X+c[0], Y+c[1], z+c[2]))
        add(out, fs, m)
    for k in range(n): ell((0, 0, 0), (.25, .098, .035), 2*pi*k/n, 0)
    for k in range(n): ell((0, 0, .035), (.17, .075, .03), 2*pi*(k+.5)/n, 0)
    a, b = 12, 6; vs = [(0, 0, .15)] + [(.125*sin(pi/2*j/b)*cos(2*pi*i/a), .125*sin(pi/2*j/b)*sin(2*pi*i/a), .03+.12*cos(pi/2*j/b)) for j in range(1, b+1) for i in range(a)]
    add(vs, [(0, 1+i, 1+(i+1) % a) for i in range(a)] + [(1+j*a+i, 1+(j+1)*a+i, 1+(j+1)*a+(i+1) % a, 1+j*a+(i+1) % a) for j in range(b-1) for i in range(a)], 1)
    me = bpy.data.meshes.new('fl'); me.from_pydata(v, [], f); me.materials.append(MATS[M(col)]); me.materials.append(MATS[M(cen)]); me.polygons.foreach_set('material_index', mi); me.update(); me.shade_smooth(); FL[key] = me; return me
LEAF = [None]
def leaf_mesh():
    if LEAF[0]: return LEAF[0]
    pts = [(0, 0), (.10, .07), (.24, .10), (.40, .07), (.55, 0), (.40, -.07), (.24, -.10), (.10, -.07)]; v = [(x, y, .10*x*(1-x)+.02) for x, y in pts] + [(.26, 0, .0)]
    me = bpy.data.meshes.new('leaf'); me.from_pydata(v, [], [(8, i, (i+1) % 8) for i in range(8)]); me.materials.append(MATS[M('leaf')]); me.update(); me.shade_smooth(); LEAF[0] = me; return me
def put(me, parent, loc, nrm, spin, s):
    o = bpy.data.objects.new('i', me); kit.COL.objects.link(o); o.parent = parent; o.location = loc; o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector(nrm).to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), spin); o.scale = (s,)*3; return o
def tier(parent, loc, rx, ry, rz, cols, n, s=1., leaves=26, face=None):
    """한 단: 납작한 반구에 꽃을 꽂는다. 앞은 -Y"""
    e = empty('tier', parent, loc); ball('core', 1., M('leafd'), (rx*.93, ry*.80, rz*.93), parent=e); g = pi*(3-5**.5)
    P = []
    for i in range(n*3):
        t = (i+.5)/(n*3); y = 1-2*t; r = (1-y*y)**.5; a = g*i; d = Vector((r*cos(a), -abs(y) if False else y, r*sin(a)))
        if d.y > .28: continue                       # 뒤쪽은 비운다
        P.append(d)
    for i, d in enumerate(P):
        p = Vector((d.x*rx, d.y*ry, d.z*rz)); nn = Vector((d.x/rx, d.y/ry, d.z/rz)).normalized()
        if face and (p.x-face[0])**2/face[2]**2 + (p.z-face[1])**2/face[3]**2 < 1 and d.y < 0: continue
        c = cols[(i*7) % len(cols)]; put(flower_mesh(*c), e, p*1.0, (nn+Vector((rnd.uniform(-.16, .16), 0, rnd.uniform(-.1, .2)))), rnd.uniform(0, 6.28), s*rnd.uniform(.92, 1.1))
    for i in range(leaves):
        a = 2*pi*i/leaves + rnd.uniform(-.1, .1); d = Vector((cos(a), 0, sin(a))); p = Vector((d.x*rx*.98, .06, d.z*rz*.98)); o = bpy.data.objects.new('lf', leaf_mesh()); kit.COL.objects.link(o); o.parent = e; o.location = p; o.rotation_euler = Euler((rnd.uniform(-.4, .4), -a, 0)); o.scale = (s*rnd.uniform(.8, 1.15),)*3
    return e

# ── 얼굴(평면에 붙이는 작은 조각)
def eye(parent, x, y, z, r=.055, m='black', shine=True, tall=1.35):
    e = empty('eye', parent, (x, y, z)); ball('e', r, M(m), (1, .45, tall), n=20, k=12, parent=e)
    if shine: ball('s', r*.32, M('white'), (1, .5, 1), n=10, k=6, parent=e, loc=(-r*.32, -r*.40, r*.55))
    return e
def mouth(parent, x, y, z, w=.10, open_=0., m='black'):
    if open_ > .05:
        e = empty('mouth', parent, (x, y, z)); ball('mo', 1., M(m), (w*.85, .03, .035+open_*.13), n=22, k=12, parent=e); ball('to', 1., M('hot'), (w*.55, .026, .02+open_*.055), n=16, k=10, parent=e, loc=(0, -.012, -.02-open_*.055)); return e
    return tube('mouth', [(x-w, y, z+.035), (x-w*.5, y-.012, z-.012), (x, y-.016, z-.026), (x+w*.5, y-.012, z-.012), (x+w, y, z+.035)], .016, M(m), n=8, seg=14, parent=parent)
def cheek(parent, x, y, z, r=.075): return ball('ck', r, M('pink'), (1, .16, .72), n=18, k=10, parent=parent, loc=(x, y, z))

# ── 이장님(3단 화환)
def chief(loc=(0, 0, 0), rot=0, op=.7, hop=0., tilt=0., arm=(1.0, .1), step=0., mic=True):
    r = empty('chief', None, loc, (0, 0, rot)); b = empty('body', r, (0, 0, .62+hop), (0, tilt, 0))
    for s in (-1, 1): tube('ez', [(s*.42, .16, -.30), (s*.30, .16, 1.2), (s*.16, .16, 2.5)], .05, M('wood'), n=8, seg=6, parent=b)
    tier(b, (0, 0, .50), 1.16, .50, .43, [('white', 'yel'), ('white', 'yel'), ('pink', 'yel')], 30, .86, 40); tier(b, (0, -.02, 1.38), .98, .48, .38, [('hot', 'yel'), ('hot', 'yel'), ('pink', 'yel')], 26, .80, 36); t = tier(b, (0, -.05, 2.30), .90, .50, .56, [('pink', 'yel'), ('white', 'yel'), ('pink', 'yel'), ('yel', 'orange')], 30, .74, 36, face=(0, -.02, .60, .47))
    # 얼굴: 둥근 크림색 판
    ball('face', 1., M('skin'), (.58, .32, .46), parent=t, loc=(0, -.28, -.02)); 
    for s in (-1, 1):
        eye(t, s*.19, -.60, .05, .060); torus('gl', .145, .019, M('black'), n=30, k=8, parent=t, loc=(s*.19, -.625, .045), rot=(90, 0, 0)); cheek(t, s*.37, -.53, -.11, .085)
    tube('br', [(-.05, -.645, .07), (0, -.655, .085), (.05, -.645, .07)], .014, M('black'), n=8, seg=8, parent=t)
    for s in (-1, 1): tube('must', [(s*.012, -.625, -.085), (s*.09, -.635, -.10), (s*.185, -.60, -.075)], [.012, .034, .008], M('dark'), n=10, seg=12, parent=t); tube('brow', [(s*.09, -.60, .215), (s*.17, -.61, .245), (s*.26, -.585, .21)], [.012, .024, .010], M('dark'), n=8, seg=10, parent=t)
    mouth(t, 0, -.60, -.20, .11, op)
    # 초록 모자
    h = empty('cap', t, (0, -.10, .46), (6, 0, 0)); lathe('cp', [(.44, 0), (.455, .10), (.42, .24), (.30, .335), (.12, .37), (.0, .375)], M('green'), n=40, parent=h, cap=False); lathe('band', [(.462, .0), (.472, .02), (.472, .085), (.462, .10)], M('leafd'), n=40, parent=h, cap=False)
    prism('peak', [(-.40, -.20), (-.34, -.50), (-.18, -.66), (0, -.71), (.18, -.66), (.34, -.50), (.40, -.20)], .045, M('green'), parent=h, loc=(0, 0, .02), rot=(8, 0, 0)); ball('bt', .04, M('yel'), parent=h, loc=(0, 0, .39)); badge(h, (0, -.475, .185), .125)
    # 리본 두 줄
    for s in (-1, 1): ribbon(b, s)
    bow(b, (0, -.52, 1.86))
    # 팔(초록 줄기) + 장갑
    S = Vector((.92, -.22, 1.62))
    for s, up in (((-1, arm[0]),) if mic else ((-1, arm[0]), (1, arm[1]))):
        a = Vector((s*S.x, S.y, S.z)); T = Vector((s*(1.24+.24*up), -.42, 1.10+1.55*up)); m_ = (a+T)/2 + Vector((s*.20, -.05, -.16)); tube('arm', [a, m_, T], [.075, .07, .065], M('leaf'), n=12, seg=14, parent=b); ball('hand', .155, M('white'), (1, .85, 1), parent=b, loc=T); lathe('cuff', [(.10, -.04), (.115, 0), (.10, .04)], M('red'), n=20, parent=b, loc=tuple(T+(m_-T).normalized()*.13), rot=(0, 0, 0))
    if mic:
        T = Vector((.42, -.98, 1.98)); a = Vector((.92, -.30, 1.72)); q = Vector((1.02, -.86, 1.62)); tube('arm', [a, q, T+Vector((.10, .02, -.16))], [.075, .07, .065], M('leaf'), n=12, seg=14, parent=b); ball('hand', .15, M('white'), (1, .85, 1), parent=b, loc=T+Vector((.08, .0, -.15))); tube('mh', [T+Vector((.10, .02, -.34)), T+Vector((-.02, .0, .03))], [.045, .06], M('dark'), n=14, seg=6, parent=b); ball('mb', .105, M('grey'), parent=b, loc=T+Vector((-.045, 0, .10)))
    # 나무 다리와 장화
    for s in (-1, 1):
        f = step*s; tube('leg', [(s*.30, 0, .62+hop), (s*.33, -f*.10, .42+hop*.5), (s*.34, -f*.24, .26+max(0, f)*.18)], .075, M('wood'), n=12, seg=8, parent=r); g = empty('boot', r, (s*.34, -f*.24, max(0, f)*.18)); lathe('bo', [(.135, .06), (.15, .10), (.145, .34), (.16, .36), (.16, .40)], M('red'), n=26, parent=g, cap=True); ball('toe', .17, M('red'), (.92, 1.45, .62), parent=g, loc=(0, -.10, .10)); rbox('sole', (.30, .48, .05), 'cream', .02, 2, parent=g, loc=(0, -.09, .02))
    return r, b, t
def pic(name, path):
    if name in MATS: return MATS[name]
    return image_mat(name, path, rough=.55)
def ribbon(b, s, w=.36):
    v, f, uv = [], [], []; N = 30
    for i in range(N+1):
        u = i/N; x = s*(.86+.34*u+.045*sin(u*5)); y = -.56-.10*sin(u*3.1)-.045*sin(u*9); z = 2.02-2.10*u
        v += [(x-w/2, y, z), (x+w/2, y-.03*s, z)]
    for i in range(N): f.append((2*i, 2*i+2, 2*i+3, 2*i+1)); uv += [(0, 1-i/N), (0, 1-(i+1)/N), (1, 1-(i+1)/N), (1, 1-i/N)]
    me = bpy.data.meshes.new('rib'); me.from_pydata(v, [], f); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [c for p in uv for c in p]); me.update()
    o = link(bpy.data.objects.new('rib', me), pic('rib%d' % s, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex/rib%s.png' % ('L' if s < 0 else 'R'))), parent=b); return o
def badge(h, loc, r):
    n = 40; v = [(0, 0, 0)] + [(r*cos(2*pi*i/n), 0, r*sin(2*pi*i/n)) for i in range(n)]; f = [(0, 1+i, 1+(i+1) % n) for i in range(n)]
    me = bpy.data.meshes.new('bdg'); me.from_pydata(v, [], f); l = me.uv_layers.new(name='UVMap'); U = [(.5, .5)] + [(.5+.5*cos(2*pi*i/n), .5+.5*sin(2*pi*i/n)) for i in range(n)]; l.data.foreach_set('uv', [c for q in f for k in q for c in U[k]]); me.update()
    link(bpy.data.objects.new('bdg', me), pic('bdg', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex/badge.png')), parent=h, loc=loc, rot=(-8, 0, 0), smooth=False)
def bow(b, loc):
    e = empty('bow', b, loc)
    for s in (-1, 1): ball('bw', 1., M('red'), (.24, .09, .15), parent=e, loc=(s*.21, 0, .02), rot=(0, s*14, 0)); prism('tl', [(-.055, 0), (.055, 0), (.085, -.36), (0, -.30), (-.085, -.36)], .03, M('red'), parent=e, loc=(s*.10, .02, -.05), rot=(90, 0, s*0))
    ball('kn', .085, M('red'), parent=e)

# ── 마을 사람(두부 사람)
def folk(loc, rot=0, c='blue', skin='skin', hat=None, op=.8, up=(0, 0), s=1., hop=0., vest=None, who='man', tilt=0.):
    r = empty('folk', None, loc, (0, 0, rot), s); b = empty('b', r, (0, 0, .20+hop), (0, tilt, 0))
    rbox('hd', (.80, .62, .74), skin, .20, 6, parent=b, loc=(0, 0, .95)); rbox('bd', (.84, .66, .62), c, .16, 5, parent=b, loc=(0, 0, .36))
    if vest:
        rbox('vs', (.89, .70, .50), vest, .15, 5, parent=b, loc=(0, 0, .40))
        for q in range(9): o = put(flower_mesh('white' if q % 2 else 'yel', 'red'), b, (-.30+.30*(q % 3), -.355, .24+.155*(q//3)), (0, -1, 0), q, .17)
    for x in (-1, 1):
        eye(b, x*.165, -.315, 1.0, .05); cheek(b, x*.275, -.312, .885, .065)
        a = Vector((x*.41, -.04, .56)); u = up[0 if x < 0 else 1]; T = Vector((x*(.60+.02*u), -.14, .22+1.05*u)); tube('ar', [a, (a+T)/2+Vector((x*.07, -.03, 0)), T], .085, M(c), n=12, seg=10, parent=b); ball('hn', .115, M(skin), parent=b, loc=T); rbox('ft', (.27, .36, .20), 'dark', .07, 3, parent=r, loc=(x*.20, -.05, .10+hop*.35))
    mouth(b, 0, -.318, .845, .085, op)
    if who == 'gran':
        for i in range(34):
            a = i*2.4; z = .30+.70*((i+.5)/34); q = (1-(z-.05)**2*.9)**.5 if z < 1.05 else .2; x, y = cos(a)*q, sin(a)*q
            if y < -.45 and z < .62: continue
            ball('pm', .135, M('grey'), n=14, k=9, parent=b, loc=(x*.40, .03+y*.33, 1.02+z*.40))
        for x in (-1, 1): torus('gl', .105, .013, M('gold'), n=26, k=6, parent=b, loc=(x*.165, -.352, 1.0), rot=(90, 0, 0))
    elif who == 'kid':
        lathe('bn', [(.43, 0), (.44, .12), (.36, .28), (.20, .38), (0, .41)], M('red'), n=32, parent=b, loc=(0, 0, 1.18), cap=False, scale=(1, .82, 1)); lathe('bb', [(.445, 0), (.465, .03), (.465, .10), (.445, .13)], M('white'), n=32, parent=b, loc=(0, 0, 1.15), cap=False, scale=(1, .82, 1)); ball('pp', .12, M('white'), parent=b, loc=(0, 0, 1.62))
    elif who == 'uncle':
        rbox('hr', (.83, .65, .26), 'black', .12, 5, parent=b, loc=(0, .02, 1.27)); torus('tw', .40, .075, M('white'), n=36, k=10, parent=b, loc=(0, 0, .62), sc=(1.06, .84, 1))
    elif who == 'gramp':
        lathe('gc', [(.46, 0), (.47, .08), (.36, .20), (0, .23)], M('navy'), n=32, parent=b, loc=(0, 0, 1.24), cap=False, scale=(1, .84, 1)); prism('gp', [(-.36, -.1), (-.28, -.34), (0, -.42), (.28, -.34), (.36, -.1)], .04, M('navy'), parent=b, loc=(0, -.10, 1.26))
        for x in (-1, 1): tube('wb', [(x*.09, -.33, 1.13), (x*.17, -.34, 1.155), (x*.25, -.33, 1.12)], [.012, .028, .012], M('white'), n=8, seg=8, parent=b)
        for x in (-1, 0, 1): ball('bd', .10, M('white'), (1, .7, 1.2), parent=b, loc=(x*.13, -.30, .68-abs(x)*-.03))
    elif who == 'lady':
        rbox('hr', (.86, .66, .40), 'woodd', .17, 6, parent=b, loc=(0, .04, 1.21)); 
        for x in (-1, 1): rbox('hs', (.13, .50, .62), 'woodd', .06, 4, parent=b, loc=(x*.41, .08, .98))
        ball('pin', .06, M('yel'), parent=b, loc=(.30, -.30, 1.24))
    return r, b
def dog(loc, rot=0, s=1., long_=1., op=.6):
    r = empty('dog', None, loc, (0, 0, rot), s); rbox('b', (.42, .78*long_, .40), 'cream', .17, 6, parent=r, loc=(0, .39*long_-.1, .42)); h = empty('h', r, (0, -.22, .66)); rbox('hd', (.52, .44, .46), 'cream', .18, 6, parent=h); ball('sn', .13, M('white'), (1.1, .8, .8), parent=h, loc=(0, -.24, -.07)); ball('ns', .05, M('black'), (1.2, .8, .9), parent=h, loc=(0, -.345, -.03))
    for x in (-1, 1): eye(h, x*.13, -.22, .06, .036); prism('er', [(-.10, 0), (.10, 0), (0, .20)], .06, M('cream'), parent=h, loc=(x*.17, .02, .19), rot=(90, 0, 0)); [rbox('lg', (.13, .15, .26), 'white', .05, 3, parent=r, loc=(x*.13, yy, .13)) for yy in (0, .56*long_)]
    tube('tl', [(0, .64*long_, .50), (0, .80*long_, .72), (0, .70*long_, .90), (0, .56*long_, .84)], [.07, .08, .07, .03], M('cream'), n=10, seg=14, parent=r); mouth(h, 0, -.34, -.14, .06, op); return r

# ── 마을
def house(loc, rot=0, s=1., wall='wall', roof='roofb', w=2.6, d=2.0, h=1.35, snow=True):
    r = empty('house', None, loc, (0, 0, rot), s); rbox('w', (w, d, h), wall, .07, 3, parent=r, loc=(0, 0, h/2)); P = [(-w/2-.26, 0), (w/2+.26, 0), (w/2+.10, .22), (.0, .92), (-w/2-.10, .22)]; prism('rf', P, d+.5, M(roof), bevel=.08, parent=r, loc=(0, 0, h-.02), rot=(90, 0, 0))
    if snow: prism('sn', [(-w/2-.05, .30), (0, .97), (w/2+.05, .30), (w/2-.02, .42), (0, 1.10), (-w/2+.02, .42)], d+.42, M('snow'), bevel=.06, parent=r, loc=(0, 0, h-.02), rot=(90, 0, 0))
    rbox('dr', (.52, .08, .92), 'wood', .04, 2, parent=r, loc=(-.45, -d/2-.02, .47)); ball('kn', .04, M('gold'), parent=r, loc=(-.28, -d/2-.08, .48))
    rbox('wn', (.66, .08, .52), 'cream', .04, 2, parent=r, loc=(.55, -d/2-.02, .80)); rbox('wg', (.54, .10, .40), 'mint', .03, 2, parent=r, loc=(.55, -d/2-.025, .80)); rbox('wb', (.04, .12, .40), 'cream', .01, 1, parent=r, loc=(.55, -d/2-.03, .80)); return r
def tree(loc, s=1., kaki=True):
    r = empty('tree', None, loc, (0, 0, rnd.uniform(0, 360)), s); tube('tk', [(0, 0, 0), (.05, 0, .7), (-.03, .02, 1.5), (.02, 0, 2.2)], [.15, .11, .08, .04], M('woodd'), n=10, seg=14, parent=r)
    for i in range(9):
        a = i*2.4; z = 1.0+.13*i; L = .95-.05*i; e = (cos(a)*L, sin(a)*L, z+.55); tube('bh', [(0, 0, z), (cos(a)*L*.5, sin(a)*L*.5, z+.18), e], [.055, .035, .016], M('woodd'), n=8, seg=8, parent=r)
        if kaki:
            for q in (.55, .8, 1.): ball('kk', .10, M('orange'), (1, 1, .85), n=16, k=10, parent=r, loc=(e[0]*q, e[1]*q, z+.55*q-.12))
    return r
def speaker(loc, rot=0, s=1.):
    r = empty('spk', None, loc, (0, 0, rot), s); cyl('pl', .075, 4.2, M('grey'), parent=r, loc=(0, 0, 2.1))
    for a in (-38, 38, 180):
        h = empty('hn', r, (0, 0, 3.95), (0, 0, a)); lathe('cn', [(.05, 0), (.07, .12), (.13, .34), (.27, .58), (.42, .72), (.44, .74), (.40, .73), (.22, .52), (.08, .30)], M('white'), n=36, parent=h, loc=(0, -.08, 0), rot=(90, 0, 0), cap=False); cyl('bk', .10, .24, M('dark'), parent=h, loc=(0, 0, 0), rot=(90, 0, 0))
    return r
def pots(loc, s=1.):
    for i, (x, y, q) in enumerate(((0, 0, 1.), (.52, .1, .8), (-.50, .06, .72), (.24, -.36, .56))): lathe('pt', [(.14, 0), (.25, .16), (.29, .32), (.24, .50), (.17, .56), (.20, .60)], M('pot'), n=28, loc=(loc[0]+x*s, loc[1]+y*s, 0), scale=q*s); lathe('ld', [(.22, 0), (.22, .05), (.05, .10), (0, .11)], M('pot'), n=28, loc=(loc[0]+x*s, loc[1]+y*s, .60*q*s), scale=q*s); ball('sc', .20, M('snow'), (1, 1, .35), n=18, k=10, loc=(loc[0]+x*s, loc[1]+y*s, .70*q*s), scale=q*s)
def hills():
    for x, y, r, h in ((-9, 17, 6, 4.2), (-2, 20, 8, 6.4), (7, 18, 6.6, 4.8), (14, 21, 7.5, 6.0), (-15, 21, 7, 5.4)):
        ball('hl', 1., M('leafd'), (r, 3.2, h), n=40, k=22, loc=(x, y, -.4)); ball('hs', 1., M('snow'), (r*.62, 3.0, h*.52), n=36, k=18, loc=(x, y-.55, h*.52))
def clouds():
    clay('p_cloud', '#ffffff', rough=.9, coat=0., emit=.55, ecol='#eaf5ff')
    for x, y, z, s in ((-6.5, 24, 13.2, 1.5), (5.6, 26, 15.4, 1.8), (10.5, 24, 10.2, 1.1), (-11, 26, 9.4, 1.0)):
        for a, b, r in ((0, 0, 1.), (1.0, -.12, .74), (-1.0, -.1, .70), (.45, .42, .70), (-.45, .34, .62)): ball('cl', r*s, 'p_cloud', (1, .7, .82), n=24, k=14, loc=(x+a*s, y, z+b*s))
def ground():
    link(mesh('g', [(-40, -20, 0), (40, -20, 0), (40, 40, 0), (-40, 40, 0)], [(0, 1, 2, 3)]), M('ground')); 
    v = [(-1.7, -20, .012), (1.7, -20, .012), (1.35, 0, .012), (1.1, 6, .012), (-1.1, 6, .012), (-1.35, 0, .012)]; link(mesh('pt', v, [(0, 1, 2, 3, 4, 5)]), M('path'))
    for i in range(46):
        x, y = rnd.uniform(-9, 9), rnd.uniform(-3, 13)
        if abs(x) < 1.9 and y < 7: continue
        ball('sp', 1., M('snow'), (rnd.uniform(.4, 1.2), rnd.uniform(.3, .8), .07), n=20, k=8, loc=(x, y, .0))
    for i in range(70):
        x, y = rnd.uniform(-7, 7), rnd.uniform(-3, 9)
        if abs(x) < 1.8: continue
        for q in range(3): tube('gs', [(x+.06*q, y, 0), (x+.06*q+rnd.uniform(-.05, .05), y, .16)], [.02, .004], M('leaf'), n=5, seg=3)
def lights(sc):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .0; e[0].color = hexc('#e9f7ff'); e[1].position = .46; e[1].color = hexc('#4fb0fb')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .72; lp = nt.nodes.new('ShaderNodeLightPath'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .72; mr.inputs[4].default_value = 1.12; nt.links.new(lp.outputs['Is Camera Ray'], mr.inputs[0]); nt.links.new(mr.outputs[0], bg.inputs[1])
    light('sun', 'SUN', 3.3, '#fff0d6', R(2.5), (-6, -9, 11), (0, 1, .5)); light('fill', 'AREA', 260, '#cfe4ff', 7, (7, -8, 6), (0, 0, 1.2))
def camera(sc, loc, tgt, lens=42):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o = bpy.data.objects.new('cam', c); kit.COL.objects.link(o); o.location = loc; aim(o, tgt); sc.camera = o; return o
def setup(sc, w, h, spp):
    r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 4; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 3
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -.18; r.film_transparent = False
if __name__ == '__main__':
    out, W, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); sc = reset(); mats(); ground(); hills(); clouds(); lights(sc)
    house((-3.9, 6.4, 0), 14, 1.1); house((3.8, 6.9, 0), -12, 1.15, 'wall2', 'roofo'); house((-6.6, 10.2, 0), 10, 1.0, 'wall', 'roofo'); house((6.9, 11.0, 0), -8, 1.0, 'wall', 'roofg'); house((.6, 11.4, 0), 2, 1.25, 'cream', 'roofg', w=3.4)
    speaker((2.35, 4.2, 0), -8, 1.05); tree((-2.65, 3.7, 0), 1.0); tree((5.6, 4.6, 0), .95); pots((-4.4, 3.4, 0), 1.1)
    chief((0, 0, 0), 0, .85, arm=(1.0, .55))
    folk((-1.95, .35, 0), 18, 'purple', who='gran', vest='hot', up=(1., 1.)); folk((1.95, .30, 0), -18, 'jean', who='uncle', up=(1., .9), skin='skinb'); folk((-2.75, 1.75, 0), 14, 'green', who='gramp', up=(.2, 1.)); folk((2.85, 1.85, 0), -16, 'mint', who='lady', up=(1., .2)); folk((-1.08, -1.05, 0), 12, 'yel', who='kid', s=.72, up=(1., 1.)); dog((1.12, -1.0, 0), -18, .95)
    rest = __import__('look').rest_all; rest(); H = W*16//9; setup(sc, W, H, spp); camera(sc, (0, -9.4, 2.15), (0, 0, 2.12), 40); sc.render.filepath = out; import time; t = time.time(); bpy.ops.render.render(write_still=True); print('걸린 시간', round(time.time()-t, 1), len(bpy.data.objects))
