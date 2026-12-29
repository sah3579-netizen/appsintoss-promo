"""마지막 판 잇기: 1080x1920. 노래방 자막(부르는 만큼 물들고 꽃송이가 튄다) + 위쪽 말풍선 자막 + 끝 리본.
python3 cut3.py 장면폴더 묶음이름 소리 나갈파일 [폭] [시작초 끝초]"""
import sys, os, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
D, TAG, SND, OUT = sys.argv[1:5]; W = int(sys.argv[5]) if len(sys.argv) > 5 else 1080; H = W*16//9; K = W/1080; TA, TB = (float(sys.argv[6]), float(sys.argv[7])) if len(sys.argv) > 7 else (0, 1e9)
FPS, B = 24, 60/124; JUA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex/JuaM.ttf'); F_ = lambda n: ImageFont.truetype(JUA, max(6, int(n*K)))
SLOT = [('f1', 0, 8), ('f2', 8, 16), ('f3', 16, 20), ('f4', 20, 24), ('f5', 24, 36), ('f7', 36, 44), ('f8', 44, 52), ('fr', 52, 60), ('f9', 60, 63.75), ('f10', 63.75, 76), ('f11', 76, 93), ('f12', 93, 109)]
END = 109*B; O = 16*B-.28
S = [(w, a+O, b+O) for w, ty, a, b in json.load(open('/home/claude/flower/song/words.json'))['노래1'] if ty == 'word']
def seg(i, j, txt=None, who='L'):                       # 노래 낱말 i~j → [(글자, 시작, 끝, 부르는 사람)]
    t = txt or [w for w, _, _ in S[i:j]]; return [(t[k], S[i+k][1], S[i+k][2], who if isinstance(who, str) and len(who) == 1 else who[k]) for k in range(j-i)]
def find(n):  # 확인용
    return ' '.join(f'{i}:{w}' for i, (w, _, _) in enumerate(S))
print(find(0))
L = [seg(0, 2, ['청첩장도', '부고장도']), seg(2, 6, ['톡으로', '보내면', '주문', '끝!'], 'LLCC'), seg(6, 9, ['얼마냐', '하면', '얼만데요?'], 'LLC'), seg(9, 12, ['삼만', '팔천', '원부터']), seg(12, 15, ['삼만', '팔천', '원!'], 'C'),
 seg(15, 18, ['착한', '전국', '꽃배달']), seg(18, 21, ['착한', '전국', '꽃배달'], 'C'), seg(21, 23, ['일육팔팔', '팔구삼사']), seg(23, 25, ['일육팔팔', '팔구삼사'], 'C'), seg(25, 29, ['두', '시간에서', '네', '시간']), seg(29, 30, ['빨라요!'], 'C'), seg(30, 33, ['전국', '당일', '직배송!']),
 seg(33, 36, ['착한', '전국', '꽃배달'], 'A'), seg(36, 39, ['삼만', '팔천', '원부터'], 'A'), seg(39, 41, ['일육팔팔', '팔구삼사'], 'A')]
TIGHT = {5, 6, 12}                                       # 가게 이름은 붙여 쓴다
COL = dict(L='#f0357c', C='#1677e0', A='#ff8a00')
E0 = 92*B
TOP = [(0., 3.75, ['이 마을에서는', '이장님이 화환임'], '#f0437f', 300, 122), (4.62, 5.55, ['아아,'], '#e5372f', 300, 150), (5.55, 7.6, ['에~ 알려 드립니다!'], '#e5372f', 300, 112), (52.15*B, 57.6*B, ['이장님 출발!'], '#f0437f', 300, 150), (63.75*B, 63.75*B+.40, ['딩'], '#e5372f', 700, 210), (63.75*B+.40, 66*B, ['딩동!'], '#e5372f', 700, 210),
 (E0+.70, E0+2.25, ['이상, 방송 끝!'], '#e5372f', 1490, 112), (E0+2.50, E0+4.15, ['아이고 허리야…'], '#2a2c33', 1490, 112), (E0+4.40, E0+7.1, ['이장님! 마이크', '켜져 있어요!'], '#f0437f', 1490, 112)]
