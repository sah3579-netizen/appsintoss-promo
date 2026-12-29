"""매끈한 3D 영화 느낌의 재질. STYLE=3d 일 때 kit.clay 대신 쓴다. 무늬는 'rest'(처음 모양의 자리)에 붙어서 팔다리가 움직여도 흐르지 않는다."""
import bpy
KIND = {}
for k, names in dict(skin='skin human belA belB belC belK belL bump lip tongue nail', blush='blush', felt='blyA blyB blyC blyK blyL', hair='hair browK', cloth='white red green band pj pj2 chairc blanket pillow', velvet='curtain curt royal', leather='belt leather glove',
        metal='gold goldglow chain', stone='marble stone stone2 cup slab slab2 colm', wood='wood walnut table plank frame', glaze='roof icec', snow='snow puff cloudm', pine='pine pine2', fur='furA furB furC furK furL', horn='horn hoof tooth', eyew='eyew', iris='iris', ink='ink dark', glass='phone off sweat gem', scale='hyd hydb', shell='shell shell2').items():
    for n in names.split(): KIND[n] = k
GRAIN = {'table': (.16, 1.5, 1.5), 'plank': (.25, 1.6, 1.6), 'walnut': (1.2, 1.2, .22), 'wood': (1.6, 1.6, .22), 'frame': (1.2, 1.2, .22)}
def film(name, color, rough, metal, emit, ecol, coat, spec, hexc, MATS):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); MATS[name] = m; m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); I = b.inputs; c = hexc(color); K = KIND.get(name, 'plain')
    I['Base Color'].default_value = c; I['Roughness'].default_value = rough; I['Metallic'].default_value = 0.; I['Coat Weight'].default_value = coat; I['Specular IOR Level'].default_value = max(spec, .45)
    if emit or ecol: I['Emission Color'].default_value = hexc(ecol or color); I['Emission Strength'].default_value = emit
    m.cycles.emission_sampling = 'NONE' if emit and emit < 20 else 'AUTO'
    at = None
    def co(st=(1, 1, 1)):
        nonlocal at
        if at is None: at = N.new('ShaderNodeAttribute'); at.attribute_name = 'rest'
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; L.new(at.outputs['Vector'], mp.inputs[0]); return mp.outputs[0]
    def noise(sc, st=(1, 1, 1), det=2., dist=0.): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = dist; L.new(co(st), n.inputs['Vector']); return n.outputs[0]
    def ramp(fac, stops):
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, col) in zip(e, stops): q.position = p; q.color = tuple(col[:3]) + (1,)
        L.new(fac, r.inputs[0]); return r.outputs[0]
    mul = lambda k, t=(1, 1, 1): tuple(min(1, x*k*y) for x, y in zip(c[:3], t))
    last = [None]
    def bump(h, s, d):
        q = N.new('ShaderNodeBump'); q.inputs['Strength'].default_value = s; q.inputs['Distance'].default_value = d; L.new(h, q.inputs['Height'])
        if last[0]: L.new(last[0], q.inputs['Normal'])
        last[0] = q.outputs[0]; L.new(last[0], I['Normal'])
    def sss(w, rad, sc): I['Subsurface Weight'].default_value = w; I['Subsurface Radius'].default_value = rad; I['Subsurface Scale'].default_value = sc
    def coatw(w, r): I['Coat Weight'].default_value = w; I['Coat Roughness'].default_value = r
    def sheen(w, r, t=(1, 1, 1)): I['Sheen Weight'].default_value = w; I['Sheen Roughness'].default_value = r; I['Sheen Tint'].default_value = tuple(t) + (1,)
    R_ = I['Roughness']
    if K == 'skin': R_.default_value = .40; sss(.28, (.9, .35, .22), .07); coatw(.10, .30); L.new(ramp(noise(2.2), ((.30, mul(.95)), (.70, mul(1.04)))), I['Base Color'])
    elif K == 'hair': R_.default_value = .30; coatw(.35, .20); s = noise(1., (46, 46, 2.4), 3.); L.new(ramp(s, ((.28, mul(.45)), (.72, mul(1.9, (1.05, 1, .95))))), I['Base Color']); bump(s, .35, .010)
    elif K == 'cloth': R_.default_value = .82; sheen(.45, .40, tuple(min(1, x*1.3+.15) for x in c[:3])); bump(noise(2.6), .22, .05); bump(noise(1., (95, 95, 95), 1.), .16, .004); L.new(ramp(noise(3.), ((.3, mul(.90)), (.7, mul(1.05)))), I['Base Color'])
    elif K == 'velvet': R_.default_value = .85; sheen(1., .35, tuple(min(1, x*1.6+.08) for x in c[:3]))
    elif K == 'leather':
        R_.default_value = .44; coatw(.18, .30); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 34; L.new(co(), v.inputs['Vector']); bump(v.outputs[0], .22, .006); L.new(ramp(noise(4.), ((.3, mul(.80)), (.7, mul(1.15)))), I['Base Color'])
    elif K == 'metal':
        g = hexc('#ffc04a') if name != 'chain' else hexc('#d8ccb0'); I['Base Color'].default_value = g; I['Metallic'].default_value = 1.; q = N.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value = .16; q.inputs['To Max'].default_value = .34; L.new(noise(7.), q.inputs[0]); L.new(q.outputs[0], R_); bump(noise(5.), .08, .02)
    elif K == 'stone':
        R_.default_value = .34; coatw(.12, .25); sss(.05, (1, .9, .8), .05); w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = .55; w.inputs['Distortion'].default_value = 11.; w.inputs['Detail'].default_value = 3.; w.inputs['Detail Scale'].default_value = 1.7; L.new(co((1, 1.3, .8)), w.inputs['Vector'])
        L.new(ramp(w.outputs[1], ((.0, mul(.74, (1, .98, .95))), (.07, mul(.93)), (.5, mul(1.02)), (1., mul(1.06)))), I['Base Color']); bump(noise(9., det=3.), .06, .02)
    elif K == 'wood':
        R_.default_value = .36; coatw(.40, .16); st = GRAIN.get(name, (1.4, 1.4, .22)); w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 2.1; w.inputs['Distortion'].default_value = 5.5; w.inputs['Detail'].default_value = 3.; w.inputs['Detail Scale'].default_value = 1.3; w.bands_direction = 'DIAGONAL'; L.new(co(st), w.inputs['Vector'])
        L.new(ramp(w.outputs[1], ((.0, mul(.50)), (.45, mul(.92)), (1., mul(1.28, (1.02, 1, .92))))), I['Base Color']); f = noise(1., tuple(q*30 for q in st), 2.); bump(f, .14, .006)
    elif K == 'glaze': R_.default_value = .30; coatw(.65, .10); L.new(ramp(noise(3.), ((.3, mul(.80)), (.7, mul(1.18)))), I['Base Color'])
    elif K == 'snow': R_.default_value = .60; sss(.45, (.55, .78, 1.), .16); bump(noise(2.), .30, .08); bump(noise(38., det=3.), .30, .012)
    elif K == 'scale':
        R_.default_value = .34; coatw(.45, .12); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 5.2 if name == 'hyd' else 3.4; L.new(co((1, 1, 1)), v.inputs['Vector']); bump(v.outputs[0], .75, .05); L.new(ramp(v.outputs[0], ((.0, mul(1.35)), (.55, mul(.95)), (.9, mul(.42)))), I['Base Color'])
    elif K == 'shell': R_.default_value = .20; coatw(1., .06); L.new(ramp(noise(2.4), ((.3, mul(.62)), (.7, mul(1.35)))), I['Base Color']); bump(noise(6., det=3.), .10, .02)
    elif K == 'pine': R_.default_value = .7; sheen(.4, .5); s = noise(1., (26, 26, 9), 3.); L.new(ramp(s, ((.3, mul(.45)), (.7, mul(1.5)))), I['Base Color']); bump(s, .9, .05)
    elif K == 'fur':
        R_.default_value = .72; sheen(.85, .42, tuple(min(1, x*1.5+.12) for x in c[:3])); s = noise(1., (64, 64, 13), 3., .4); L.new(ramp(s, ((.26, mul(.66)), (.74, mul(1.30)))), I['Base Color']); bump(noise(3.), .15, .05); bump(s, .55, .014)
    elif K == 'horn': R_.default_value = .26; coatw(.45, .14); sss(.12, (1, .8, .55), .05); L.new(ramp(noise(1., (5, 5, 2), 3.), ((.3, mul(.82)), (.7, mul(1.06)))), I['Base Color'])
    elif K == 'eyew': R_.default_value = .10; coatw(1., .02); sss(.08, (1, .8, .7), .04)
    elif K == 'iris':
        R_.default_value = .08; coatw(1., .02); sp = N.new('ShaderNodeSeparateXYZ'); L.new(co(), sp.inputs[0]); q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value = -.115; q.inputs[2].default_value = .10; L.new(sp.outputs[2], q.inputs[0]); L.new(ramp(q.outputs[0], ((.0, hexc('#b5682c')), (.42, hexc('#5a2a12')), (.70, hexc('#1a0a06')), (1., hexc('#0c0504')))), I['Base Color'])
    elif K == 'ink': R_.default_value = .22; coatw(.6, .10); bump(noise(1., (40, 40, 40), 2.), .10, .006)
    elif K == 'felt': R_.default_value = .95; I['Specular IOR Level'].default_value = .05
    elif K == 'blush': R_.default_value = .45; q = N.new('ShaderNodeAttribute'); q.attribute_name = 'edge'; I['Alpha'].default_value = 0.; L.new(ramp(q.outputs['Fac'], ((.0, (.62,)*3), (.45, (.45,)*3), (1., (0,)*3))), I['Alpha'])
    elif K == 'glass': R_.default_value = min(rough, .14); coatw(1., .03)
    return m
