"""Launch a separate Blender session at the offense's 25-yard line."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
GAME = json.loads((ROOT / "game.json").read_text(encoding="utf-8"))
YARD = 0.9144


def options(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stadium", default=GAME["defaultStadium"],
                        choices=GAME["stadiums"])
    parser.add_argument("--kickoff", default=GAME["defaultKickoff"])
    parser.add_argument("--render", type=Path, help="Write a PNG instead of opening the viewport")
    parser.add_argument("--blender", help="Path to the Blender executable")
    args = parser.parse_args(argv)
    venue = GAME["stadiums"][args.stadium]
    if args.kickoff not in venue["kickoffs"]:
        parser.error("Available kickoff times are " + ", ".join(venue["kickoffs"]))
    return args, venue


def launch():
    args, venue = options(sys.argv[1:])
    blender = args.blender or shutil.which("blender")
    if not blender and sys.platform == "darwin":
        blender = "/Applications/Blender.app/Contents/MacOS/Blender"
    if not blender or not Path(blender).is_file():
        raise SystemExit("Pass --blender with the full path to Blender 5.3.")
    model = ROOT / venue["blenderFile"]
    if not model.is_file():
        raise SystemExit(f"Missing stadium model at {model}")
    cmd = [blender]
    if args.render:
        cmd.append("--background")
    cmd.extend([str(model), "--python-exit-code", "1", "--python",
                str(Path(__file__).resolve()), "--", *sys.argv[1:]])
    raise SystemExit(subprocess.call(cmd))


def field_view():
    import bpy
    from mathutils import Vector
    args, venue = options(sys.argv[sys.argv.index("--") + 1:])
    base = bpy.data.scenes[venue["kickoffs"][args.kickoff]]
    # Make a new view without editing the camera cuts in the pregame scenes.
    scene = base.copy()
    scene.name = venue["name"] + "  |  Field view"
    scene.timeline_markers.clear()
    scene.sequence_editor_clear()
    scene.collection.children.unlink(scene.collection.children[venue["pregameCollection"]])
    scene.render.use_sequencer = False
    if scene.compositing_node_group:
        tree = scene.compositing_node_group.copy()
        scene.compositing_node_group = tree
        for node in tree.nodes:
            if node.type == "R_LAYERS":
                node.scene = scene
    field = venue["field"]
    east, _, turf = field["midfield"]
    line = field["goalLineY"][0] + 25 * YARD
    camera = bpy.data.objects.new("Offense  |  South 25", bpy.data.cameras.new("Field view"))
    scene.collection.objects.link(camera)
    camera.location = (east, line - 12 * YARD, turf + 5.5)
    focus = Vector((east, line + 12 * YARD, turf + 1.45))
    camera.rotation_euler = (focus - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.lens = 18.5
    camera.data.clip_end = 3000
    camera.data.passepartout_alpha = 1.0
    scene.camera = camera
    scene["Playback"] = "Field view from behind the south 25-yard line"
    scene["Guide"] = "Use Save As to keep your changes in a new file."
    bpy.context.window.scene = scene
    scene.frame_set(1)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.camera = camera
            space.region_3d.view_perspective = "CAMERA"
            space.overlay.show_overlays = False
    if args.render:
        scene.cycles.device = "CPU"
        scene.cycles.samples = 24
        scene.render.resolution_x = 1600
        scene.render.resolution_y = 900
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = str(args.render.resolve())
        bpy.ops.render.render(write_still=True, scene=scene.name)


if __name__ == "__main__":
    if "bpy" in sys.modules and "--" in sys.argv:
        field_view()
    else:
        launch()
