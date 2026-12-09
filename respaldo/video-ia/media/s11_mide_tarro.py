import bpy, json
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.open_mainfile(filepath='s11_taller_dialogo.blend')
sc=bpy.context.scene; cam=bpy.data.objects['cam_P3']; jar=[o for o in sc.objects if o.name.startswith('Cylinder') and o.animation_data][0]
res=[]
for f in range(1,146):
    sc.frame_set(f); p=world_to_camera_view(sc,cam,jar.matrix_world.translation)
    top=jar.matrix_world.translation.copy(); top.z+=0.065; pt=world_to_camera_view(sc,cam,top)
    res.append((f,round((f-1)/24,3),round(p.y,3),round(pt.y,3)))
entra=[r for r in res if r[3]>0][0]; sale=[r for r in res if r[3]<0 and r[0]>40][0]; print('entra',entra)
print('tarro sale del cuadro (borde superior bajo y=0):',sale)
print([r for r in res if r[0] in (1,30,57,80,90,100,144)])
json.dump({'entra':entra,'sale':sale},open('mide.json','w'))
