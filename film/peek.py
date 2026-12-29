import bpy,glob,os
for f in sorted(glob.glob('/home/claude/ph_dl/x/ph/models/*/*.blend')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f,link=False) as (a,b): b.objects=list(a.objects)
    print('##',os.path.basename(f))
    for o in b.objects:
        if o and o.type=='MESH': print('  ',o.name,[round(x,2) for x in o.dimensions],'loc',[round(x,2) for x in o.location],len(o.data.polygons),[m.name for m in o.data.materials if m], 'parent' if o.parent else '', [i.filepath for i in bpy.data.images][:2])
