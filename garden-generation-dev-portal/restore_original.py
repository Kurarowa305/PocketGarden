from pathlib import Path
exec((Path(__file__).with_name('original_scene.py')).read_text())
# Source builds the exact original meshes and lighting; save for reproducibility.
scene=bpy.context.scene
scene.render.resolution_x=1024;scene.render.resolution_y=1024
scene.cycles.samples=12
scene.render.image_settings.color_mode='RGBA'
scene.render.filepath=str(DEST/'original-complete.png')
bpy.ops.render.render(write_still=True)
mesh_objects=[o for o in scene.objects if o.type=='MESH']
for o in mesh_objects:o.hide_render=True
scene.render.film_transparent=True
scene.render.use_border=True;scene.render.use_crop_to_border=True
for unit in units:
 objects=[o for o in mesh_objects if o.name==unit['id'] or o.name.startswith(unit['id']+'.')]
 assert objects,unit
 for o in objects:o.hide_render=False
 bpy.context.view_layer.update()
 points=[world_to_camera_view(scene,scene.camera,o.matrix_world@v.co) for o in objects for v in o.data.vertices]
 x0=max(0,math.floor(min(p.x for p in points)*1024)-5);x1=min(1024,math.ceil(max(p.x for p in points)*1024)+5)
 y0=max(0,math.floor(min(p.y for p in points)*1024)-5);y1=min(1024,math.ceil(max(p.y for p in points)*1024)+5)
 scene.render.border_min_x=x0/1024;scene.render.border_max_x=x1/1024
 scene.render.border_min_y=y0/1024;scene.render.border_max_y=y1/1024
 filename=unit['id']+'.png';unit['matureSprite']=dict(file=filename,rect=[x0,1024-y1,x1-x0,y1-y0])
 scene.render.filepath=str(DEST/filename);bpy.ops.render.render(write_still=True)
 for o in objects:o.hide_render=True
 print('RESTORED',unit['id'],unit['species'],flush=True)
(DEST/'original-layout.json').write_text(json.dumps(units,ensure_ascii=False,indent=2))
print('ORIGINAL_RESTORED',len(units),flush=True)
