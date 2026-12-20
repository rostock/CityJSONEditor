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

from core import ImportProcess


def test_uncompressed_without_metadata_uses_vertex_minimum_as_origin():
    process = ImportProcess.ImportProcess("in.city.json", False)
    process.data = {
        "vertices": [[10, 20, 30], [12, 22, 34]],
    }

    process.getTransformationParameters()

    assert process.worldOrigin == [10, 20, 30]
    assert process.scaleParam == [1, 1, 1]
    assert process.unScaledVertices == [[0, 0, 0], [2, 2, 4]]


def test_uncompressed_without_metadata_handles_empty_vertices():
    process = ImportProcess.ImportProcess("in.city.json", False)
    process.data = {"vertices": []}

    process.getTransformationParameters()

    assert process.worldOrigin == [0, 0, 0]
    assert process.scaleParam == [1, 1, 1]
    assert process.unScaledVertices == []


def test_uncompressed_with_metadata_extent_uses_extent_origin():
    process = ImportProcess.ImportProcess("in.city.json", False)
    process.data = {
        "vertices": [[101, 201, 6]],
        "metadata": {"geographicalExtent": [100, 200, 5, 110, 210, 15]},
    }

    process.getTransformationParameters()

    assert process.worldOrigin == [100, 200, 5]
    assert process.scaleParam == [1, 1, 1]
    assert process.unScaledVertices == [[1, 1, 1]]


def test_transform_parameters_are_preserved():
    process = ImportProcess.ImportProcess("in.city.json", False)
    process.data = {
        "vertices": [[1, 2, 3]],
        "transform": {
            "scale": [0.001, 0.001, 0.001],
            "translate": [100, 200, 300],
        },
        "metadata": {},
    }

    process.getTransformationParameters()

    assert process.worldOrigin == [100, 200, 300]
    assert process.scaleParam == [0.001, 0.001, 0.001]
    assert process.unScaledVertices == [[1, 2, 3]]


def test_create_world_properties_without_reference_system():
    world = {}
    bpy.context = types.SimpleNamespace(scene=types.SimpleNamespace(world=world))
    process = ImportProcess.ImportProcess("in.city.json", False)
    process.data = {"metadata": {}}
    process.worldOrigin = [10, 20, 30]

    process.createWorldProperties()

    assert "CRS" not in world
    assert world["X_Origin"] == 10
    assert world["Y_Origin"] == 20
    assert world["Z_Origin"] == 30


def test_create_world_properties_with_reference_system():
    world = {}
    bpy.context = types.SimpleNamespace(scene=types.SimpleNamespace(world=world))
    process = ImportProcess.ImportProcess("in.city.json", False)
    process.data = {"metadata": {"referenceSystem": "EPSG:4326"}}
    process.worldOrigin = [10, 20, 30]

    process.createWorldProperties()

    assert world["CRS"] == "EPSG:4326"