def speed():
    """보이는 차이는 거의 없고 빠른 설정"""
    for m in bpy.data.materials:
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
        if b: b.subsurface_method = 'BURLEY'
    sc = bpy.context.scene; cy = sc.cycles; cy.use_fast_gi = True; cy.ao_bounces_render = 1; sc.world.light_settings.distance = 2.
def rest_all():
    """모든 모양에 '처음 자리' 를 적어 둔다"""
    import numpy as np
    for me in bpy.data.meshes:
        if not len(me.vertices) or 'rest' in me.attributes: continue
        a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); a.data.foreach_set('vector', v)
def studio(world):
    """금속과 코팅에 비칠 은은한 스튜디오 하늘(비치는 빛에만)"""
    nt = world.node_tree; N, L = nt.nodes, nt.links; bg = next(n for n in N if n.type == 'BACKGROUND'); out = next(n for n in N if n.type == 'OUTPUT_WORLD'); lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); b2 = N.new('ShaderNodeBackground'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    for _ in range(3): e.new(.5)
    for q, (p, col) in zip(e, ((.0, (.05, .03, .03)), (.44, (.10, .07, .09)), (.56, (.95, .80, .66)), (.74, (.55, .66, 1.)), (1., (.10, .13, .30)))): q.position = p; q.color = col + (1,)
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1.; L.new(tc.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0]); L.new(r.outputs[0], b2.inputs[0]); b2.inputs[1].default_value = 1.; L.new(lp.outputs['Is Glossy Ray'], mx.inputs[0]); L.new(bg.outputs[0], mx.inputs[1]); L.new(b2.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); return b2
