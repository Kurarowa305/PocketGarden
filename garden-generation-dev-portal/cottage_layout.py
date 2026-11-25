"""Apply saved planting coordinates to the cottage plant meshes."""


def place_meshes(scene, original, layout, arbor_offset):
    positions = {u['id']: u for u in original}
    offsets = {u['id']: (u['x'] - positions[u['id']]['x'],
                         u['y'] - positions[u['id']]['y']) for u in layout}
    for obj in scene.objects:
        name = obj.name.partition('.')[0]
        if name in offsets:
            obj.location.x, obj.location.y = offsets[name]
        elif name.startswith(('Arbor ', 'Trellis ')):
            # Box meshes use a local origin. Preserve it across gallery renders.
            if 'original_y' not in obj:
                obj['original_y'] = obj.location.y
            obj.location.y = obj['original_y'] + arbor_offset
