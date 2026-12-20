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

from core import ExportProcess


class FakeUV:
    def __init__(self, u, v):
        self.uv = [u, v]


class FakePolygon:
    def __init__(self, material_index=0, loop_start=0, loop_total=3):
        self.material_index = material_index
        self.loop_start = loop_start
        self.loop_total = loop_total


class FakeMaterial:
    def __init__(self, node_tree=None):
        self.node_tree = node_tree


class FakeMesh:
    def __init__(self, uv_layers=None, polygons=None, materials=None):
        self.uv_layers = uv_layers if uv_layers is not None else []
        self.polygons = polygons if polygons is not None else []
        self.materials = materials if materials is not None else []


class FakeUVLayer:
    def __init__(self, data):
        self.data = data


def make_process(meshes):
    bpy.data = types.SimpleNamespace(meshes=meshes)
    process = ExportProcess.ExportProcess("out.city.json", True)
    process.createJSONStruct()
    return process


def test_vertices_texture_skips_mesh_without_uv_layers():
    process = make_process([FakeMesh(polygons=[FakePolygon()])])

    process.getVerticesTexture()

    assert process.jsonExport["appearance"]["vertices-texture"] == []


def test_vertices_texture_skips_invalid_or_materialless_polygons():
    uv_layer = FakeUVLayer([FakeUV(0.5, 0.25)] * 3)
    meshes = [
        FakeMesh(
            uv_layers=[uv_layer],
            polygons=[FakePolygon(material_index=0)],
            materials=[],
        ),
        FakeMesh(
            uv_layers=[uv_layer],
            polygons=[FakePolygon(material_index=0)],
            materials=[None],
        ),
        FakeMesh(
            uv_layers=[uv_layer],
            polygons=[FakePolygon(material_index=0)],
            materials=[FakeMaterial(node_tree=None)],
        ),
    ]
    process = make_process(meshes)

    process.getVerticesTexture()

    assert process.jsonExport["appearance"]["vertices-texture"] == []


def test_vertices_texture_exports_uvs_for_textured_material():
    uv_layer = FakeUVLayer(
        [FakeUV(0.125, 0.5), FakeUV(0.25, 0.75), FakeUV(1.0, 0.0)]
    )
    mesh = FakeMesh(
        uv_layers=[uv_layer],
        polygons=[FakePolygon(material_index=0, loop_start=0, loop_total=3)],
        materials=[FakeMaterial(node_tree=types.SimpleNamespace(nodes=[1, 2, 3]))],
    )
    process = make_process([mesh])

    process.getVerticesTexture()

    assert process.jsonExport["appearance"]["vertices-texture"] == [
        [0.125, 0.5],
        [0.25, 0.75],
        [1.0, 0.0],
    ]