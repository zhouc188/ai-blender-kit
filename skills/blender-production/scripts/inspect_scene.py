"""Read-only inspection of the active Blender scene. Run via blender --python."""
import argparse
import json
import os
from pathlib import Path
import sys

import bpy


def image_status(image):
    if image.packed_files:
        return "packed" if image.source not in {"TILED", "SEQUENCE"} else "review"
    if image.source in {"GENERATED", "VIEWER"}:
        return "internal"
    if image.source not in {"FILE", "MOVIE"}:
        return "review"
    if not image.filepath:
        return "missing"
    if image.filepath.startswith("//") and not (image.library or bpy.data.filepath):
        return "review"
    path = bpy.path.abspath(image.filepath, library=image.library)
    if not os.path.isabs(path):
        return "review"
    return "found" if os.path.isfile(path) else "missing_or_inaccessible"


def inspect():
    scene = bpy.context.scene
    meshes = []
    cameras = []
    for obj in sorted(scene.objects, key=lambda item: item.name):
        if obj.type == "CAMERA":
            cameras.append(obj.name)
        if obj.type != "MESH":
            continue
        mesh = obj.data
        meshes.append({
            "name": obj.name,
            "vertices": len(mesh.vertices),
            "faces": len(mesh.polygons),
            # Each n-gon contributes n-2 triangles before modifiers.
            "triangles": len(mesh.loops) - 2 * len(mesh.polygons),
            "uv_layers": len(mesh.uv_layers),
            "dimensions_bu": list(obj.dimensions),
            "scale": list(obj.scale),
            "modifiers": [mod.type for mod in obj.modifiers],
            "hide_render": obj.hide_render,
        })

    images = [
        {"name": image.name, "source": image.source, "status": image_status(image)}
        for image in sorted(bpy.data.images, key=lambda item: item.name)
    ]
    return {
        "blender": bpy.app.version_string,
        "scene": scene.name,
        "frame": scene.frame_current,
        "unit_system": scene.unit_settings.system,
        "scale_length": scene.unit_settings.scale_length,
        "active_camera": scene.camera.name if scene.camera else None,
        "cameras": cameras,
        "mesh_count": len(meshes),
        "faces": sum(m["faces"] for m in meshes),
        "triangles": sum(m["triangles"] for m in meshes),
        "meshes": meshes,
        "file_images": images,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Create a new JSON file exclusively")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    report = json.dumps(inspect(), ensure_ascii=False, allow_nan=False)
    if args.output:
        with args.output.open("x", encoding="utf-8") as target:
            target.write(report + "\n")
    else:
        print("SCENE_JSON " + report)


if __name__ == "__main__":
    main()
