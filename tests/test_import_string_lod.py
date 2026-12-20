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


from core.CityObject import ImportCityObject


def make_city_object(lod):
    return ImportCityObject(
        {
            "type": "Building",
            "geometry": [{"type": "MultiSurface", "lod": lod}],
        },
        [],
        "building-1",
        False,
        {},
        "in.city.json",
    )


def test_import_accepts_string_lod():
    city_object = make_city_object("2.2")

    assert city_object.objectLOD == 2


def test_import_accepts_numeric_lod():
    city_object = make_city_object(2)

    assert city_object.objectLOD == 2


def test_import_defaults_missing_lod_to_zero():
    city_object = ImportCityObject(
        {
            "type": "Building",
            "geometry": [{"type": "MultiSurface"}],
        },
        [],
        "building-1",
        False,
        {},
        "in.city.json",
    )

    assert city_object.objectLOD == 0