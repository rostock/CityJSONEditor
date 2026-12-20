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


from core import ImportProcess


class FakeImportCityObject:
    created = []

    def __init__(self, obj, vertices, obj_id, *args):
        self.obj = obj
        self.obj_id = obj_id
        FakeImportCityObject.created.append(obj_id)

    def execute(self):
        pass


def test_create_city_objects_skips_objects_without_geometry(monkeypatch):
    FakeImportCityObject.created = []
    process = ImportProcess.ImportProcess("in.city.json", False)
    process.data = {
        "CityObjects": {
            "building": {
                "type": "Building",
                "children": ["building-part"],
            },
            "building-part": {
                "type": "BuildingPart",
                "parents": ["building"],
                "geometry": [
                    {
                        "type": "MultiSurface",
                        "lod": "2",
                        "boundaries": [[[0, 1, 2]]],
                    }
                ],
            },
            "empty": {"type": "Building"},
        }
    }
    process.vertices = []
    monkeypatch.setattr(
        ImportProcess, "ImportCityObject", FakeImportCityObject
    )

    process.createCityObjects()

    assert FakeImportCityObject.created == ["building-part"]