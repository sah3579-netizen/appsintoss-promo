"""마지막 판 장면들(진짜 노래 박자). python3 final.py 장면 폴더 폭 spp 시작 끝 [간격]   FPS와 SONG=1을 환경 변수로"""
import os; os.environ["SONG"] = "1"
from scenes import *
from scenes import _w, _b
def f3(sc, W, spp):
    base(sc, W, spp); F = [Folk(x, y, c, w, v, sk, rot=-x*8) for x, y, c, w, v, sk in CROWD]; a, b = screen_mat('wed', card_wed), screen_mat('obit', card_obit); P = [(phone(f.b, (0, 0, 0), (0, 0, 0), a, 1.12), phone(f.b, (0, 0, 0), (0, 0, 0), b, 1.12)) for f in F]; fall = snowfall(200, 11)
    cam = camera(sc, (0, -7.4, 1.9), (0, 0, 1.6), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 7.2; cd.dof.aperture_fstop = 4.; __import__('look').rest_all()
    def at(t):
        n = beat(t); T2 = 2*60/BPM                                  # 넷째 박에 '부고장'
        bow_ = ss(t, T2, T2+.20)
        for i, f in enumerate(F):
            up = back(t, .02+.035*i, .27+.035*i, 2.) if t > .02+.035*i else 0; up = up*(1-.62*bow_); hop = .16*abs(sin(pi*n))*(1-bow_)*(t < T2)*(up > .5); f.pose(up=(-.05, 1.02*up), op=(.15+.7*abs(sin(pi*n)))*(1-bow_)+.02, hop=hop, tilt=3*sin(pi*n+i)*(1-bow_), nod=34*bow_, blink=.95*bow_, hat=.9*bow_, fwd=(0, .15))
            h = f.hand[1]
            for j, p in enumerate(P[i]): p.location = h+Vector((-.05, -.16, .42)); p.rotation_euler = Euler((R(-4), R(8*sin(n+i)*(1-bow_)), R(-f.rot*.8))); q = 1.72 if (j == 1) == (t >= T2-.02) else 0; p.scale = (q,)*3
        fall(t); cam.location = (-.2+.1*t, -8.0+.15*t, 1.9); aim(cam, (0, 0, 1.72))
    return at

# ── 5·6. 그게 얼마냐 하면 … 삼만 팔천 원부터!
def f4(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.3); ph = phone(None, (-1.02, -2.2, 0), (0, 0, 0), screen_mat('chat', chat), 3.1); k = Folk(-1.92, -1.55, 'yel', 'kid', s=.8, rot=48); d = dog((1.62, -.9, 0), -20, .95, op=.4); scarf(d, (0, -.16, .50)); pl = plane(None, .95); dots = [ball('점', .035, 'r_snow', n=10, k=6) for _ in range(14)]; w1 = word('주문 끝!', 'yel', .92, .12, None, (.05, -.4, 4.42), back='red', grow=.06); fall = snowfall(200, 19)
    cam = camera(sc, (0, -9.2, 1.9), (0, 0, 2.), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 8.; cd.dof.aperture_fstop = 4.5; __import__('look').rest_all(); A, B = Vector((-.62, -2.45, 1.05)), Vector((.72, .62, 2.05)); T0, T1 = .26, .92
    def path(u): p = A.lerp(B, u); return p+Vector((.75*sin(pi*u), -.9*sin(pi*u), 1.65*sin(pi*u)))
    def at(t):
        n = beat(t); hit = t >= T1; j = back(t, T1, T1+.30, 2.5)-ss(t, T1+.2, T1+.6) if hit else 0; b2 = abs(sin(pi*n))*(1 if t > T1+.35 else .25)
        c.stand(.78, 1.15, bob=.10*b2+.10*max(0, j), tilt=4*sin(pi*n)*(t > T1)-5*max(0, j), rot=-10, up=((.1+.9*ss(t, T1+.2, T1+.45), .1+.9*ss(t, T1+.2, T1+.45)) if hit else (.1, .1))); c.say(.75*b2 if hit else .25, blink=.9*ss(t, T1-.02, T1+.05)*(1-ss(t, T1+.18, T1+.28)), brow=1.)
        ph.location = (-1.02, -2.2, ground_h(-1., -2.2)[0]+1.02+.03*sin(pi*n)); ph.rotation_euler = (R(-3), R(-4+2*sin(pi*n)), R(9)); q = ss(t, T0-.12, T0)*(1-ss(t, T0, T0+.12)); ph.scale = (3.1*(1+.05*q),)*3
        k.pose(up=(.2, .95 if t > T0-.2 else .35), op=.3+.5*b2, hop=.14*b2, rot=48, nod=-10); d.location = (1.62, -.9, ground_h(1.62, -.9)[0]+.02+.08*b2)
        u = clamp((t-T0)/(T1-T0)); u = u*u*(3-2*u); on = t >= T0; p = path(u); pl.location = p; e = (path(min(1, u+.03))-path(max(0, u-.03))); e = e if e.length > 1e-4 else Vector((0, 1, 0)); pl.rotation_mode = 'QUATERNION'; pl.rotation_quaternion = e.normalized().to_track_quat('-Y', 'Z'); pl.scale = (.95*(1 if on else 0),)*3
        for i, o in enumerate(dots): uu = u*(i+.5)/len(dots); o.location = path(uu); o.scale = ((1 if on and t < T1+.45 and uu < u-.05 else 0),)*3
        pop(w1, t, T1+.08, 1.+.04*sin(2*pi*n)); w1.rotation_euler = (0, R(-5+2*sin(pi*n)), 0); fall(t); k2 = ss(t, 0, 1.95); cam.location = (-.15+.3*k2, -9.5+.5*k2, 1.9); aim(cam, (0, 0, 2.18))
    return at

def f5(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.0); F = [Folk(x, y, col, w, v, sk, rot=ro) for x, y, col, w, v, sk, ro in ((-1.55, -.35, 'purple', 'gran', 'hot', 'skin', 52), (1.55, -.35, 'jean', 'uncle', None, 'skinb', -52), (-2.0, .95, 'green', 'gramp', None, 'skin', 38), (2.0, .95, 'mint', 'lady', None, 'skinb', -38))]; kid = Folk(-.72, -1.55, 'yel', 'kid', s=.80, rot=150); d = dog((.78, -1.5, 0), 215, .95, op=.0); scarf(d, (0, -.16, .50)); fall = snowfall(200, 13); T6 = 4*60/BPM; TG = 9.5*60/BPM; T8 = 8*60/BPM; cf2 = confetti(150, 41)
    w1 = word('38,000원부터', 'white', .64, .10, None, (0, -1.55, 3.98), back='hot', grow=.055); cf = confetti(150, 3); cam = camera(sc, (0, -9., 1.9), (0, 0, 1.9), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.8; __import__('look').rest_all()
    def at(t):
        n = beat(min(t, TG)); frz = t >= TG; ask = ss(t, 1.0, 1.08)*(1-ss(t, 1.45, 1.55)); hat = 2.4*back(t, TG, TG+.32, 1.6) if frz else 0; fl = ss(t, TG+.02, TG+.80); hold = ss(t, .08, .35)*(1-ss(t, T6-.05, T6+.08)); go = t >= T6; u = back(t, T6, T6+.35, 1.8) if go else 0; b2 = abs(sin(pi*n)) if go else 0
        c.stand(0, .35, bob=.10*b2, tilt=(5*sin(pi*n) if go else 3*sin(t*1.7)*hold), twist=(0 if go else 16*sin(t*2.1)*hold), sq=(1+.03*sin(2*pi*n) if go else 1+.05*ss(t, 1.1, 1.75)*(1-ss(t, T6-.05, T6+.05))), up=((-.05+1.1*u, -.05+1.1*u) if go else (.10+.35*hold, .05)), feet=(sin(pi*n) if go else 0)); c.say((.35+.65*b2) if go else (.45*abs(sin(2*pi*n)) if t < .9 else .0), brow=(1 if go else hold))
        for i, f in enumerate(F): f.pose(up=((.95*u,)*2 if go else (.30*hold, .30*hold)), op=(.3+.6*b2 if go else .06*(1-hold)+.75*ask*(.55+.45*sin(t*30))), hop=.24*b2, rot=mix(f.rot, f.rot*.35, u), sq=(1 if go else 1+.05*hold), tilt=(4*sin(pi*n+i) if go else 0), nod=-6*hold, fwd=((0, 0) if go else (.8*hold, .8*hold)), hat=hat*(i != 0))
        kid.pose(up=((.95*u,)*2 if go else (0, 0)), op=.7*b2, hop=.26*b2, nod=-14, rot=150, hat=hat); d.location = (.78, -1.5, ground_h(.78, -1.5)[0]+.02+.14*b2*(not frz)+1.15*sin(pi*fl)+.42*(1-cos(2*pi*fl))); d.rotation_euler = (R(-360*fl), 0, R(215))
        pop(w1, t, T6+.02, 1.+.05*sin(2*pi*beat(t))+(.10*math.exp(-5*(t-T8-.12))*cos(14*(t-T8-.12)) if t > T8+.12 else 0)); w1.rotation_euler = (0, R(-2.5+2*sin(pi*n)), 0); cf(t-T6); cf2(t-T8-.10); fall(t); k = ss(t, .12, 1.8)*(1-ss(t, T6-.03, T6+.16)); cam.location = (0, mix(-9.7, -6.6, k), mix(2.1, 2.0, k)); aim(cam, (0, 0, mix(2.15, 2.18, k))); cd.dof.focus_distance = -cam.location.y-.2
    return at

# ── 7. 다 같이 춤: 착한전국꽃배달
W7 = [.08, .25, .60, .76, 1.00, 1.14, 1.28]
def f7(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.6); F = [Folk(x, y, col, w, v, sk, rot=-x*6, s=s) for x, y, col, w, v, sk, s in ((-1.62, -.05, 'purple', 'gran', 'hot', 'skin', 1.), (1.62, -.05, 'jean', 'uncle', None, 'skinb', 1.), (-1.98, 1.5, 'green', 'gramp', None, 'skin', 1.), (1.98, 1.5, 'mint', 'lady', None, 'skinb', 1.), (-.85, -1.25, 'yel', 'kid', None, 'skin', .80))]; d = dog((.90, -1.2, 0), -12, 1., op=.6); scarf(d, (0, -.16, .50)); fall = snowfall(200, 17)
    L = [word(ch, 'hot' if i % 2 == 0 else 'red', .74, .12, None, (-2.04+.68*i, .3, 4.45), back='white', grow=.05) for i, ch in enumerate('착한전국꽃배달')]; cam = camera(sc, (0, -10.2, 2.0), (0, 0, 2.2), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 10.; cd.dof.aperture_fstop = 3.4; __import__('look').rest_all()
    def at(t):
        n = beat(t); a = .5+.5*sin(pi*n); b2 = abs(sin(pi*n)); c.stand(0, .35, bob=.09*b2, tilt=7*sin(pi*n), twist=6*sin(pi*n/2), sq=1+.03*sin(2*pi*n), up=(.15+.95*a, 1.10-.95*a), feet=sin(pi*n)); c.say(.25+.65*b2, brow=b2)
        for i, f in enumerate(F): f.pose(up=(.05+1.0*a, 1.05-1.0*a), op=.25+.6*b2, hop=.13*b2, tilt=7*sin(pi*n), sq=1+.03*sin(2*pi*n+.4), rot=f.rot+8*sin(pi*n/2))
        d.location = (.90, -1.2, ground_h(.9, -1.2)[0]+.02+.12*b2); d.rotation_euler = (R(-10*b2), 0, R(-12+14*sin(pi*n/2)))
        for i, o in enumerate(L): pop(o, t, W7[i], 1.+.30*max(0, 1-abs(t-(4*60/BPM+W7[i])-.09)/.13)); o.location.z = 4.45+.10*sin(2*pi*n/2-i*.7); o.rotation_euler = (0, R(5*sin(pi*n-i*.6)), 0)
        fall(t); k = ss(t, 0, 4.); cam.location = (.7-1.4*k, -10.4+.3*sin(pi*k), 1.95); aim(cam, (0, 0, 2.28))
    return at


# ── 이장님 출발!: 제자리에서 발을 구르다가 화면으로 달려들어 꽃으로 가득 채운다
def fr(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.8, arm=(.30, .30)); d = dog((1.25, 0, 0), 0, .95, op=.8); scarf(d, (0, -.16, .50)); fall = snowfall(220, 31); q = random.Random(9); PT = []
    for i in range(70): m = bpy.data.meshes.new('pt'); r_ = .075; m.from_pydata([(r_*cos(k*pi/4), 0, r_*1.3*sin(k*pi/4)) for k in range(8)], [], [tuple(range(8))]); m.materials.append(MATS[M(q.choice(('pink', 'hot', 'white', 'orange')))]); o = bpy.data.objects.new('pt', m); kit.COL.objects.link(o); PT.append((o, .95+2.4*i/70, q.uniform(-.8, .8), q.uniform(.6, 2.5), q.uniform(-.7, .7), q.uniform(0, 6.3), q.uniform(3, 9)))
    PF = [(ball('눈가루', .12, 'r_snow', (1, 1, .8), n=14, k=8), q.uniform(-.7, .7), q.uniform(0, 1), q.uniform(.5, 1.2)) for _ in range(26)]
    cam = camera(sc, (-.15, -6.9, 1.05), (0, 0, 1.55), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.aperture_fstop = 3.2; __import__('look').rest_all(); TG = 2*60/BPM; Y0 = 4.3; CY = -6.9
    def Y(t): u = max(0, t-TG); return max(CY+1.28, Y0-1.42*u*u-.25*u)
    def PH(t): return t*6.2 if t < TG else TG*6.2+(Y0-Y(t))/.46*.62+(t-TG)*1.5
    def at(t):
        y = Y(t); go = t >= TG; ph = PH(t); c.pose(y, ph, amp=1.35); le = 9*ss(t, .1, .5)+7*ss(t, TG, TG+.35); c.r.rotation_euler = (R(le), 0, c.r.rotation_euler[2]); c.say(.35+.6*abs(sin(t*9)), brow=1.)
        yd = max(CY+.4, y-1.05); hp = abs(sin(ph*pi*.5)); d.location = (1.42-.10*ss(t, TG, 3.), yd, ground_h(1.35, min(yd, 5))[0]+.02+.22*hp); d.rotation_euler = (R(12*sin(ph*pi)), 0, R(4*sin(ph)))
        for o, ti, px, pz, vx, p, w_ in PT:
            u = t-ti
            if u <= 0: o.scale = (0, 0, 0); continue
            o.scale = (1.15,)*3; o.location = (px*.9+vx*u, Y(ti)+.5+.35*u, max(.05, pz+.55*u-1.05*u*u)); o.rotation_euler = (p+w_*u, .6*w_*u, p)
        for o, px, p0, h in PF: u = (t*2.6+p0) % 1.; o.location = (px+(px*.8)*u, y+.35+1.1*u, ground_h(px, min(y, 5))[0]+.05+h*u*(1-u)*2.2); k = (1-u)*(.55+.8*u)*(1 if t > .08 else 0); o.scale = (k, k, .8*k)
        fall(t); k2 = ss(t, 0, TG); cam.location = (-.15+.012*sin(t*43)*go, CY, 1.05+.15*ss(t, TG, 3.2)+.010*sin(t*37)*go); aim(cam, (0, y, mix(1.62, 1.35, ss(t, 2.4, 3.6)))); cd.dof.focus_distance = max(.7, y-.55-CY)
    return at
def f9(sc, W, spp):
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
    c = Boss(mic=False, op=.4, arm=(.3, .3)); hold = empty('이장자리', None, (0, 0, 0), scale=.80); c.r.parent = hold; ck = empty('시계', None, (-1.24, .9, 5.32)); cyl('판', .98, .16, M('white'), n=64, parent=ck, rot=(90, 0, 0)); torus('테', .98, .10, M('green'), n=64, k=14, parent=ck, rot=(90, 0, 0), loc=(0, -.05, 0))
    for i in range(12): a = 2*pi*i/12; big = i % 3 == 0; box('눈금', (.07 if big else .04, .03, .18 if big else .10), M('dark'), bevel=.01, parent=ck, loc=(.78*sin(a), -.10, .78*cos(a)), rot=(0, math.degrees(a), 0))
    H, Mi = empty('시침', ck, (0, -.13, 0)), empty('분침', ck, (0, -.16, 0)); rbox('h', (.12, .04, .50), 'hot', .02, 2, parent=H, loc=(0, 0, .22)); rbox('m', (.07, .035, .74), 'black', .02, 2, parent=Mi, loc=(0, 0, .32)); ball('축', .08, M('yel'), parent=ck, loc=(0, -.17, 0)); w1 = word('2~4시간', 'white', 1.0, .12, None, (0, -1.0, 6.38), back='hot', grow=.055); fall = snowfall(170, 21)
    cam = camera(sc, (0, -10., 2.6), (0, 0, 2.2), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 9.6; cd.dof.aperture_fstop = 5.6; __import__('look').rest_all(); g0 = real.ground_h
    def at(t):
        n = beat(t); a = 20+150*t; w.rotation_euler = (R(a), 0, 0); import walk; walk.ground_h = lambda x, y: (0., 0.); c.pose(0, 2*n, amp=1.2); walk.ground_h = g0; hold.location = (0, -.05, RR-1.02+.0); c.say(.2+.6*abs(sin(pi*n)), brow=1.); k = ss(t, .12, 1.45); H.rotation_euler = (0, R(60+60*k), 0); Mi.rotation_euler = (0, R(720*k), 0); ck.rotation_euler = (0, R(3*sin(pi*n)), 0)
        pop(w1, t, .55, 1.+.04*sin(2*pi*n)); w1.rotation_euler = (0, R(-3+2*sin(pi*n)), 0); fall(t); cam.location = (.4-.8*ss(t, 0, 1.9), -10.6, 2.9); aim(cam, (0, 0, 3.35))
    return at

def f10(sc, W, spp):
    hall(sc); setup2(sc, W, W*16//9, spp, float(os.environ.get('EXP', .35))); c = Boss(mic=False, op=.7); b, g = couple(); D = []
    for s_ in (-1, 1):                                                       # 큰 문 두 짝
        h = empty('경첩', None, (s_*2.36, -4.2, 0)); rbox('문', (2.34, .14, 6.2), 'cream', .03, 2, parent=h, loc=(-s_*1.17, 0, 3.1)); [rbox('문살', (1.7, .06, hh), 'white', .03, 2, parent=h, loc=(-s_*1.17, -.08, z)) for z, hh in ((1.25, 1.7), (3.9, 2.9))]; [box('금테', (1.78, .03, .05), 'r_gold', bevel=.005, parent=h, loc=(-s_*1.17, -.10, z)) for z in (.36, 2.14, 2.41, 5.39)]; tube('손잡이', [(-s_*2.16, -.16, 1.5), (-s_*2.16, -.26, 1.65), (-s_*2.16, -.26, 2.35), (-s_*2.16, -.16, 2.5)], .04, 'r_gold', n=12, seg=16, parent=h); D.append((s_, h))
    WD = [(word(x, 'red', .60, .11, None, (px, -.9, 4.55), back='white', grow=.06), tt) for x, px, tt in (('전국', -1.42, 2.20), ('당일', -.27, 2.72), ('직배송', 1.17, 3.12))]; bl = empty('종', None, (0, -4.75, 4.62)); bf = empty('종꽃', None, (0, 0, -.40)); tube('종줄', [(0, -4.75, 5.02), (0, -4.75, 5.9)], .02, 'r_gold', n=8, seg=4, parent=None).parent = bf; lathe('종몸', [(.05, -.02), (.19, -.10), (.25, -.34), (.30, -.56), (.42, -.70)], 'r_gold', n=48, parent=bl); ball('종추', .095, 'r_gold', parent=bl, loc=(0, 0, -.76)); [put(flower_mesh('pink' if k % 2 else 'white', 'yel'), bf, (.34*cos(k*1.05), -4.80, 5.10+.16*sin(k*1.05)), (0, -1, .1), k, .62) for k in range(6)]; cf2 = confetti(170, 77, 2.6, (-3., 2.), 6.); cf = confetti(170, 8, 2.6, (-3., 2.), 6.); cam = camera(sc, (0, -11., 2.), (0, 0, 2.2), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.; __import__('look').rest_all(); g0 = real.ground_h; import actors, walk; T0 = 2.25*60/BPM-.02
    def at(t):
        for m_ in (actors, walk, sys.modules[__name__]): m_.ground_h = lambda x, y: (0., 0.)
        n = beat(t); o = back(t, T0, T0+.62, 1.1); go = t > T0+.35; b2 = abs(sin(pi*n))*(1 if go else 0); u = ss(t, T0+.35, T0+.62)
        for s_, h in D: h.rotation_euler = (0, 0, R(-s_*112*o))
        c.stand(0, .75, bob=.09*b2, tilt=5*sin(pi*n)*u, up=(.1+.95*u, .1+.95*u), feet=sin(pi*n)*u, sq=1+.03*sin(2*pi*n)*u); c.say(.25+.6*b2, brow=1); b.pose(up=(.6*u, .10), op=.25+.5*b2, hop=.10*b2, tilt=3*sin(pi*n), fwd=(0, .6)); g.pose(up=(.05, .95*u), op=.25+.6*b2, hop=.13*b2, tilt=4*sin(pi*n))
        [(pop(o_, t, tt, 1.+.04*sin(2*pi*n)), setattr(o_, 'rotation_euler', (0, R(-2+2*sin(pi*n+tt)), 0))) for o_, tt in WD]; ring = lambda a: 30*math.exp(-3.2*max(0, t-a))*sin(15*(t-a))*(t > a); bl.rotation_euler = (0, R(ring(0.)+ring(.40)), 0); bl.scale = bf.scale = (1 if t < T0+.12 else .001,)*3; cf(t-T0-.40); cf2(t-8*60/BPM); k = ss(t, T0-.05, T0+1.3); cam.location = (0, mix(-11.4, -9.0, k), 2.0); aim(cam, (0, 0, mix(2.45, 2.40, k))); cd.dof.focus_distance = -cam.location.y+.3
    return at

def f11(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.6); b, g = couple(1.52, -.15); F = [Folk(x, y, col, w, v, sk, rot=-x*6, s=s) for x, y, col, w, v, sk, s in ((-1.95, 1.35, 'purple', 'gran', 'hot', 'skin', 1.), (1.95, 1.35, 'green', 'gramp', None, 'skin', 1.), (-.80, -1.45, 'yel', 'kid', None, 'skin', .80))]; d = dog((.85, -1.4, 0), -12, 1., op=.6); scarf(d, (0, -.16, .50)); fall = snowfall(200, 23); L = [word('착한전국꽃배달', 'hot', .92, .12, None, (0, .2, 6.35), back='white', grow=.05), word('38,000원부터', 'white', .92, .12, None, (0, .2, 5.28), back='hot', grow=.055), word('1688-8934', 'yel', 1.12, .12, None, (0, .2, 4.12), back='red', grow=.055)]
    cf = confetti(170, 12); cf2 = confetti(190, 57); cam = camera(sc, (0, -11., 2.0), (0, 0, 2.6), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 10.6; cd.dof.aperture_fstop = 4.; __import__('look').rest_all(); STEP = 4*60/BPM; E = [b, g]+F
    def at(t):
        TF = 15.9*60/BPM; fin = t >= TF; n = beat(t) if not fin else 15.5; a = .5+.5*sin(pi*n); v = back(t, TF, TF+.22, 1.8) if fin else 0; b2 = abs(sin(pi*n)); c.stand(0, .55, bob=.09*b2, tilt=6*sin(pi*n), sq=1+.03*sin(2*pi*n), up=((.15+.95*a, 1.10-.95*a) if not fin else (.6+.5*v, .6+.5*v)), feet=sin(pi*n)*(not fin)); c.say(.25+.65*b2, brow=b2)
        for i, f in enumerate(E): f.pose(hat=2.*v*(i > 2), up=((.05+1.0*a, 1.05-1.0*a) if not fin else (.5+.55*v, .5+.55*v)), op=.25+.6*b2, hop=.13*b2, tilt=6*sin(pi*n), sq=1+.03*sin(2*pi*n+.4), rot=f.rot+6*sin(pi*n/2))
        d.location = (.85, -1.4, ground_h(.85, -1.4)[0]+.02+.12*b2); d.rotation_euler = (R(-10*b2), 0, R(-12+14*sin(pi*n/2)))
        for i, o in enumerate(L): pop(o, t, .05+i*STEP, 1.+.045*sin(2*pi*n-i)); o.rotation_euler = (0, R(1.6*sin(pi*n-i)), 0)
        cf(t-2*STEP-.05); cf2(t-TF); fall(t); k = ss(t, 0, 7.); cam.location = (-.6+1.2*k, -12.2+.8*k, 1.95); aim(cam, (0, 0, 3.05))
    return at

def f12(sc, W, spp):
    base(sc, W, spp); c = Boss(mic=False, op=.3); F = [Folk(-1.62, .5, 'purple', 'gran', 'hot', rot=26), Folk(1.66, .55, 'jean', 'uncle', skin='skinb', rot=-26)]; d = dog((1.12, -1.25, 0), -30, 1., op=.0); scarf(d, (0, -.16, .50)); fall = snowfall(190, 29); plain('r_led', '#ff3020', .3); emit('r_led', 6., '#ff3020'); g = lambda x, y: ground_h(x, y)[0]
    ms = empty('마이크대', None, (-.86, -2.5, g(-.86, -2.5))); lathe('받침', [(.24, 0), (.24, .05), (.05, .08)], M('dark'), n=32, parent=ms); cyl('대', .025, 1.25, 'r_alu', parent=ms, loc=(0, 0, .66)); h = empty('머리', ms, (0, 0, 1.32), (-28, 0, 0)); lathe('몸', [(.05, -.20), (.075, .0), (.085, .06)], M('dark'), n=24, parent=h); ball('망', .115, 'r_alu', (1, 1, 1.1), parent=h, loc=(0, 0, .15)); led = ball('불', .034, 'r_led', parent=h, loc=(0, -.085, -.04)); ch = place('plastic_monobloc_chair_01', None, (.05, 1.38, g(.05, 1.38)-.02), (0, 0, 0), 2.0); sg = empty('표시', None, (-.86, -2.45, 2.02), scale=.78); rbox('판', (1.18, .06, .40), 'dark', .06, 3, parent=sg)
    def onair(im, d): im.paste('#e5372f', (0, 0, 360, 640)); d.ellipse((28, 285, 98, 355), fill='#ffffff'); d.text((222, 322), '방송 중', font=ImageFont.truetype(JUA, 74), fill='#ffffff', anchor='mm')
    mt = screen_mat('onair', onair); v = [(-.55, -.034, -.165), (.55, -.034, -.165), (.55, -.034, .165), (-.55, -.034, .165)]; me = bpy.data.meshes.new('판그림'); me.from_pydata(v, [], [(0, 1, 2, 3)]); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [0, .42, 1, .42, 1, .58, 0, .58]); me.update(); link(bpy.data.objects.new('판그림', me), mt, parent=sg, smooth=False)
    for o_ in sg.children_recursive: o_.visible_shadow = False          # 팻말 그림자가 배에 네모나게 앉아서 끔
    cam = camera(sc, (0, -8.6, 1.7), (0, 0, 1.9), 40); cd = cam.data; cd.dof.use_dof = True; cd.dof.focus_distance = 8.; cd.dof.aperture_fstop = 5.; __import__('look').rest_all()
    def at(t):
        s_ = ss(t, 1.72, 2.12); ow = ss(t, 2.12, 2.42); n = beat(t); wake = ss(t, 5.45, 5.57); z0 = g(0, .55)+.015
        c.stand(0, .55, z=z0+.0, bob=-.16*s_+.03*sin(t*22)*ow*(1-wake), lean=mix(0, 9, ow)*(1-wake), tilt=mix(0, 6, ow)*(1-wake), sq=1-.05*s_+.09*back(t, 5.45, 5.75)*(t > 5.45), up=(mix(.95*ss(t, 0, .2)*(1-ss(t, 1.35, 1.65)), .02, s_)+.55*wake, mix(.1, .02, s_)+.55*wake)); c.say((.7*abs(sin(2*pi*n)) if t < 1.6 else (.55+.2*sin(t*20))*ow*(1-ss(t, 3.8, 3.95))*(1-wake)+.9*wake), blink=.95*ow*(1-wake), brow=-1.*ow*(1-wake)+1.4*wake)
        for i, f in enumerate(F): k = ss(t, 4.55+.1*i, 4.8+.1*i); f.pose(up=(.0+.55*k*(i == 1), .55*k*(i == 0)), op=.1+.7*k*abs(sin(t*9)), rot=f.rot+(-14 if i == 0 else 14)*k*-1, nod=4*k, fwd=(.6*k, .6*k), hop=.10*abs(sin(t*9))*k)
        d.location = (1.12, -1.25, g(1.12, -1.25)+.02); d.rotation_euler = (0, 0, R(-30+30*ss(t, 4.6, 4.85))); on = (int(t*4) % 2 == 0) or t > 5.45; sg.scale = (.78*(1 if on else .94),)*3; sg.rotation_euler = (0, R(2*sin(t*5)), 0); led.scale = (1.3 if on else .6,)*3; fall(t); k = .45*ss(t, 2.0, 3.6)+.55*back(t, 5.45, 5.75, 1.2)*(t > 5.45); cam.location = (-.1, mix(-8.9, -7.75, k), 1.75); aim(cam, (0, 0, mix(1.85, 1.95, k)))
    return at
SHOTS = dict(f1=_w.shot, f2=s2, f3=f3, f4=f4, f5=f5, f7=f7, f8=_b.shot, fr=fr, f9=f9, f10=f10, f11=f11, f12=f12)
if __name__ == '__main__': run(SHOTS[sys.argv[1]], sys.argv[1:])
