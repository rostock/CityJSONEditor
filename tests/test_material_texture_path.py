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



from core.Material import Material


class FakeNode:
    def __init__(self, name="node"):
        self.name = name
        self.image = None
        self.outputs = [object()]
        self.inputs = [object()]


class FakeNodes:
    def __init__(self):
        self.nodes = {"Principled BSDF": FakeNode("Principled BSDF")}

    def get(self, name):
        return self.nodes.get(name)

    def new(self, kind):
        node = FakeNode(kind)
        self.nodes[kind] = node
        return node


class FakeMaterialData:
    def __init__(self):
        self.use_nodes = False
        self.node_tree = types.SimpleNamespace(
            nodes=FakeNodes(),
            links=types.SimpleNamespace(new=lambda *args: None),
        )


def test_set_texture_resolves_image_relative_to_model(tmp_path):
    loaded_paths = []
    bpy.data = types.SimpleNamespace(
        images=types.SimpleNamespace(
            load=lambda path: loaded_paths.append(path) or object()
        )
    )
    model_path = tmp_path / "model.city.json"
    material = Material(
        "WallSurface",
        object(),
        "building-1",
        True,
        "Building",
        0,
        0,
        {"appearance": {"textures": [{"image": "appearance/wood.png"}]}},
        str(model_path),
        {"texture": {"default": {"values": [[[[0]]]]}}},
    )
    material.material = FakeMaterialData()

    material.setTexture()

    assert loaded_paths == [str(tmp_path / "appearance" / "wood.png")]