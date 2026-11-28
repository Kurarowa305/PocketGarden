"""Keep Blender preview framing while letting the portal supply the backdrop."""
import bpy


def transparent_background(scene, backdrop=None):
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    if backdrop:
        studio_floor = scene.objects.get(backdrop)
        if studio_floor is not None:
            studio_floor.visible_camera = False


def render_stage_tiles(scene, output_prefix, count):
    """Render each square of a catalogue row with the existing camera scale."""
    render = scene.render
    render.resolution_x = count * 256
    render.resolution_y = 256
    render.resolution_percentage = 100
    render.use_border = True
    render.use_crop_to_border = True
    render.border_min_y = 0
    render.border_max_y = 1
    for index in range(count):
        render.border_min_x = index / count
        render.border_max_x = (index + 1) / count
        render.filepath = f"{output_prefix}-stage-{index}.png"
        bpy.ops.render.render(write_still=True)
