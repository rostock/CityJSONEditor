import sys
import types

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

from core import ExportProcess, ImportProcess


class FakeWorld(dict):
    pass


def test_export_metadata_skips_missing_crs():
    bpy.context = types.SimpleNamespace(
        scene=types.SimpleNamespace(world=FakeWorld())
    )
    process = ExportProcess.ExportProcess("out.city.json", False)
    process.createJSONStruct()

    process.getMetadata()

    assert "referenceSystem" not in process.jsonExport["metadata"]


def test_export_metadata_keeps_existing_crs():
    bpy.context = types.SimpleNamespace(
        scene=types.SimpleNamespace(world=FakeWorld(CRS="EPSG:4326"))
    )
    process = ExportProcess.ExportProcess("out.city.json", False)
    process.createJSONStruct()

    process.getMetadata()

    assert process.jsonExport["metadata"]["referenceSystem"] == "EPSG:4326"


def test_export_transform_defaults_origins_to_zero():
    bpy.context = types.SimpleNamespace(
        scene=types.SimpleNamespace(world=FakeWorld())
    )
    process = ExportProcess.ExportProcess("out.city.json", False)
    process.createJSONStruct()

    process.getTransform()

    assert process.jsonExport["transform"]["translate"] == [0.0, 0.0, 0.0]


def test_export_transform_uses_world_origins():
    world = FakeWorld(X_Origin=10, Y_Origin=20, Z_Origin=30)
    bpy.context = types.SimpleNamespace(scene=types.SimpleNamespace(world=world))
    process = ExportProcess.ExportProcess("out.city.json", False)
    process.createJSONStruct()

    process.getTransform()

    assert process.jsonExport["transform"]["translate"] == [10, 20, 30]


def test_toggle_console_is_skipped_on_non_windows(monkeypatch):
    calls = []
    monkeypatch.setattr(ImportProcess.sys, "platform", "darwin")
    monkeypatch.setattr(bpy, "app", types.SimpleNamespace(background=False))
    monkeypatch.setattr(
        bpy,
        "ops",
        types.SimpleNamespace(
            wm=types.SimpleNamespace(console_toggle=lambda: calls.append("called"))
        ),
    )

    ImportProcess.toggle_console()

    assert calls == []


def test_toggle_console_ignores_missing_operator_on_windows(monkeypatch):
    def missing_operator():
        raise AttributeError("Calling operator 'wm.console_toggle' error")

    monkeypatch.setattr(ImportProcess.sys, "platform", "win32")
    monkeypatch.setattr(bpy, "app", types.SimpleNamespace(background=False))
    monkeypatch.setattr(
        bpy,
        "ops",
        types.SimpleNamespace(wm=types.SimpleNamespace(console_toggle=missing_operator)),
    )

    ImportProcess.toggle_console()


def test_toggle_console_is_skipped_in_background_mode(monkeypatch):
    calls = []
    monkeypatch.setattr(ImportProcess.sys, "platform", "win32")
    monkeypatch.setattr(bpy, "app", types.SimpleNamespace(background=True))
    monkeypatch.setattr(
        bpy,
        "ops",
        types.SimpleNamespace(
            wm=types.SimpleNamespace(console_toggle=lambda: calls.append("called"))
        ),
    )

    ImportProcess.toggle_console()

    assert calls == []