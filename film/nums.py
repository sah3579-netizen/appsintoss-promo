"""번호판 장면: 1688 - 8934, 하이픈은 백구"""
import sys; from vill import *
from PIL import Image, ImageDraw, ImageFont
import os
for c in '0123456789':
    p='tex/n%s.png'%c
    if not os.path.exists(p):
        im=Image.new('RGB',(400,480),'#ffffff'); d=ImageDraw.Draw(im); d.rounded_rectangle((8,8,392,472),40,outline='#f0437f',width=22); f=ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex/JuaM.ttf'),400); b=d.textbbox((0,0),c,font=f); d.text((200-(b[0]+b[2])/2,240-(b[1]+b[3])/2),c,font=f,fill='#e5372f' if c=='8' else '#1c1c22'); im.save(p)
def board(b, c, up=0.):
    e = empty('bd', b, (0, -.50, .20+up), (-4, 0, 0)); rbox('bk', (.72, .05, .80), 'white', .06, 3, parent=e); v = [(-.345, -.031, -.385), (.345, -.031, -.385), (.345, -.031, .385), (-.345, -.031, .385)]
    me = bpy.data.meshes.new('n'); me.from_pydata(v, [], [(0, 1, 2, 3)]); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.update(); link(bpy.data.objects.new('n', me), pic('n'+c, 'tex/n%s.png' % c), parent=e, smooth=False)
    for s in (-1, 1): ball('hd', .10, M('skin'), parent=e, loc=(s*.37, -.02, -.02))
if __name__ == '__main__':
    out, W, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); sc = reset(); mats(); ground(); hills(); clouds(); lights(sc)
    house((-4.4, 9.4, 0), 14, 1.2); house((4.4, 9.9, 0), -12, 1.2, 'wall2', 'roofo'); speaker((3.1, 6.4, 0), -8, 1.05); tree((-3.6, 6.0, 0), 1.0)
    who = [('gran', 'purple', 'hot'), ('uncle', 'jean', None), ('kid', 'yel', None), ('lady', 'mint', None), ('gramp', 'green', None), ('kid', 'blue', None), ('gran', 'orange', 'purple'), ('uncle', 'red', None)]
    TOP = 2.18
    rbox('step', (4.5, .9, TOP), 'wood', .08, 3, loc=(0, 1.55, TOP/2)); [rbox('ln', (4.52, .03, .035), 'woodd', .01, 1, loc=(0, 1.095, z)) for z in (.55, 1.1, 1.62)]
    for i, c in enumerate('16888934'):
        row = i//4; k = i % 4; w, col, v = who[i]; x = (-1.62+1.08*k); hop = .22 if c == '8' else 0.
        r, b = folk((x, 1.45, TOP) if row == 0 else (x, -.45, 0), 0, col, who=w, vest=v, up=(-.10, -.10), hop=hop, op=.9 if c == '8' else .5, skin='skinb' if i % 3 == 1 else 'skin'); board(b, c, .10)
    rbox('shelf', (2.5, .55, .10), 'woodd', .04, 2, loc=(0, .85, 1.66)); d = empty('dg', None, (.72, .82, 1.72), (0, 0, 0))     # 백구가 엎드려서 하이픈
    rbox('b', (1.62, .36, .30), 'cream', .14, 6, parent=d, loc=(-.72, 0, .16)); h = empty('h', d, (.22, -.05, .26)); rbox('hd', (.46, .44, .42), 'cream', .17, 6, parent=h); ball('sn', .12, M('white'), (1.1, .8, .8), parent=h, loc=(0, -.22, -.06)); ball('ns', .045, M('black'), (1.2, .8, .9), parent=h, loc=(0, -.315, -.02)); mouth(h, 0, -.31, -.11, .05, 0.)
    for x in (-1, 1): eye(h, x*.12, -.215, .06, .034); prism('er', [(-.09, 0), (.09, 0), (0, .18)], .05, M('cream'), parent=h, loc=(x*.15, .02, .17), rot=(90, 0, 0)); tube('pw', [(.20*x-.02 if x > 0 else -1.35, -.12, .06), (.20*x+.10 if x > 0 else -1.52, -.26, .05)], [.07, .06], M('white'), n=10, seg=5, parent=d)
    tube('tl', [(-1.50, 0, .20), (-1.72, 0, .30), (-1.78, 0, .52)], [.06, .06, .03], M('cream'), n=10, seg=10, parent=d)
    __import__('look').rest_all(); setup(sc, W, W*16//9, spp); camera(sc, (0, -10.4, 2.6), (0, 0, 2.35), 40); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
