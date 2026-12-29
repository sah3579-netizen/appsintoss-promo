"""장면 파일들을 박자표에 맞춰 잇고, 글씨와 길잡이 소리를 얹는다. python3 cut.py 폴더 묶음이름 나갈파일 [소리]"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
D, TAG, OUT = sys.argv[1:4]; SND = sys.argv[4] if len(sys.argv) > 4 else '/home/claude/flower/guide/guide.wav'
FPS, B = 15, 60/124; W, H = 720, 1280
SLOT = [('s1', 0, 8, 0.), ('s2', 8, 16, 0.), ('s3', 16, 24, 0.), ('s4', 24, 32, 0.), ('s5', 32, 48, float(os.environ.get('S5', .371))), ('s7', 48, 56, 0.), ('s8', 56, 64, 0.), ('s9', 64, 72, 0.), ('s10', 72, 80, 0.), ('s11', 80, 96, 0.), ('s12', 96, 102, 0.)]
CAP = [('s1', .15, 3.8, ['이 마을에서는', '이장님이 화환임'], 'hot'), ('s2', .1, 1.0, ['아아,'], 'red'), ('s2', 1.0, 3.8, ['에~ 알려 드립니다!'], 'red'), ('s3', .1, 1.9, ['청첩장도'], 'hot'), ('s3', 1.9, 3.8, ['부고장도'], 'ink'), ('s4', .1, 1.75, ['톡으로 보내면'], 'hot'), ('s5', .3, 2.4, ['그게 얼마냐 하면'], 'hot'), ('s5', 2.4, 3.7, ['얼만데요?'], 'ink'), ('s8', .1, 3.8, ['착한전국꽃배달'], 'hot'), ('s9', .1, 1.2, ['두 시간에서 네 시간'], 'hot'), ('s12', .1, 1.0, ['이상, 방송 끝!'], 'red'), ('s12', 1.25, 2.0, ['아이고 허리야…'], 'ink'), ('s12', 2.1, 3.1, ['마이크 켜져 있어요!'], 'hot')]
COL = dict(hot='#f0437f', red='#e5372f', ink='#2a2c33'); JUA = '/home/claude/flower/tex/JuaM.ttf'
def frames(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(',')[:2]); return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
def caption(im, L, col, k, y=200):
    n = max(len(x) for x in L); size = int(min(104, 640/n*1.06)); f = ImageFont.truetype(JUA, size); s = .6+.4*min(1, k*5); s = s*(1+.10*max(0, 1-abs(k*5-1)*2)); t = Image.new('RGBA', (W, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(t); lh = int(size*1.12); y0 = 160-lh*(len(L)-1)/2
    for i, x in enumerate(L): d.text((W/2, y0+i*lh+5), x, font=f, fill=(0, 0, 0, 60), anchor='mm', stroke_width=int(size*.15), stroke_fill=(0, 0, 0, 60))
    for i, x in enumerate(L): d.text((W/2, y0+i*lh), x, font=f, fill=COL[col], anchor='mm', stroke_width=int(size*.14), stroke_fill='#ffffff')
    if s != 1: t = t.resize((int(W*s), int(320*s)), Image.LANCZOS)
    im.paste(t, ((W-t.width)//2, y-t.height//2+int(320*.05)), t)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SND, '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for s, b0, b1, off in SLOT:
    q = f'{D}/{TAG}_{s}.mp4'; n0, n1 = round(b0*B*FPS), round(b1*B*FPS); F = frames(q) if os.path.exists(q) else np.full((1, 960, 540, 3), 90, np.uint8); print(s, len(F), '칸, 자리', n1-n0)
    for n in range(n0, n1):
        t = n/FPS-b0*B; i = int(np.clip(round((t-off)*FPS), 0, len(F)-1)); im = Image.fromarray(F[i]); im = im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im.copy(); im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.22)).enhance(1.05)
        for c, a, b, L, col in CAP:
            if c == s and a <= t < b: caption(im, L, col, t-a, 1050 if s == 's12' else 200)
        p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print(OUT, os.path.getsize(OUT)//1024, 'KB')
