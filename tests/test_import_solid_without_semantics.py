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


from core import CityObject as CityObjectModule
from core.CityObject import ImportCityObject


class FakeMesh:
    pass


class FakeMaterial:
    created = []

    def __init__(self, *args):
        FakeMaterial.created.append(args)

    def execute(self):
        pass


def test_solid_without_semantics_is_skipped(monkeypatch):
    FakeMaterial.created = []
    monkeypatch.setattr(CityObjectModule, "Material", FakeMaterial)
    city_object = ImportCityObject(
        {
            "type": "Building",
            "geometry": [
                {
                    "type": "Solid",
                    "lod": 2,
                    "boundaries": [[[[0, 1, 2]]]],
                }
            ],
        },
        [],
        "building-1",
        False,
        {},
        "in.city.json",
    )

    city_object.createMaterials(object())

    assert FakeMaterial.created == []


def test_empty_semantics_values_are_skipped(monkeypatch):
    FakeMaterial.created = []
    monkeypatch.setattr(CityObjectModule, "Material", FakeMaterial)
    city_object = ImportCityObject(
        {
            "type": "Building",
            "geometry": [
                {
                    "type": "Solid",
                    "lod": 2,
                    "boundaries": [[[[0, 1, 2]]]],
                    "semantics": {
                        "surfaces": [{"type": "WallSurface"}],
                        "values": [],
                    },
                }
            ],
        },
        [],
        "building-1",
        False,
        {},
        "in.city.json",
    )

    city_object.createMaterials(object())

    assert FakeMaterial.created == []