def ink(txt, f, fill, o1, o2, w1, w2):                   # 두 겹 테두리 글자 그림
    b = f.getbbox(txt, stroke_width=w1+w2); im = Image.new('RGBA', (b[2]-b[0]+4, b[3]-b[1]+4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); p = (2-b[0], 2-b[1]); d.text(p, txt, font=f, fill=o2, stroke_width=w1+w2, stroke_fill=o2); d.text(p, txt, font=f, fill=o1, stroke_width=w1, stroke_fill=o1); d.text(p, txt, font=f, fill=fill); return im, p
def flower(r, a):
    n = int(r*2.7); im = Image.new('RGBA', (n*2, n*2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n
    for k_, col in ((1.22, '#ffffff'), (1., '#ff4f93')):
        for i in range(6): t = a+i*math.pi/3; x, y, q = c+r*.98*math.cos(t)*1.0, c+r*.98*math.sin(t), r*.60*k_; d.ellipse((x-q, y-q, x+q, y+q), fill=col)
        if k_ > 1: d.ellipse((c-r, c-r, c+r, c+r), fill=col)
    q = r*.55; d.ellipse((c-q, c-q, c+q, c+q), fill='#ffc62e'); return im
LINE = []
for i, words in enumerate(L):
    sp = 0 if i in TIGHT else 26; n = 112; full = lambda f: sum(f.getlength(w[0]) for w in words)+sp*K*(len(words)-1)
    while full(F_(n)) > 900*K: n -= 2
    f = F_(n); X = []; x = (W-full(f))/2; pad = int(26*K)
    A, Bm = Image.new('RGBA', (W, int(230*K)), (0, 0, 0, 0)), Image.new('RGBA', (W, int(230*K)), (0, 0, 0, 0)); cy = 115*K
    for layer, im in ((0, A), (1, Bm)):
        d = ImageDraw.Draw(im)
        for ps in (0, 1, 2):
            x = (W-full(f))/2
            for w, a, b, who in words:
                if layer == 0: st = ((int(17*K), '#2b3a63'), (int(9*K), '#2b3a63'), (0, None))[ps]; fi = ('#2b3a63', '#2b3a63', '#ffffff')[ps]
                else: st = ((int(17*K), COL[who]), (int(9*K), '#ffffff'), (0, None))[ps]; fi = (COL[who], '#ffffff', COL[who])[ps]
                d.text((x, cy), w, font=f, fill=fi, anchor='lm', stroke_width=st[0], stroke_fill=st[1]); 
                if layer == 0 and ps == 0: X.append((x, x+f.getlength(w)))
                x += f.getlength(w)+sp*K
    t0 = words[0][1]-.22; t1 = words[-1][2]+.45; LINE.append([t0, t1, words, X, A, Bm])
for a, b in zip(LINE, LINE[1:]): a[1] = min(a[1], b[0])
def karaoke(im, t):
    for t0, t1, words, X, A, Bm in LINE:
        if not t0 <= t < t1: continue
        x = X[0][0]-20*K
        for (w, a, b, who), (xa, xb) in zip(words, X):
            if t >= a: x = xa-10*K+(xb-xa+20*K)*min(1, (t-a)/max(.10, (b-a)*.92))
        y = int(1520*K-115*K); im.paste(A, (0, y), A); x = int(x)
        if x > 0: c = Bm.crop((0, 0, min(W, x), Bm.height)); im.paste(c, (0, y), c)
        # 튀는 꽃송이: 낱말마다 통통
        P = [(X[0][0]-70*K, t0)]+[((xa+xb)/2, a) for (w, a, b, who), (xa, xb) in zip(words, X)]+[(X[-1][1]+120*K, words[-1][2]+.40)]
        for (x0, ta), (x1, tb) in zip(P, P[1:]):
            if ta <= t < tb: u = (t-ta)/max(.05, tb-ta); fx = x0+(x1-x0)*u; fy = 1520*K-92*K-4*u*(1-u)*min(120, 60+90*(tb-ta))*K; g = flower(27*K, t*5); im.paste(g, (int(fx-g.width/2), int(fy-g.height/2)), g); break
def top(im, t):
    for a, b, T, col, y, n in TOP:
        if not a <= t < b: continue
        k = t-a if a > 0 else 9; s = (.55+.45*min(1, k*7))*(1+.12*max(0, 1-abs(k*7-1.1))); out = max(0, 1-(b-t)*9)*(b < END-.2); lh = n*1.13; f = F_(n)
        for i, x in enumerate(T):
            g, _ = ink(x, f, col, '#ffffff', '#3a2430', int(n*.13*K), int(n*.045*K)); 
            if s != 1: g = g.resize((max(1, int(g.width*s)), max(1, int(g.height*s))), Image.LANCZOS)
            if out: g.putalpha(g.getchannel('A').point(lambda v: int(v*(1-out))))
            im.paste(g, (int(W/2-g.width/2), int((y+(i-(len(T)-1)/2)*lh*s)*K-g.height/2)), g)
def ribbon(im, t):
    a = E0+5.35
    if t < a: return
    u = min(1, (t-a)/.38); c = 1.5; e = 1+(c+1)*(u-1)**3+c*(u-1)**2; w, h = int(930*K), int(212*K); g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(g); n = int(34*K)
    d.polygon([(0, 0), (w, 0), (w-n, h/2), (w, h), (0, h), (n, h/2)], fill='#f0357c'); d.polygon([(n*1.0, 9*K), (w-n*1.0, 9*K), (w-n*1.75, h/2), (w-n*1.0, h-9*K), (n*1.0, h-9*K), (n*1.75, h/2)], fill='#fffdf8')
    d.text((w/2, h*.33), '착한전국꽃배달', font=F_(82), fill='#f0357c', anchor='mm'); d.text((w/2, h*.74), '38,000원부터  1688-8934', font=F_(58), fill='#2b3a63', anchor='mm'); im.paste(g, (int((W-w)/2), int((-230+530*e)*K-h/2+(-30)*K)), g)
def frames(p):
    q = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')[:2]; w, h = map(int, q); P = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        r = P.stdout.read(w*h*3)
        if len(r) < w*h*3: break
        yield Image.frombuffer('RGB', (w, h), r, 'raw', 'RGB', 0, 1)
ss = ['-ss', str(TA)] if TA else []
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']+ss+['-i', SND, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '17' if W > 900 else '23', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for s, b0, b1 in SLOT:
    n0, n1 = round(b0*B*FPS), round(b1*B*FPS)
    if n1/FPS < TA or n0/FPS > TB: continue
    last = None; it = frames(f'{D}/{TAG}_{s}.mp4'); c = 0
    for n in range(n0, n1):
        fr = next(it, None); c += fr is not None; last = fr if fr is not None else last; t = n/FPS
        if not TA <= t < TB: continue
        im = last.resize((W, H), Image.LANCZOS) if last.size != (W, H) else last.copy(); im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.20)).enhance(1.05); karaoke(im, t); top(im, t); ribbon(im, t)
        if t < 3.2: g, _ = ink('AI로 만든 노래와 영상이에요', F_(36), '#ffffff', '#2b3a63', '#2b3a63', int(4*K), 0); im.paste(g, (int(W/2-g.width/2), int(1590*K)), g)
        p.stdin.write(im.tobytes())
    print(s, '그림', c, '자리', n1-n0, flush=True)
p.stdin.close(); p.wait(); print(OUT, os.path.getsize(OUT)//1024, 'KB')
