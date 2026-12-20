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


def test_create_object_falls_back_to_scene_collection():
    linked = []
    new_object = {}

    class Collection:
        def __init__(self):
            self.objects = types.SimpleNamespace(link=linked.append)

    scene_collection = Collection()
    bpy.data = types.SimpleNamespace(
        collections=types.SimpleNamespace(get=lambda name: None),
        objects=types.SimpleNamespace(new=lambda name, mesh: new_object),
    )
    bpy.context = types.SimpleNamespace(
        scene=types.SimpleNamespace(collection=scene_collection)
    )
    city_object = ImportCityObject(
        {"type": "Building", "geometry": [{"type": "MultiSurface", "lod": 1}]},
        [],
        "building-1",
        False,
        {},
        "in.city.json",
    )

    result = city_object.createObject(object())

    assert result is new_object
    assert linked == [new_object]
    assert new_object["cityJSONType"] == "Building"
    assert new_object["LOD"] == 1