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
from core.Material import Material


class FakeObjectData:
    def __init__(self):
        self.materials = []


class FakeImportedObject:
    def __init__(self):
        self.data = FakeObjectData()
        self.material_slots = self.data.materials
        self.active_material_index = None
        self.active_material = None
        self.selected = False

    def select_set(self, selected):
        self.selected = selected


def test_create_material_uses_current_object_instead_of_context_object():
    current_object = FakeImportedObject()
    created_material = {}

    def new_material(name):
        created_material["name"] = name
        return created_material

    bpy.data = types.SimpleNamespace(
        materials=types.SimpleNamespace(new=new_material)
    )
    bpy.context = types.SimpleNamespace(object=None)
    material = Material(
        "WallSurface",
        current_object,
        "building-1",
        False,
        "Building",
        0,
        0,
        {},
        "in.city.json",
        {},
    )

    material.createMaterial()

    assert current_object.data.materials == [None]
    assert current_object.active_material is created_material
    assert current_object.active_material_index == 0
    assert material.material is created_material
    assert created_material["CJEOtype"] == "WallSurface"


def test_execute_selects_new_object_without_lookup(monkeypatch):
    current_object = FakeImportedObject()
    city_object = ImportCityObject(
        {"type": "Building", "geometry": [{"type": "MultiSurface", "lod": 1}]},
        [],
        "building-1",
        False,
        {},
        "in.city.json",
    )
    monkeypatch.setattr(city_object, "createMesh", lambda *args: None)
    monkeypatch.setattr(
        city_object, "createObject", lambda mesh: current_object
    )
    monkeypatch.setattr(city_object, "createMaterials", lambda obj: None)
    monkeypatch.setattr(city_object, "uvMapping", lambda *args: None)
    bpy.data = types.SimpleNamespace(objects={})
    bpy.context = types.SimpleNamespace(
        view_layer=types.SimpleNamespace(objects=types.SimpleNamespace(active=None))
    )

    city_object.execute()

    assert current_object.selected is True
    assert bpy.context.view_layer.objects.active is current_object