import sys
import types

bpy = sys.modules.setdefault("bpy", types.ModuleType("bpy"))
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


class FakeBlendObject:
    def __init__(self, name, obj_type):
        self.name = name
        self.type = obj_type


class FakeCityObject:
    def __init__(self, obj, last_vertex_index, *args):
        self.obj = obj
        self.vertices = [[1.0, 2.0, 3.0]]
        self.json = {obj.name: {"type": "Building"}}
        self.lastVertexIndex = last_vertex_index

    def execute(self):
        pass


def test_create_city_object_skips_camera_and_light(monkeypatch):
    bpy.data = types.SimpleNamespace(
        objects=[
            FakeBlendObject("Camera", "CAMERA"),
            FakeBlendObject("Cube", "MESH"),
            FakeBlendObject("Light", "LIGHT"),
        ]
    )
    bpy.context = types.SimpleNamespace(
        scene=types.SimpleNamespace(
            world={"X_Origin": 0, "Y_Origin": 0, "Z_Origin": 0}
        )
    )
    process = ExportProcess.ExportProcess("out.city.json", False)
    process.createJSONStruct()
    monkeypatch.setattr(ExportProcess, "ExportCityObject", FakeCityObject)

    process.createCityObject()

    assert list(process.jsonExport["CityObjects"]) == ["Cube"]
    assert len(process.jsonExport["vertices"]) == 1