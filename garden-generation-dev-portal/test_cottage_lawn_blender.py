"""Run with blender -b --python-exit-code 1 -P test_cottage_lawn_blender.py."""
from pathlib import Path


def check_lawn_collections():
    import bpy
    root = Path(__file__).parent / 'themes/cottage-review'
    for library, names in [
        ('cottage-stages.blend', [f'lawn-stage-{i}' for i in range(3)]),
        ('cottage-mature.blend', ['lawn']),
    ]:
        with bpy.data.libraries.load(str(root / library)) as (_, data):
            data.collections = names.copy()
        for name, collection in zip(names, data.collections):
            assert collection.objects, name
            for obj in collection.objects:
                mesh = obj.data
                assert mesh.polygons, obj.name
                assert all(mat.name.startswith("Foliage") for mat in mesh.materials), obj.name
                for poly in mesh.polygons:
                    xs = [mesh.vertices[i].co.x for i in poly.vertices]
                    assert max(xs)-min(xs) < .1, f'{name}: broad ground face in {obj.name}'
                assert abs(min(v.co.z for v in mesh.vertices)) < .002, f'{name}: roots above soil'


if __name__ == '__main__':
    check_lawn_collections()
