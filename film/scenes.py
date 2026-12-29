"""장면들. python3 scenes.py 장면이름 폴더 폭 spp 시작 끝 [칸 간격]     시간은 장면 처음이 0"""
from actors import *
from PIL import Image, ImageDraw, ImageFont
JUA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex/JuaM.ttf')
def word(text, m, size=1., depth=.09, parent=None, loc=(0, 0, 0), rot=(90, 0, 0), back=None, grow=.045):
    """도톰한 글자. back: 뒤에 두르는 테두리 색"""
    f = bpy.data.fonts.load(JUA, check_existing=True); e = empty('word', parent, loc)
    def one(mat, off, dy, dep):
        c = bpy.data.curves.new('w', 'FONT'); c.body = text; c.font = f; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = dep; c.bevel_depth = .012 if off == 0 else .0; c.bevel_resolution = 2; c.offset = off; o = bpy.data.objects.new('w', c); kit.COL.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o, do_unlink=True)
        me.materials.clear(); me.materials.append(MATS[M(mat)]); q = bpy.data.objects.new('글', me); kit.COL.objects.link(q); q.parent = e; q.rotation_euler = Euler([R(a) for a in rot]); q.location = (0, dy, 0); return q
    one(m, 0, 0, depth*size)
    if back: one(back, grow*size, .06*size+depth*size*.4, depth*size*.7)
    return e
def pop(o, t, t0, s=1., d=.28):
    k = back(t, t0, t0+d, 2.2) if t > t0 else 0; o.scale = (max(.001, s*k),)*3
