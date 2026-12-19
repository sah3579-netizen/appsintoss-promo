# 직접 만든 BGM(코드 합성, 권리 우리 것): 14초, 부드러운 패드 + 가벼운 킥/하이햇, 96 BPM
import numpy as np, wave
sr=44100; dur=14.0; n=int(sr*dur); t=np.arange(n)/sr
bpm=96; beat=60/bpm
chords=[[57,60,64],[53,57,60],[55,59,62],[52,55,59]]  # Am F G Em
f=lambda m:440*2**((m-69)/12)
out=np.zeros(n)
bar=beat*4
for i in range(int(dur/bar)+1):
    s=int(i*bar*sr); e=min(n,int((i+1)*bar*sr))
    if s>=n: break
    tt=np.arange(e-s)/sr
    env=np.minimum(1,tt/0.4)*np.minimum(1,(bar-tt)/0.4)
    for m in chords[i%4]:
        out[s:e]+=0.08*env*(np.sin(2*np.pi*f(m)*tt)+0.3*np.sin(2*np.pi*f(m)*2*tt))
    # 베이스
    out[s:e]+=0.10*env*np.sin(2*np.pi*f(chords[i%4][0]-12)*tt)
k=0
while k*beat<dur:
    s=int(k*beat*sr); L=int(0.15*sr); e=min(n,s+L); tt=np.arange(e-s)/sr
    out[s:e]+=0.25*np.sin(2*np.pi*(60+60*np.exp(-tt*30))*tt)*np.exp(-tt*25)  # 킥
    hs=int((k+0.5)*beat*sr); he=min(n,hs+int(0.04*sr))
    if hs<n: out[hs:he]+=0.03*np.random.default_rng(k).standard_normal(he-hs)*np.exp(-np.arange(he-hs)/sr*120)
    k+=1
fade=np.minimum(1,t/0.5)*np.minimum(1,(dur-t)/1.0)
out*=fade; out/=np.max(np.abs(out))*1.6
pcm=(out*32767).astype(np.int16)
with wave.open('bgm.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
