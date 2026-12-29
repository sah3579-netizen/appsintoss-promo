"""장면 파일들을 박자표에 맞춰 잇고, 글씨와 길잡이 소리를 얹는다. python3 cut.py 폴더 묶음이름 나갈파일 [소리]"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
D, TAG, OUT = sys.argv[1:4]; SND = sys.argv[4] if len(sys.argv) > 4 else '/home/claude/flower/guide/guide.wav'
FPS, B = 15, 60/124; W, H = 720, 1280
SLOT = [('s1', 0, 8, 0., 1.), ('s2', 8, 16, 0., 1.), ('s3', 16, 20, 0., 2.), ('s4', 20, 24, 0., 2.), ('s5', 24, 28, 0., 2.), ('s5', 28, 36, -8*60/124+.0, 1.), ('s7', 36, 44, 0., 1.), ('s8', 44, 52, 0., 1.), ('s1', 52, 60, 0., 1.), ('s9', 60, 68, 0., 1.), ('s10', 68, 76, 0., 1.), ('s11', 76, 92, 0., 1.), ('s12i', 92, 109, 0., 1.)]
CAP = [(.42, 3.8, ['이 마을에서는', '이장님이 화환임'], 'hot'), (4.45, 5.6, ['아아,'], 'red'), (5.6, 7.7, ['에~ 알려 드립니다!'], 'red'),
 (16, 18, ['청첩장도'], 'hot', 1), (18, 20, ['부고장도'], 'ink', 1), (20, 22, ['톡으로 보내면'], 'hot', 1), (24, 26, ['얼마냐 하면'], 'hot', 1), (26, 28, ['얼만데요?'], 'ink', 1), (44, 52, ['착한전국꽃배달'], 'hot', 1), (52.2, 59.6, ['이장님 출발!'], 'hot', 1), (60, 63.6, ['두 시간에서', '네 시간'], 'hot', 1), (63.75, 65.9, ['딩동!'], 'red', 1), (66, 68, ['빨라요!'], 'ink', 1), (92*B+.62, 92*B+2.3, ['이상, 방송 끝!'], 'red'), (92*B+2.45, 92*B+4.2, ['아이고 허리야…'], 'ink'), (92*B+4.4, 92*B+7.2, ['이장님! 마이크', '켜져 있어요!'], 'hot')]
CAP = [(c[0]*B, c[1]*B, c[2], c[3]) if len(c) > 4 else c for c in CAP]
COL = dict(hot='#f0437f', red='#e5372f', ink='#2a2c33'); JUA = '/home/claude/flower/tex/JuaM.ttf'
def frames(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')[:2]); return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
def caption(im, L, col, k, y=200):
    n = max(len(x) for x in L); size = int(min(104, 640/n*1.06)); f = ImageFont.truetype(JUA, size); s = .6+.4*min(1, k*5); s = s*(1+.10*max(0, 1-abs(k*5-1)*2)); t = Image.new('RGBA', (W, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(t); lh = int(size*1.12); y0 = 160-lh*(len(L)-1)/2
    for i, x in enumerate(L): d.text((W/2, y0+i*lh+5), x, font=f, fill=(0, 0, 0, 60), anchor='mm', stroke_width=int(size*.15), stroke_fill=(0, 0, 0, 60))
    for i, x in enumerate(L): d.text((W/2, y0+i*lh), x, font=f, fill=COL[col], anchor='mm', stroke_width=int(size*.14), stroke_fill='#ffffff')
    if s != 1: t = t.resize((int(W*s), int(320*s)), Image.LANCZOS)
    im.paste(t, ((W-t.width)//2, y-t.height//2+int(320*.05)), t)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', '30', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
C = {}
for s, b0, b1, off, sp in SLOT:
    q = f'{D}/{TAG}_{s}.mp4'; n0, n1 = round(b0*B*FPS), round(b1*B*FPS); F = C.setdefault(q, None)
    if F is None: F = C[q] = frames(q)
    print(s, len(F), '칸, 자리', n1-n0, flush=True)
    for n in range(n0, n1):
        T = n/FPS; t = (T-b0*B)*sp-off; i = int(np.clip(round(t*FPS), 0, len(F)-1)); im = Image.fromarray(F[i]); im = im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im.copy(); im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.22)).enhance(1.05)
        for a, b, L, col in CAP:
            if a <= T < b: caption(im, L, col, T-a, 1050 if s.startswith('s12') else 190)
        p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print(OUT, os.path.getsize(OUT)//1024, 'KB')