def base(sc, W, spp, exp=.75):
    background(); sky(sc, float(os.environ['TURN'])); setup2(sc, W, W*16//9, spp, float(os.environ.get('EXP', exp)))
def confetti(n, seed, x0=3., y=(-2.5, 2.5), top=6.5):
    q = random.Random(seed); C = [M(c) for c in ('red', 'yel', 'green', 'blue', 'pink', 'orange', 'white')]; me = []
    for c in C: m = bpy.data.meshes.new('cf'); m.from_pydata([(-.07, 0, -.045), (.07, 0, -.045), (.07, 0, .045), (-.07, 0, .045)], [], [(0, 1, 2, 3)]); m.materials.append(MATS[c]); me.append(m)
    L = []
    for i in range(n): o = bpy.data.objects.new('cf', me[i % len(me)]); kit.COL.objects.link(o); L.append((o, q.uniform(-x0, x0), q.uniform(*y), q.uniform(.4, 1.), q.uniform(1.1, 2.0), q.uniform(0, 6.3), q.uniform(2, 7)))
    def at(t):
        for o, x, y_, h, v, p, w in L:
            if t <= 0: o.scale = (0, 0, 0); continue
            o.scale = (1, 1, 1); z = top*h*(1-math.exp(-5*t))+.3-v*max(0, t-.25); o.location = (x*(.25+.75*(1-math.exp(-4*t)))+.2*sin(t*2+p), y_, max(z, .06)); o.rotation_euler = (t*w+p, t*w*.7, p)
    return at

# ── 2. 아아, 에— 알려 드립니다: 스피커 바람에 할머니 파마와 백구 귀가 뒤로 날린다
def s2(sc, W, spp):
    base(sc, W, spp); g = Folk(-.62, .2, 'purple', 'gran', 'hot', rot=16); k = Folk(-1.75, .9, 'yel', 'kid', rot=20, s=.86); d = dog((.62, -.15, 0), 10, 1.15, op=.2); scarf(d, (0, -.16, .50)); h = next(o for o in d.children if o.name.startswith('h') and o.type == 'EMPTY'); ears = [o for o in h.children if o.name.startswith('er')]
    sp = speaker((1.18, 1.7, -1.35), 28, 1.25); rm_ = plain('r_ring', '#ffffff', .5, bump=0.); next(n for n in rm_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = .34; rings = [torus('ring', .5, .016, 'r_ring', n=48, k=8) for _ in range(5)]; fall = snowfall(240, 5); pm = [o for o in g.neck.children if o.name.startswith('pm')]; p0 = [o.location.copy() for o in pm]
    cam = camera(sc, (.1, -6.6, 1.35), (0, 0, 1.55), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 6.6; cd.dof.aperture_fstop = 2.6; __import__('look').rest_all(); src = Vector((1.18, 1.7, -1.35))+Vector((0, 0, 3.95*1.25))
    def at(t):
        b = beat(t); w = ss(t, .55, .85)*(1-.55*ss(t, 1.5, 1.8))+ss(t, 2.0, 2.2)*.6; w = min(1., w)*(1-ss(t, 3.6, 4.)); sh = .03*sin(t*46)*w
        g.pose(up=(.75*w-.05, .85*w-.05), op=.25+.5*w, rot=16+10*w, tilt=-9*w, nod=-8*w, blink=.75*w, dx=-.10*w+sh); k.pose(up=(.6*w, .6*w), op=.2+.6*w, rot=20+14*w, tilt=-12*w, nod=-10*w, blink=.6*w, dx=-.14*w+sh)
        for o, p in zip(pm, p0): q = clamp((p.z-1.13)/.29)*w; o.location = p+Vector((-.34*q-.03*w, .10*q, .035*q*sin(t*30+p.x*9)-.03*q))
        h.rotation_euler = Euler((R(-10*w), 0, R(10+8*w))); d.location = (.62-.06*w+sh, -.15, ground_h(.62, -.15)[0]+.02)
        for i, o in enumerate(ears): o.rotation_euler = Euler((R(90+52*w+6*sin(t*34+i)), 0, 0))
        dirv = (Vector((-.4, -1.2, 1.5))-src).normalized()
        for i, o in enumerate(rings): u = ((t-.5)*1.5+i/5) % 1.; on = 1 if w > .05 and t > .5 else 0; o.location = src+dirv*(.5+3.6*u); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = dirv.to_track_quat('Z', 'Y'); o.scale = ((.45+1.15*u)*on,)*2+((1-u)*on,)
        fall(t); 
        cam.location = (.12-.1*t/4+.015*sin(t*41)*w, -6.7+.35*t/4, 1.35+.012*sin(t*37)*w); aim(cam, (-.12, 0, 1.62))
    return at

# ── 3. 청첩장도 부고장도: 휴대폰을 번쩍, '부고장'에서는 모두 고개를 숙인다
def card_wed(im, d):
    d.rectangle((0, 0, 360, 640), fill='#ffe3ec'); d.rounded_rectangle((34, 120, 326, 520), 26, fill='#ffffff'); f = ImageFont.truetype(JUA, 76); d.text((180, 250), '청첩장', font=f, fill='#f0437f', anchor='mm'); d.ellipse((120, 330, 190, 400), outline='#ffb52e', width=12); d.ellipse((168, 330, 238, 400), outline='#ffb52e', width=12); d.text((180, 460), '결혼해요', font=ImageFont.truetype(JUA, 40), fill='#8a5a68', anchor='mm')
def card_obit(im, d):
    d.rectangle((0, 0, 360, 640), fill='#2a2c33'); d.rounded_rectangle((34, 120, 326, 520), 26, fill='#f4f4f2'); f = ImageFont.truetype(JUA, 76); d.text((180, 250), '부고장', font=f, fill='#23222a', anchor='mm'); d.polygon([(180, 330), (150, 420), (180, 395), (210, 420)], fill='#23222a'); d.ellipse((160, 318, 200, 352), fill='#23222a')
CROWD = [(-1.42, 1.25, 'green', 'gramp', None, 'skin'), (-.82, -.55, 'purple', 'gran', 'hot', 'skin'), (.02, 1.15, 'mint', 'lady', None, 'skinb'), (.82, -.55, 'yel', 'kid', None, 'skin'), (1.42, 1.2, 'jean', 'uncle', None, 'skinb')]
def s3(sc, W, spp):
    base(sc, W, spp); F = [Folk(x, y, c, w, v, sk, rot=-x*8) for x, y, c, w, v, sk in CROWD]; a, b = screen_mat('wed', card_wed), screen_mat('obit', card_obit); P = [(phone(f.b, (0, 0, 0), (0, 0, 0), a, 1.12), phone(f.b, (0, 0, 0), (0, 0, 0), b, 1.12)) for f in F]; fall = snowfall(200, 11)
    cam = camera(sc, (0, -7.4, 1.9), (0, 0, 1.6), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 7.2; cd.dof.aperture_fstop = 4.; __import__('look').rest_all()
    def at(t):
        n = beat(t); T2 = 4*60/BPM                                  # 넷째 박에 '부고장'
        bow_ = ss(t, T2, T2+.22)*(1-ss(t, T2+1.35, T2+1.6))
        for i, f in enumerate(F):
            up = back(t, .10+.07*i, .42+.07*i, 2.) if t > .1+.07*i else 0; up = up*(1-.62*bow_); hop = .16*abs(sin(pi*n))*(1-bow_)*(t < T2)*(up > .5); f.pose(up=(-.05, 1.02*up), op=(.15+.7*abs(sin(pi*n)))*(1-bow_)+.02, hop=hop, tilt=3*sin(pi*n+i)*(1-bow_), nod=34*bow_, blink=.95*bow_, hat=.9*bow_, fwd=(0, .15))
            h = f.hand[1]
            for j, p in enumerate(P[i]): p.location = h+Vector((-.05, -.16, .42)); p.rotation_euler = Euler((R(-4), R(8*sin(n+i)*(1-bow_)), R(-f.rot*.8))); q = 1.72 if (j == 1) == (t >= T2-.02) else 0; p.scale = (q,)*3
        fall(t); cam.location = (-.2+.1*t, -8.0+.15*t, 1.9); aim(cam, (0, 0, 1.72))
    return at

# ── 5·6. 그게 얼마냐 하면 … 삼만 팔천 원부터!
def s5(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.0); F = [Folk(x, y, col, w, v, sk, rot=ro) for x, y, col, w, v, sk, ro in ((-1.55, -.35, 'purple', 'gran', 'hot', 'skin', 52), (1.55, -.35, 'jean', 'uncle', None, 'skinb', -52), (-2.0, .95, 'green', 'gramp', None, 'skin', 38), (2.0, .95, 'mint', 'lady', None, 'skinb', -38))]; kid = Folk(-.72, -1.55, 'yel', 'kid', s=.80, rot=150); d = dog((.78, -1.5, 0), 215, .95, op=.0); scarf(d, (0, -.16, .50)); fall = snowfall(200, 13); T6 = 8*60/BPM
    w1 = word('38,000원부터', 'white', .74, .10, None, (0, -1.55, 3.98), back='hot', grow=.055); cf = confetti(150, 3); cam = camera(sc, (0, -9., 1.9), (0, 0, 1.9), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8; __import__('look').rest_all()
    def at(t):
        n = beat(t); hold = ss(t, .3, .9)*(1-ss(t, T6-.05, T6+.08)); go = t >= T6; u = back(t, T6, T6+.35, 1.8) if go else 0; b2 = abs(sin(pi*n)) if go else 0
        c.stand(0, .35, bob=.10*b2, tilt=(5*sin(pi*n) if go else 3*sin(t*1.7)*hold), twist=(0 if go else 16*sin(t*2.1)*hold), sq=(1+.03*sin(2*pi*n) if go else 1+.05*ss(t, 2.4, 3.4)*(1-ss(t, T6-.05, T6+.05))), up=((-.05+1.1*u, -.05+1.1*u) if go else (.10+.35*hold, .05)), feet=(sin(pi*n) if go else 0)); c.say((.35+.65*b2) if go else (.45*abs(sin(2*pi*n)) if t < .9 else .0), brow=(1 if go else hold))
        for i, f in enumerate(F): f.pose(up=((.95*u,)*2 if go else (.30*hold, .30*hold)), op=(.3+.6*b2 if go else .06*(1-hold)+.0), hop=.24*b2, rot=mix(f.rot, f.rot*.35, u), sq=(1 if go else 1+.05*hold), tilt=(4*sin(pi*n+i) if go else 0), nod=-6*hold, fwd=((0, 0) if go else (.8*hold, .8*hold)))
        kid.pose(up=((.95*u,)*2 if go else (0, 0)), op=.7*b2, hop=.26*b2, nod=-14, rot=150+60*u*0); d.location = (.78, -1.5, ground_h(.78, -1.5)[0]+.02+.14*b2)
        pop(w1, t, T6+.02, 1.+.05*sin(2*pi*n)); w1.rotation_euler = (0, R(-2.5+2*sin(pi*n)), 0); cf(t-T6); fall(t); k = ss(t, .5, 3.7)*(1-ss(t, T6-.03, T6+.16)); cam.location = (0, mix(-9.7, -6.6, k), mix(2.1, 2.0, k)); aim(cam, (0, 0, mix(2.15, 2.18, k))); cd.dof.focus_distance = -cam.location.y-.2
    return at

# ── 7. 다 같이 춤: 착한전국꽃배달
def s7(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.6); F = [Folk(x, y, col, w, v, sk, rot=-x*6, s=s) for x, y, col, w, v, sk, s in ((-1.62, -.05, 'purple', 'gran', 'hot', 'skin', 1.), (1.62, -.05, 'jean', 'uncle', None, 'skinb', 1.), (-1.98, 1.5, 'green', 'gramp', None, 'skin', 1.), (1.98, 1.5, 'mint', 'lady', None, 'skinb', 1.), (-.85, -1.25, 'yel', 'kid', None, 'skin', .80))]; d = dog((.90, -1.2, 0), -12, 1., op=.6); scarf(d, (0, -.16, .50)); fall = snowfall(200, 17)
    L = [word(ch, 'hot' if i % 2 == 0 else 'red', .74, .12, None, (-2.04+.68*i, .3, 4.45), back='white', grow=.05) for i, ch in enumerate('착한전국꽃배달')]; cam = camera(sc, (0, -10.2, 2.0), (0, 0, 2.2), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 10.; cd.dof.aperture_fstop = 3.4; __import__('look').rest_all()
    def at(t):
        n = beat(t); a = .5+.5*sin(pi*n); b2 = abs(sin(pi*n)); c.stand(0, .35, bob=.09*b2, tilt=7*sin(pi*n), twist=6*sin(pi*n/2), sq=1+.03*sin(2*pi*n), up=(.15+.95*a, 1.10-.95*a), feet=sin(pi*n)); c.say(.25+.65*b2, brow=b2)
        for i, f in enumerate(F): f.pose(up=(.05+1.0*a, 1.05-1.0*a), op=.25+.6*b2, hop=.13*b2, tilt=7*sin(pi*n), sq=1+.03*sin(2*pi*n+.4), rot=f.rot+8*sin(pi*n/2))
        d.location = (.90, -1.2, ground_h(.9, -1.2)[0]+.02+.12*b2); d.rotation_euler = (R(-10*b2), 0, R(-12+14*sin(pi*n/2)))
        for i, o in enumerate(L): pop(o, t, .04+i*60/BPM/4); o.location.z = 4.45+.10*sin(2*pi*n/2-i*.7); o.rotation_euler = (0, R(5*sin(pi*n-i*.6)), 0)
        fall(t); k = ss(t, 0, 4.); cam.location = (.7-1.4*k, -10.4+.3*sin(pi*k), 1.95); aim(cam, (0, 0, 2.28))
    return at

# ── 4. 톡으로 보내면 끝: 휴대폰에서 종이비행기가 날아가 이장님 꽃에 콕
def chat(im, d):
    d.rectangle((0, 0, 360, 640), fill='#e8eef6'); d.rectangle((0, 0, 360, 74), fill='#ffffff'); f = lambda n: ImageFont.truetype(JUA, n); d.text((180, 38), '착한전국꽃배달', font=f(34), fill='#23222a', anchor='mm')
    d.rounded_rectangle((24, 104, 250, 176), 26, fill='#ffffff'); d.text((44, 140), '어디로 보낼까요?', font=f(28), fill='#23222a', anchor='lm')
    d.rounded_rectangle((96, 204, 336, 452), 26, fill='#fff3c4'); d.rounded_rectangle((116, 224, 316, 372), 16, fill='#ffffff'); d.text((216, 286), '청첩장', font=f(54), fill='#f0437f', anchor='mm'); d.text((216, 338), '1월 20일 낮 1시', font=f(24), fill='#8a5a68', anchor='mm'); d.text((216, 412), '이대로 부탁해요', font=f(28), fill='#23222a', anchor='mm')
    d.rounded_rectangle((24, 566, 336, 616), 25, fill='#ffffff'); d.polygon([(300, 577), (326, 591), (300, 605), (305, 591)], fill='#f0437f')
def plane(parent=None, s=1.):
    v = [(0, -.55, 0), (-.34, .38, .05), (0, .30, 0), (.34, .38, .05), (0, .34, -.17)]; o = link(mesh('비행기', v, [(0, 2, 1), (0, 3, 2), (0, 4, 2)]), M('white'), smooth=False); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .012; e = empty('비행', parent, (0, 0, 0), scale=s); o.parent = e; return e
def s4(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.3); ph = phone(None, (-1.02, -2.2, 0), (0, 0, 0), screen_mat('chat', chat), 3.1); k = Folk(-1.92, -1.55, 'yel', 'kid', s=.8, rot=48); d = dog((1.62, -.9, 0), -20, .95, op=.4); scarf(d, (0, -.16, .50)); pl = plane(None, .95); dots = [ball('점', .035, 'r_snow', n=10, k=6) for _ in range(14)]; w1 = word('주문 끝!', 'yel', .92, .12, None, (.05, -.4, 4.42), back='red', grow=.06); fall = snowfall(200, 19)
    cam = camera(sc, (0, -9.2, 1.9), (0, 0, 2.), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 8.; cd.dof.aperture_fstop = 4.5; __import__('look').rest_all(); A, B = Vector((-.62, -2.45, 1.05)), Vector((.72, .62, 2.05)); T0, T1 = .75, 1.72
    def path(u): p = A.lerp(B, u); return p+Vector((.75*sin(pi*u), -.9*sin(pi*u), 1.65*sin(pi*u)))
    def at(t):
        n = beat(t); hit = t >= T1; j = back(t, T1, T1+.30, 2.5)-ss(t, T1+.2, T1+.6) if hit else 0; b2 = abs(sin(pi*n))*(1 if t > T1+.35 else .25)
        c.stand(.78, 1.15, bob=.10*b2+.10*max(0, j), tilt=4*sin(pi*n)*(t > T1)-5*max(0, j), rot=-10, up=((.1+.9*ss(t, T1+.2, T1+.45), .1+.9*ss(t, T1+.2, T1+.45)) if hit else (.1, .1))); c.say(.75*b2 if hit else .25, blink=.9*ss(t, T1-.02, T1+.05)*(1-ss(t, T1+.18, T1+.28)), brow=1.)
        ph.location = (-1.02, -2.2, ground_h(-1., -2.2)[0]+1.02+.03*sin(pi*n)); ph.rotation_euler = (R(-3), R(-4+2*sin(pi*n)), R(9)); q = ss(t, T0-.12, T0)*(1-ss(t, T0, T0+.12)); ph.scale = (3.1*(1+.05*q),)*3
        k.pose(up=(.2, .95 if t > T0-.2 else .35), op=.3+.5*b2, hop=.14*b2, rot=48, nod=-10); d.location = (1.62, -.9, ground_h(1.62, -.9)[0]+.02+.08*b2)
        u = clamp((t-T0)/(T1-T0)); u = u*u*(3-2*u); on = t >= T0; p = path(u); pl.location = p; e = (path(min(1, u+.03))-path(max(0, u-.03))); e = e if e.length > 1e-4 else Vector((0, 1, 0)); pl.rotation_mode = 'QUATERNION'; pl.rotation_quaternion = e.normalized().to_track_quat('-Y', 'Z'); pl.scale = (.95*(1 if on else 0),)*3
        for i, o in enumerate(dots): uu = u*(i+.5)/len(dots); o.location = path(uu); o.scale = ((1 if on and t < T1+.45 and uu < u-.05 else 0),)*3
        pop(w1, t, T1+.08, 1.+.04*sin(2*pi*n)); w1.rotation_euler = (0, R(-5+2*sin(pi*n)), 0); fall(t); k2 = ss(t, 0, 3.5); cam.location = (-.15+.3*k2, -9.5+.5*k2, 1.9); aim(cam, (0, 0, 2.18))
    return at

# ── 9. 두 시간에서 네 시간: 작은 지구를 장화로 넘는다. 산, 바다, 도시. 시계 바늘은 2에서 4로
def globe_mat():
    m = bpy.data.materials.new('r_globe'); MATS['r_globe'] = m; m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); tc = N.new('ShaderNodeTexCoord'); ns = N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3.4; ns.inputs['Detail'].default_value = 5.; L.new(tc.outputs['Object'], ns.inputs['Vector'])
    def edge(name, w=.05):
        a = N.new('ShaderNodeAttribute'); a.attribute_name = name; ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(ns.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .55; L.new(a.outputs['Fac'], ad.inputs[2]); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .775-w; r.inputs['From Max'].default_value = .775+w; L.new(ad.outputs[0], r.inputs[0]); return r.outputs[0]
    def mixc(f, a, b_): x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(f, x.inputs['Factor']); [L.new(v, x.inputs[i]) if hasattr(v, 'node') else setattr(x.inputs[i], 'default_value', v) for i, v in ((6, a), (7, b_))]; return x.outputs[2]
    sea, sand, city = edge('sea', .02), edge('sea', .16), edge('city', .03); wv = N.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 7.; L.new(tc.outputs['Object'], wv.inputs['Vector']); deep = N.new('ShaderNodeValToRGB'); e = deep.color_ramp.elements; e[0].position, e[1].position = .35, .68; e[0].color, e[1].color = hexc('#1f74b8'), hexc('#4aa7de'); L.new(wv.outputs[0], deep.inputs[0])
    c = mixc(sand, (.83, .87, .94, 1), hexc('#e8d3a0')); c = mixc(sea, c, deep.outputs[0]); c = mixc(city, c, hexc('#a7a6a8')); L.new(c, b.inputs['Base Color']); ro = N.new('ShaderNodeMapRange'); ro.inputs['To Min'].default_value = .62; ro.inputs['To Max'].default_value = .16; L.new(sea, ro.inputs[0]); L.new(ro.outputs[0], b.inputs['Roughness'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .05; L.new(wv.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m
def s9(sc, W, spp):
    sky(sc, float(os.environ['TURN'])); setup2(sc, W, W*16//9, spp, float(os.environ.get('EXP', .75))); RR = 3.0; w = empty('지구', None, (0, 0, -1.02)); q = random.Random(4)
    plain('r_sea', '#2f86c8', .18, 0., .10, 2.4, coat=.6, bump=.5); plain('r_city', '#c9c4bb', .85); plain('r_win', '#ffd98a', .3); emit('r_win', 1.1); plain('r_rock', '#7d8894', .85)
    v, f, mi = [], [], []; n1, n2 = 144, 72
    for j in range(n2+1):
        th = pi*j/n2
        for i in range(n1): a = 2*pi*i/n1; dx, dy, dz = cos(th), sin(th)*sin(a), sin(th)*cos(a); hh = .05*N3(dx*3, dy*3, dz*3); v.append(((RR+hh)*dx, (RR+hh)*dy, (RR+hh)*dz))
    for j in range(n2):
        for i in range(n1): f.append((j*n1+i, j*n1+(i+1) % n1, (j+1)*n1+(i+1) % n1, (j+1)*n1+i)); a = 360*(i+.5)/n1; e = 9*N3(j*.18, i*.12, 3.); mi.append(0)
    globe_mat(); o = mesh('지구', v, f); band = lambda a, p, q: ss(a, p-7, p+7)*(1-ss(a, q-7, q+7)); A_ = [360*i/n1 for i in range(n1)]
    for nm, p0, p1 in (('sea', 116, 214), ('city', 228, 320)): at_ = o.data.attributes.new(nm, 'FLOAT', 'POINT'); at_.data.foreach_set('value', [band(a, p0, p1) for _ in range(n2+1) for a in A_])
    link(o, 'r_globe', parent=w); o.data.shade_smooth()
    def on(a, x, h=0.): r_ = (RR*RR-x*x)**.5; e = empty('자리', w, (x, sin(R(a))*(r_+h), cos(R(a))*(r_+h))); e.rotation_euler = Euler((R(-a), R(math.degrees(math.asin(x/RR))), 0), 'XYZ'); return e
    for a, x, h, r_ in ((42, -1.35, 1.7, .95), (62, 1.45, 1.5, .85), (80, -1.5, 1.3, .8), (24, 1.7, 1.1, .7)):          # 눈 산
        e = on(a, x, -.12); lathe('산', [(r_, 0), (r_*.72, h*.30), (r_*.40, h*.66), (r_*.14, h*.92), (0, h)], 'r_rock', n=26, parent=e, cap=False); lathe('산눈', [(r_*.90, h*.13), (r_*.76, h*.31), (r_*.44, h*.67), (r_*.17, h*.93), (0, h*1.03)], 'r_snow', n=26, parent=e, cap=False)
    for _ in range(26):
        a, x = q.uniform(8, 100), q.choice((-1, 1))*q.uniform(.75, 2.0); e = on(a, x, -.03); s = q.uniform(.7, 1.2); tube('나무줄', [(0, 0, 0), (0, 0, .16*s)], .03, 'r_bark', n=6, seg=3, parent=e); [lathe('솔', [((.20-.05*i)*s, 0), (.0, .22*s)], M('leafd'), n=12, parent=e, loc=(0, 0, (.12+.13*i)*s), cap=False) for i in range(3)]; ball('솔눈', .07*s, 'r_snow', (1, 1, .7), n=10, k=6, parent=e, loc=(0, 0, .60*s))
    for a, x, s, c in ((150, -1.15, 1., 'red'), (186, 1.25, .9, 'yel'), (172, -1.75, .7, 'white')):                 # 배
        e = on(a, x, -.02); prism('배', [(-.42, .16), (-.30, 0), (.30, 0), (.46, .16)], .28*s, M(c), bevel=.03, parent=e, loc=(0, 0, .0), rot=(90, 0, 90), scale=s); rbox('선실', (.17*s, .22*s, .17*s), 'white', .03, 2, parent=e, loc=(0, .04, .25*s)); cyl('굴뚝', .035*s, .16*s, M('navy'), parent=e, loc=(0, .06, .40*s))
    e = on(133, 1.55, -.03); lathe('등대', [(.19, 0), (.12, .85)], M('white'), n=20, parent=e); [lathe('띠', [(.176-.018*i, .18+.24*i), (.165-.018*i, .30+.24*i)], M('red'), n=20, parent=e, cap=False) for i in range(3)]; ball('등불', .11, 'r_win', parent=e, loc=(0, 0, .95)); lathe('갓', [(.15, 1.02), (0, 1.17)], M('red'), n=20, parent=e)
    for _ in range(30):                                                                                             # 도시
        a, x = q.uniform(232, 314), q.choice((-1, 1))*q.uniform(.72, 2.05); h = q.uniform(.45, 1.35)*(1 if abs(x) < 1.6 else .7); wd = q.uniform(.24, .38); e = on(a, x, -.06); box('빌딩', (wd, wd, h), 'r_city' if q.random() < .6 else M(q.choice(('blue', 'mint', 'orange', 'cream'))), bevel=.015, parent=e, loc=(0, 0, h/2)); [box('창', (.045, .008, .055), 'r_win', bevel=0, parent=e, loc=((i-.5)*.13, s_*(wd/2+.004), .14+.14*j)) for j in range(int(h/.15)-1) for i in range(2) for s_ in (-1, 1)]; box('옥상눈', (wd*.96, wd*.96, .05), 'r_snow', bevel=.02, parent=e, loc=(0, 0, h+.02))
    c = Boss(mic=False, op=.4, arm=(.3, .3)); hold = empty('이장자리', None, (0, 0, 0), scale=.80); c.r.parent = hold; ck = empty('시계', None, (-1.18, .9, 5.45)); cyl('판', .98, .16, M('white'), n=64, parent=ck, rot=(90, 0, 0)); torus('테', .98, .10, M('green'), n=64, k=14, parent=ck, rot=(90, 0, 0), loc=(0, -.05, 0))
    for i in range(12): a = 2*pi*i/12; big = i % 3 == 0; box('눈금', (.07 if big else .04, .03, .18 if big else .10), M('dark'), bevel=.01, parent=ck, loc=(.78*sin(a), -.10, .78*cos(a)), rot=(0, math.degrees(a), 0))
    H, Mi = empty('시침', ck, (0, -.13, 0)), empty('분침', ck, (0, -.16, 0)); rbox('h', (.12, .04, .50), 'hot', .02, 2, parent=H, loc=(0, 0, .22)); rbox('m', (.07, .035, .74), 'black', .02, 2, parent=Mi, loc=(0, 0, .32)); ball('축', .08, M('yel'), parent=ck, loc=(0, -.17, 0)); w1 = word('2~4시간', 'white', 1.0, .12, None, (0, -3.55, .55), back='hot', grow=.055); fall = snowfall(170, 21)
    cam = camera(sc, (0, -10., 2.6), (0, 0, 2.2), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 9.6; cd.dof.aperture_fstop = 5.6; __import__('look').rest_all(); g0 = real.ground_h
    def at(t):
        n = beat(t); a = 18+72*t; w.rotation_euler = (R(a), 0, 0); import walk; walk.ground_h = lambda x, y: (0., 0.); c.pose(0, n, amp=1.15); walk.ground_h = g0; hold.location = (0, -.05, RR-1.02+.0); c.say(.2+.6*abs(sin(pi*n)), brow=1.); k = ss(t, .35, 3.1); H.rotation_euler = (0, R(60+60*k), 0); Mi.rotation_euler = (0, R(720*k), 0); ck.rotation_euler = (0, R(3*sin(pi*n)), 0)
        pop(w1, t, 1.2, 1.+.04*sin(2*pi*n)); w1.rotation_euler = (0, R(-3+2*sin(pi*n)), 0); fall(t); cam.location = (.5-1.*ss(t, 0, 4), -10.6, 2.9); aim(cam, (0, 0, 2.75))
    return at

# ── 10. 전국 당일 직배송: 식장 문이 활짝 열리고 이장님이 서 있다
def couple(x=1.45, y=.2):
    b = Folk(-x, y, 'white', 'lady', rot=14); g = Folk(x, y, 'black', 'uncle', rot=-14, skin='skinb')
    m = plain('r_veil', '#ffffff', .8, bump=0.); next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = .42; lathe('면사포', [(.12, .62), (.44, .52), (.56, .20), (.62, -.35), (.70, -.75)], 'r_veil', n=40, parent=b.neck, loc=(0, .16, .30), cap=False, scale=(1, .82, 1)); lathe('치마', [(.44, .34), (.52, .12), (.66, -.12), (.72, -.20)], M('white'), n=40, parent=b.b, loc=(0, 0, .02), cap=False, scale=(1, .84, 1))
    for i in range(9): a = pi*(i+.5)/9; put(flower_mesh('white' if i % 2 else 'pink', 'yel'), b.neck, (.40*cos(a), -.10-.18*sin(a), .79), (cos(a)*.3, -.5, .8), i, .34)
    for i in range(7): put(flower_mesh('pink' if i % 2 else 'white', 'yel'), b.b, (.16*cos(i*2.4)*(i > 0), -.62, .42+.15*sin(i*2.4)*(i > 0)), (0, -1, .2), i, .40)
    rbox('셔츠', (.30, .05, .44), 'white', .02, 2, parent=g.b, loc=(0, -.325, .42)); [ball('나비', 1., M('red'), (.10, .045, .065), parent=g.b, loc=(s*.085, -.37, .58)) for s in (-1, 1)]; ball('나비가운데', .04, M('red'), parent=g.b, loc=(0, -.385, .58)); return b, g
def hall(sc):
    """식장: 크림색 주름 휘장, 꽃 아치, 반짝이는 바닥"""
    plain('r_floor', '#efe2cf', .12, 0., .05, 1.2, coat=.6, bump=.02); plain('r_drape', '#f7e6e2', .9, 0., .04, 1.); plain('r_gold', '#d9a441', .25, .9, .05); link(mesh('바닥', [(-7, -9, 0), (7, -9, 0), (7, 6, 0), (-7, 6, 0)], [(0, 1, 2, 3)]), 'r_floor'); v, f = [], []; N = 260
    for i in range(N+1): x = -7+14*i/N; y = 4.2+.16*sin(i*.62)+.05*sin(i*1.7); v += [(x, y, 0), (x, y, 12.)]
    for i in range(N): f.append((2*i, 2*i+2, 2*i+3, 2*i+1))
    link(mesh('휘장', v, f), 'r_drape'); box('융단', (2.3, 13, .02), M('hot'), bevel=0, loc=(0, -2, .012))
    q = random.Random(6)
    for i in range(150):
        a = pi*i/149; R1 = 2.55+q.uniform(-.16, .16); put(flower_mesh(*q.choice([('white', 'yel'), ('pink', 'yel'), ('hot', 'yel'), ('white', 'yel')])), None, (R1*cos(a), 1.9+q.uniform(-.25, .1), 1.75+R1*sin(a)*1.02), (cos(a)*.5+q.uniform(-.3, .3), -1, sin(a)*.4), q.uniform(0, 6), q.uniform(.6, 1.)) if a > 0 else None
        if i % 5 == 0: put(leaf_mesh(), None, (R1*cos(a)*1.05, 2.0, 1.75+R1*sin(a)*1.06), (0, -1, 0), a, 1.1)
    for s_ in (-1, 1):
        for j in range(26): put(flower_mesh(*q.choice([('white', 'yel'), ('pink', 'yel')])), None, (s_*2.55+q.uniform(-.2, .2), 1.8+q.uniform(-.2, .1), .1+1.65*j/25), (s_*.2, -1, .1), q.uniform(0, 6), q.uniform(.55, .9))
        for y in (-3.6, -1.6, .4): cyl('화병대', .09, .95, 'r_gold', loc=(s_*2.05, y, .47)); [put(flower_mesh(*q.choice([('white', 'yel'), ('pink', 'yel')])), None, (s_*2.05+.17*cos(k*2.4), y+.17*sin(k*2.4), 1.05+.10*(k % 3)), (cos(k*2.4)*.6, sin(k*2.4)*.6-.4, .8), k, .5) for k in range(9)]
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = hexc('#ffe9d2'); bg.inputs[1].default_value = .55; light('key', 'AREA', 620, '#ffe6c4', 4., (-3.5, -6.5, 6.5), (0, .5, 1.6)); light('fill', 'AREA', 220, '#ffd9e6', 5., (4.5, -5, 4.), (0, .5, 1.5)); light('back', 'AREA', 420, '#fff4dd', 3., (0, 3.4, 7.), (0, .6, 1.8))
def s10(sc, W, spp):
    hall(sc); setup2(sc, W, W*16//9, spp, float(os.environ.get('EXP', .35))); c = Boss(mic=False, op=.7); b, g = couple(); D = []
    for s_ in (-1, 1):                                                       # 큰 문 두 짝
        h = empty('경첩', None, (s_*2.36, -4.2, 0)); rbox('문', (2.34, .14, 6.2), 'cream', .03, 2, parent=h, loc=(-s_*1.17, 0, 3.1)); [rbox('문살', (1.7, .06, hh), 'white', .03, 2, parent=h, loc=(-s_*1.17, -.08, z)) for z, hh in ((1.25, 1.7), (3.9, 2.9))]; [box('금테', (1.78, .03, .05), 'r_gold', bevel=.005, parent=h, loc=(-s_*1.17, -.10, z)) for z in (.36, 2.14, 2.41, 5.39)]; tube('손잡이', [(-s_*2.16, -.16, 1.5), (-s_*2.16, -.26, 1.65), (-s_*2.16, -.26, 2.35), (-s_*2.16, -.16, 2.5)], .04, 'r_gold', n=12, seg=16, parent=h); D.append((s_, h))
    w1 = word('전국 당일 직배송', 'hot', .66, .12, None, (0, -.9, 4.55), back='white', grow=.06); cf = confetti(170, 8, 2.6, (-3., 2.), 6.); cam = camera(sc, (0, -11., 2.), (0, 0, 2.2), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.; __import__('look').rest_all(); g0 = real.ground_h; import actors, walk; T0 = .42
    def at(t):
        for m_ in (actors, walk, sys.modules[__name__]): m_.ground_h = lambda x, y: (0., 0.)
        n = beat(t); o = back(t, T0, T0+.62, 1.1); go = t > T0+.35; b2 = abs(sin(pi*n))*(1 if go else 0); u = ss(t, T0+.35, T0+.62)
        for s_, h in D: h.rotation_euler = (0, 0, R(-s_*112*o))
        c.stand(0, .75, bob=.09*b2, tilt=5*sin(pi*n)*u, up=(.1+.95*u, .1+.95*u), feet=sin(pi*n)*u, sq=1+.03*sin(2*pi*n)*u); c.say(.25+.6*b2, brow=1); b.pose(up=(.6*u, .10), op=.25+.5*b2, hop=.10*b2, tilt=3*sin(pi*n), fwd=(0, .6)); g.pose(up=(.05, .95*u), op=.25+.6*b2, hop=.13*b2, tilt=4*sin(pi*n))
        pop(w1, t, T0+.66, 1.+.04*sin(2*pi*n)); w1.rotation_euler = (0, R(-2+2*sin(pi*n)), 0); cf(t-T0-.55); k = ss(t, .35, 1.7); cam.location = (0, mix(-11.4, -9.0, k), 2.0); aim(cam, (0, 0, mix(2.45, 2.40, k))); cd.dof.focus_distance = -cam.location.y+.3
    return at

# ── 11. 마지막 떼창: 이름, 값, 번호가 한 줄씩
def s11(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.6); b, g = couple(1.52, -.15); F = [Folk(x, y, col, w, v, sk, rot=-x*6, s=s) for x, y, col, w, v, sk, s in ((-1.95, 1.35, 'purple', 'gran', 'hot', 'skin', 1.), (1.95, 1.35, 'green', 'gramp', None, 'skin', 1.), (-.80, -1.45, 'yel', 'kid', None, 'skin', .80))]; d = dog((.85, -1.4, 0), -12, 1., op=.6); scarf(d, (0, -.16, .50)); fall = snowfall(200, 23); L = [word('착한전국꽃배달', 'hot', .92, .12, None, (0, .2, 6.35), back='white', grow=.05), word('38,000원부터', 'white', .92, .12, None, (0, .2, 5.28), back='hot', grow=.055), word('1688-8934', 'yel', 1.12, .12, None, (0, .2, 4.12), back='red', grow=.055)]
    cf = confetti(170, 12); cam = camera(sc, (0, -11., 2.0), (0, 0, 2.6), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 10.6; cd.dof.aperture_fstop = 4.; __import__('look').rest_all(); STEP = 4*60/BPM; E = [b, g]+F
    def at(t):
        n = beat(t); a = .5+.5*sin(pi*n); b2 = abs(sin(pi*n)); c.stand(0, .55, bob=.09*b2, tilt=6*sin(pi*n), sq=1+.03*sin(2*pi*n), up=(.15+.95*a, 1.10-.95*a), feet=sin(pi*n)); c.say(.25+.65*b2, brow=b2)
        for i, f in enumerate(E): f.pose(up=(.05+1.0*a, 1.05-1.0*a), op=.25+.6*b2, hop=.13*b2, tilt=6*sin(pi*n), sq=1+.03*sin(2*pi*n+.4), rot=f.rot+6*sin(pi*n/2))
        d.location = (.85, -1.4, ground_h(.85, -1.4)[0]+.02+.12*b2); d.rotation_euler = (R(-10*b2), 0, R(-12+14*sin(pi*n/2)))
        for i, o in enumerate(L): pop(o, t, .05+i*STEP, 1.+.045*sin(2*pi*n-i)); o.rotation_euler = (0, R(1.6*sin(pi*n-i)), 0)
        cf(t-2*STEP-.05); fall(t); k = ss(t, 0, 7.); cam.location = (-.6+1.2*k, -12.2+.8*k, 1.95); aim(cam, (0, 0, 3.05))
    return at

# ── 12. 이상, 방송 끝! …아이고 허리야 (마이크 켜져 있어요!)
def s12(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.3); F = [Folk(-1.62, .5, 'purple', 'gran', 'hot', rot=26), Folk(1.66, .55, 'jean', 'uncle', skin='skinb', rot=-26)]; d = dog((1.12, -1.25, 0), -30, 1., op=.0); scarf(d, (0, -.16, .50)); fall = snowfall(190, 29); plain('r_led', '#ff3020', .3); emit('r_led', 6., '#ff3020'); g = lambda x, y: ground_h(x, y)[0]
    ms = empty('마이크대', None, (-.98, -2.5, g(-.98, -2.5))); lathe('받침', [(.24, 0), (.24, .05), (.05, .08)], M('dark'), n=32, parent=ms); cyl('대', .025, 1.25, 'r_alu', parent=ms, loc=(0, 0, .66)); h = empty('머리', ms, (0, 0, 1.32), (-28, 0, 0)); lathe('몸', [(.05, -.20), (.075, .0), (.085, .06)], M('dark'), n=24, parent=h); ball('망', .115, 'r_alu', (1, 1, 1.1), parent=h, loc=(0, 0, .15)); led = ball('불', .034, 'r_led', parent=h, loc=(0, -.085, -.04)); ch = place('plastic_monobloc_chair_01', None, (.05, .75, g(.05, .75)-.02), (0, 0, 0), 2.0); sg = empty('표시', None, (-.98, -2.45, 2.0), scale=.88); rbox('판', (1.18, .06, .40), 'dark', .06, 3, parent=sg)
    def onair(im, d): im.paste('#e5372f', (0, 0, 360, 640)); d.ellipse((28, 285, 98, 355), fill='#ffffff'); d.text((222, 322), '방송 중', font=ImageFont.truetype(JUA, 74), fill='#ffffff', anchor='mm')
    mt = screen_mat('onair', onair); v = [(-.55, -.034, -.165), (.55, -.034, -.165), (.55, -.034, .165), (-.55, -.034, .165)]; me = bpy.data.meshes.new('판그림'); me.from_pydata(v, [], [(0, 1, 2, 3)]); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [0, .42, 1, .42, 1, .58, 0, .58]); me.update(); link(bpy.data.objects.new('판그림', me), mt, parent=sg, smooth=False)
    cam = camera(sc, (0, -8.6, 1.7), (0, 0, 1.9), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 8.; cd.dof.aperture_fstop = 5.; __import__('look').rest_all()
    def at(t):
        s_ = ss(t, .95, 1.35); ow = ss(t, 1.35, 1.6); n = beat(t); wake = ss(t, 2.05, 2.2); z0 = g(0, .55)+.015
        c.stand(0, .55, z=z0+.0, bob=-.16*s_+.03*sin(t*22)*ow*(1-wake), lean=mix(0, 9, ow)*(1-wake), tilt=mix(0, 6, ow)*(1-wake), sq=1-.05*s_+.05*back(t, 2.05, 2.3)*(t > 2.05), up=(mix(.95*ss(t, 0, .2)*(1-ss(t, .7, 1.)), .02, s_), mix(.1, .02, s_))); c.say((.7*abs(sin(2*pi*n)) if t < .9 else (.55+.2*sin(t*20))*ow*(1-wake)+.9*wake), blink=.95*ow*(1-wake), brow=-1.*ow*(1-wake)+1.4*wake)
        for i, f in enumerate(F): k = ss(t, 1.5+.1*i, 1.75+.1*i); f.pose(up=(.0+.55*k*(i == 1), .55*k*(i == 0)), op=.1+.7*k*abs(sin(t*9)), rot=f.rot+(-14 if i == 0 else 14)*k*-1, nod=4*k, fwd=(.6*k, .6*k), hop=.10*abs(sin(t*9))*k)
        d.location = (1.12, -1.25, g(1.12, -1.25)+.02); d.rotation_euler = (0, 0, R(-30+30*ss(t, 1.55, 1.8))); on = (int(t*4) % 2 == 0) or t > 1.4; sg.scale = ((1 if on else .94),)*3; sg.rotation_euler = (0, R(2*sin(t*5)), 0); led.scale = (1.3 if on else .6,)*3; fall(t); k = ss(t, 1.4, 2.3); cam.location = (-.1, mix(-8.9, -7.6, k), 1.75); aim(cam, (0, 0, mix(1.85, 1.95, k)))
    return at
SHOTS = dict(s2=s2, s3=s3, s4=s4, s5=s5, s7=s7, s9=s9, s10=s10, s11=s11, s12=s12)
import walk as _w, board as _b
SHOTS.update(s1=_w.shot, s8=_b.shot)
if __name__ == '__main__': run(SHOTS[sys.argv[1]], sys.argv[1:])
