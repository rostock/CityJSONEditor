import os
import sys
import types
from pathlib import Path

bpy = types.ModuleType("bpy")
bpy.__path__ = []
bpy_props = types.ModuleType("bpy.props")
for prop_name in (
    "BoolProperty",
    "EnumProperty",
    "StringProperty",
    "IntProperty",
    "FloatProperty",
):
    setattr(bpy_props, prop_name, lambda *args, **kwargs: None)
sys.modules.setdefault("bpy", bpy)
sys.modules.setdefault("bpy.props", bpy_props)
bpy.props = bpy_props
bpy_types = types.ModuleType("bpy.types")
bpy_types.Operator = type("Operator", (), {})
bpy_types.Menu = type("Menu", (), {})
bpy_types.PropertyGroup = type("PropertyGroup", (), {})
bpy_types.Panel = type("Panel", (), {})
sys.modules.setdefault("bpy.types", bpy_types)
bpy.types = bpy_types
bpy.utils = types.SimpleNamespace(
    register_class=lambda cls: None,
    unregister_class=lambda cls: None,
)
sys.modules.setdefault("bmesh", types.ModuleType("bmesh"))
bpy_extras = types.ModuleType("bpy_extras")
bpy_extras.__path__ = []
bpy_extras_io = types.ModuleType("bpy_extras.io_utils")
bpy_extras_io.ImportHelper = type("ImportHelper", (), {})
bpy_extras_io.ExportHelper = type("ExportHelper", (), {})
sys.modules.setdefault("bpy_extras", bpy_extras)
sys.modules.setdefault("bpy_extras.io_utils", bpy_extras_io)
bpy_extras.io_utils = bpy_extras_io
bpy.app = types.SimpleNamespace(background=False)
bpy.ops = types.SimpleNamespace()
bpy.context = types.SimpleNamespace()

from core import ExportProcess


class FakeImage:
    def __init__(self, name, filepath, file_format="PNG"):
        self.name = name
        self.filepath = filepath
        self.file_format = file_format


def test_export_textures_uses_image_collection_and_copies_image(tmp_path):
    source = tmp_path / "wood.png"
    source.write_bytes(b"fake-png")
    image = FakeImage("wood", str(source))
    bpy.data = types.SimpleNamespace(images=[image])
    output = tmp_path / "out.city.json"
    process = ExportProcess.ExportProcess(str(output), True)
    process.createJSONStruct()

    process.getTextures()

    assert [texture["image"] for texture in process.jsonExport["appearance"]["textures"]] == [
        "appearance/wood"
    ]
    exported = tmp_path / "appearance" / "wood.png"
    assert exported.read_bytes() == b"fake-png"


def test_export_textures_skips_targa_images_and_records_reference(tmp_path):
    source = tmp_path / "brick.tga"
    source.write_bytes(b"fake-tga")
    image = FakeImage("brick", str(source), file_format="TARGA")
    bpy.data = types.SimpleNamespace(images=[image])
    output = tmp_path / "out.city.json"
    process = ExportProcess.ExportProcess(str(output), True)
    process.createJSONStruct()

    process.getTextures()

    assert process.jsonExport["appearance"]["textures"] == []
    assert not (tmp_path / "appearance").exists()