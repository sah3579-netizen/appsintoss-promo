from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/root/.fonts/'; R='/tmp/claude-tool-results/8f9c538c-9c58-5857-9c7d-ede99a2896e6/mcp-remote-devices-blob-'
f=lambda n,s: ImageFont.truetype(F+n,s)
def cap(d,xy,t,ft,fill='#ffffff',st='#16161a',w=7,anchor='mm'): d.text(xy,t,font=ft,fill=fill,stroke_width=w,stroke_fill=st,anchor=anchor)
# 1) 꽃배달
A=Image.open('t3.png').convert('RGB'); B=Image.open('n3.png').convert('RGB')
W=1470; im=Image.new('RGB',(W,1280),'#ffffff'); im.paste(A,(0,0)); im.paste(B,(750,0)); d=ImageDraw.Draw(im)
cap(d,(360,150),'이 마을에서는',f('JuaM.ttf',64)); cap(d,(360,232),'이장님이 화환임',f('JuaM.ttf',86),fill='#ffe14a',w=9)
cap(d,(360,1165),'“에~ 알려 드립니다!”',f('JuaM.ttf',58))
cap(d,(1110,160),'일육팔팔 팔구삼사',f('JuaM.ttf',70),fill='#ffe14a',w=8); cap(d,(1110,1150),'착한전국꽃배달  38,000원부터',f('JuaM.ttf',46))
im.save('/mnt/user-data/outputs/gongmo/꽃배달_시안.png')
# 2) 할머니의 외출
P=[('1798506586226-4pr9xl-34fcf97a.jpg','(전화) “할머니! 우리 다 왔어!”',None),('1798506208366-ey0tyh-7c7e2c3a.jpg','“할머니, 집에 있는데… 왜 ‘외출’이야?”',None),('1798506651784-3a56vb-4dcb74de.jpg','“할머니 어디야?”  “할머니? 외출!”',None)]
w=1080; h=608; g=16; top=0; im=Image.new('RGB',(w,top+3*h+2*g),'#0d0d10'); y=top
for p,t,_ in P:
    s=Image.open(R+p).convert('RGB').crop((0,0,1280,720)).resize((w,h),Image.LANCZOS); sh=Image.new('L',(w,h),0); sd=ImageDraw.Draw(sh)
    for i in range(190): sd.line((0,h-190+i,w,h-190+i),fill=int(150*(i/190)**1.2))
    s.paste(Image.new('RGB',(w,h),'#000000'),(0,0),sh); dd=ImageDraw.Draw(s); dd.text((w/2,h-58),t,font=f('Pretendard-Bold.ttf',44),fill='#ffffff',anchor='mm',stroke_width=2,stroke_fill='#000000'); im.paste(s,(0,y)); y+=h+g
im.save('/mnt/user-data/outputs/gongmo/할머니의외출_시안.jpg',quality=92)
