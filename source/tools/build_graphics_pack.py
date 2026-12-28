Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
"""Build a separate Xbox/Unity 3.4 asset root; never rewrite original assets.

Dependency: UnityPy 1.25.4 in work/unity-libs. Old v8 files use absolute object
offsets and a trailing metadata block. Preserve that layout instead of using
the library's v9+ layout. All original physics objects must remain identical.
"""
from pathlib import Path
import copy
import hashlib
import json
import math
import shutil
import struct
import sys
import os

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(os.environ.get('FROGGER_UNITY_LIBS', ROOT / 'work' / 'unity-libs'))))
import attrs
import UnityPy
from UnityPy.streams import EndianBinaryWriter
from UnityPy.export.Texture2DConverter import image_to_texture2d, swap_bytes_for_xbox
from PIL import Image

SOURCE = ROOT / 'assets'
DEST = ROOT / 'assets-enhanced'
PHYSICS = {54, 56, 57, 64, 65, 114, 135, 136}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save_v8(asset):
    assert asset.header.version == 8 and not asset.big_id_enabled
    meta = EndianBinaryWriter(endian=asset.header.endian)
    data = EndianBinaryWriter(endian=asset.header.endian)
    data.write(b'\0' * 16)  # Object table offsets include the physical header.
    meta.write_string_to_null(asset.unity_version)
    meta.write_int(asset._m_target_platform)
    meta.write_int(len(asset.types))
    for typ in asset.types:
        typ.write(asset, meta, False)
    meta.write_int(asset.big_id_enabled)
    meta.write_int(len(asset.objects))
    for obj in sorted(asset.objects.values(), key=lambda obj: obj.path_id):
        obj.write(asset.header, meta, data)
        data.align_stream(8)
    meta.write_int(len(asset.externals))
    for external in asset.externals:
        external.write(asset.header, meta)
    meta.write_string_to_null(asset.userInformation)
    metadata = bytes([asset.header.endian == '>']) + meta.bytes
    return struct.pack('>4I', len(metadata), len(data.bytes) + len(metadata), 8, 0) + data.bytes[16:] + metadata


class Pack:
    def __init__(self):
        self.assets = {}
        self.changes = {}

    def file(self, name):
        if name not in self.assets:
            self.assets[name] = UnityPy.load(str(SOURCE / 'Media' / name)).assets[0]
        return self.assets[name]

    def mark(self, name, description):
        self.changes.setdefault(name, []).append(description)

    def resolve(self, asset, pointer):
        file_id = pointer['m_FileID']
        target = asset if not file_id else self.file(Path(asset.externals[file_id-1].path).name)
        return target, target.objects[pointer['m_PathID']]

    def new_object(self, target, source, tree):
        typ = next((t for t in target.types if t.class_id == source.type_id), None)
        if typ is None and source.serialized_type is not None:
            typ = copy.deepcopy(source.serialized_type)
            target.types.append(typ)
        obj = attrs.evolve(source, assets_file=target, path_id=max(target.objects)+1,
                           serialized_type=typ, data=source.get_raw_data(), byte_start=0)
        target.objects[obj.path_id] = obj
        obj.save_typetree(tree)
        return obj

    def remap(self, value, source, target):
        if isinstance(value, dict):
            if set(value) == {'m_FileID', 'm_PathID'} and value['m_PathID']:
                file_name = source.name if not value['m_FileID'] else Path(source.externals[value['m_FileID']-1].path).name
                if file_name == target.name:
                    return {'m_FileID': 0, 'm_PathID': value['m_PathID']}
                index = next((i for i, e in enumerate(target.externals) if Path(e.path).name.lower() == file_name.lower()), None)
                assert index is not None, (source.name, target.name, file_name)
                return {'m_FileID': index+1, 'm_PathID': value['m_PathID']}
            return {k: self.remap(v, source, target) for k, v in value.items()}
        if isinstance(value, (tuple, list)):
            return type(value)(self.remap(v, source, target) for v in value)
        return value

    def texture(self, asset_name, path_id, filename, size, fmt=10):
        source = ROOT / 'graphics-pack/source' / filename
        if not source.exists():
            raise FileNotFoundError(source)
        file = self.file(asset_name)
        obj = file.objects[path_id]
        texture = obj.read()
        image = Image.open(source).convert('RGBA')
        # GPU format normalization of the generated source; retain its content.
        image = image.resize(size, Image.Resampling.LANCZOS)
        assert fmt in (10,12) and int(texture.m_TextureFormat)==fmt
        if fmt==12:
            # Alpha carries cutout/specular data in the shipped shader. Preserve
            # that original data channel; only the generated diffuse RGB changes.
            image.putalpha(texture.image.getchannel('A').resize(size,Image.Resampling.LANCZOS))
        data = bytearray()
        mip = image
        while True:
            encoded, encoded_fmt = image_to_texture2d(mip, fmt)
            assert int(encoded_fmt) == fmt
            data.extend(encoded)
            if mip.size == (1, 1):
                break
            mip = mip.resize((max(1, mip.width//2), max(1, mip.height//2)), Image.Resampling.LANCZOS)
        texture.image_data = bytes(swap_bytes_for_xbox(data))
        texture.m_Width, texture.m_Height = size
        texture.m_TextureFormat = fmt  # Keep original Xbox DXT1/DXT5 channel layout.
        texture.m_MipMap = True
        texture.m_CompleteImageSize = len(data)
        texture.m_TextureSettings.m_FilterMode = 2
        texture.m_TextureSettings.m_Aniso = 16
        texture.save()
        # Decode the packed result again, including the Xbox endian conversion.
        decoded = texture.image
        assert decoded.size == size
        self.mark(file.name, dict(texture=texture.m_Name, path_id=path_id, source=filename, size=size, format=fmt, alpha='original' if fmt==12 else 'opaque', mip_bytes=len(data), source_sha256=sha(source.read_bytes())))

    def scenery(self, name):
        file = self.file(name)
        objects = dict(file.objects)
        gos = {i: o.read_typetree() for i, o in objects.items() if o.type.name == 'GameObject'}
        transforms = {i: o.read_typetree() for i, o in objects.items() if o.type.name == 'Transform'}
        world_cache = {}
        materials = {}

        def world(i):
            if not i:
                return [[1., 0., 0., 0.], [0., 1., 0., 0.], [0., 0., 1., 0.], [0., 0., 0., 1.]]
            if i in world_cache:
                return world_cache[i]
            t = transforms[i]
            q = t['m_LocalRotation'];x,y,z,w = (q[k] for k in 'xyzw')
            r = [[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                 [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                 [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]
            m = [[r[a][b]*t['m_LocalScale']['xyz'[b]] for b in range(3)]+[t['m_LocalPosition']['xyz'[a]]] for a in range(3)] + [[0,0,0,1]]
            p = world(t['m_Father']['m_PathID'])
            result = [[sum(p[a][k]*m[k][b] for k in range(4)) for b in range(4)] for a in range(4)]
            world_cache[i] = result
            return result

        def inverse_direction(matrix, vector):
            a,b,c = [row[:3] for row in matrix[:3]]
            det = a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
            assert abs(det) > 1e-8
            inverse = [[b[1]*c[2]-b[2]*c[1],a[2]*c[1]-a[1]*c[2],a[1]*b[2]-a[2]*b[1]],
                       [b[2]*c[0]-b[0]*c[2],a[0]*c[2]-a[2]*c[0],a[2]*b[0]-a[0]*b[2]],
                       [b[0]*c[1]-b[1]*c[0],a[1]*c[0]-a[0]*c[1],a[0]*b[1]-a[1]*b[0]]]
            return [sum(inverse[i][j]*vector[j] for j in range(3))/det for i in range(3)]

        for go_id, go in gos.items():
            components = {kind: pointer['m_PathID'] for kind, pointer in go['m_Component']}
            if go['m_Name'] == 'UI_GradientMesh':
                assert not any(c in components for c in PHYSICS-{114})
                go['m_Layer'] = 13  # World-only: excluded by the original HUD mask.
                objects[go_id].save_typetree(go)
                self.mark(name, dict(world_only_background=go_id))
            if not all(k in components for k in [4,33,23]):
                continue
            transform_id = components[4]
            transform = transforms[transform_id]
            renderer = objects[components[23]].read_typetree()
            if go['m_Name'] == 'Grass' and not transform['m_Children'] and renderer['m_Enabled']:
                # Render-only child: all original transforms and colliders stay
                # unchanged. Preserve texture density with a private material.
                child = copy.deepcopy(go)
                child['m_Name'] = 'PC_Wide_Grass';child['m_Layer'] = 13;child['m_Component'] = []
                child_obj = self.new_object(file, objects[go_id], child)
                child_transform = copy.deepcopy(transform)
                child_transform.update(m_GameObject={'m_FileID':0,'m_PathID':child_obj.path_id},
                    m_LocalPosition={'x':0.,'y':0.,'z':0.}, m_LocalRotation={'x':0.,'y':0.,'z':0.,'w':1.},
                    m_LocalScale={'x':3.,'y':1.,'z':1.}, m_Father={'m_FileID':0,'m_PathID':transform_id}, m_Children=[])
                child_tr = self.new_object(file, objects[transform_id], child_transform)
                transform['m_Children'].append({'m_FileID':0,'m_PathID':child_tr.path_id})
                objects[transform_id].save_typetree(transform)
                go['m_Component'] = [(k,r) for k,r in go['m_Component'] if k not in (33,23)]
                objects[go_id].save_typetree(go)
                for kind in [33,23]:
                    component = objects[components[kind]].read_typetree()
                    component['m_GameObject'] = {'m_FileID':0,'m_PathID':child_obj.path_id}
                    if kind == 23:
                        for j, pointer in enumerate(component['m_Materials']):
                            material_file, material_obj = self.resolve(file, pointer)
                            key = material_file.name, material_obj.path_id
                            if key not in materials:
                                material = self.remap(material_obj.read_typetree(), material_file, file)
                                material['m_Name'] = 'PC_Wide_'+material['m_Name']
                                for _, texture in material['m_SavedProperties']['m_TexEnvs']:
                                    old = texture['m_Scale']['x']
                                    texture['m_Scale']['x'] *= 3
                                    texture['m_Offset']['x'] -= old  # Keep the original centre phase.
                                materials[key] = self.new_object(file, material_obj, material).path_id
                            component['m_Materials'][j] = {'m_FileID':0,'m_PathID':materials[key]}
                    objects[components[kind]].save_typetree(component)
                child['m_Component'] = [(4,{'m_FileID':0,'m_PathID':child_tr.path_id})]+[(k,{'m_FileID':0,'m_PathID':components[k]}) for k in [33,23]]
                child_obj.save_typetree(child)
                self.mark(name, dict(wide_grass=go_id))
            if 'tunnel' not in go['m_Name'].lower() or transform['m_Children'] or not renderer['m_Enabled']:
                continue
            matrix = world(transform_id)
            x,y,z = (matrix[a][3] for a in range(3))
            if not (8 < abs(x) < 24 and -35 < z < 8 and -4 < y < 10):
                continue
            mesh_filter = objects[components[33]].read_typetree()
            _, mesh_obj = self.resolve(file, mesh_filter['m_Mesh'])
            mesh = mesh_obj.read_typetree()
            extent = mesh['m_LocalAABB']['m_Extent']
            width = 2*sum(abs(matrix[0][a])*extent['xyz'[a]] for a in range(3))
            if not (1 < width < 15):
                continue
            parent_id = transform['m_Father']['m_PathID']
            if not parent_id:
                continue
            parent = transforms[parent_id]
            for n in range(1,4):
                delta = inverse_direction(world(parent_id), [math.copysign(width*.9*n,x),0,0])
                child = copy.deepcopy(go)
                child.update(m_Name='PC_Scenery_'+go['m_Name']+'_'+str(n),m_Layer=13,m_Tag=0,m_Component=[])
                child_obj = self.new_object(file,objects[go_id],child)
                refs = []
                for kind in [4,33,23]:
                    value = copy.deepcopy(transform if kind==4 else objects[components[kind]].read_typetree())
                    value['m_GameObject'] = {'m_FileID':0,'m_PathID':child_obj.path_id}
                    if kind==4:
                        for a,key in enumerate('xyz'):value['m_LocalPosition'][key]+=delta[a]
                        value['m_Children']=[]
                    new = self.new_object(file,objects[components[kind]],value)
                    refs.append((kind,{'m_FileID':0,'m_PathID':new.path_id}))
                    if kind==4:parent['m_Children'].append({'m_FileID':0,'m_PathID':new.path_id})
                child['m_Component']=refs;child_obj.save_typetree(child)
            objects[parent_id].save_typetree(parent)
            self.mark(name, dict(scenery_tunnel=go_id,copies=3))

    def build(self):
        assert DEST.resolve().parent==ROOT.resolve() and DEST.name.startswith('assets-enhanced')
        definitions=json.loads((ROOT/'tools/graphics_textures.json').read_text(encoding='utf-8'))
        missing=[spec['source'] for spec in definitions if not (ROOT/'graphics-pack/source'/spec['source']).is_file()]
        if missing:raise FileNotFoundError('Missing graphics sources: '+', '.join(missing))
        shutil.copytree(SOURCE, DEST, dirs_exist_ok=True)
        for spec in definitions:
            self.texture(spec['asset'],spec['id'],spec['source'],tuple(spec['size']),spec.get('format',10))
        for scene in sorted((SOURCE/'Media').glob('level*')):
            self.scenery(scene.name)
        manifest = {'version':2,'unity':'3.4.1f5','changes':{},'original_files':{}}
        for name, changes in self.changes.items():
            original = self.file(name)
            data = save_v8(original)
            checked = UnityPy.load(data).assets[0]
            source = UnityPy.load(str(SOURCE/'Media'/name)).assets[0]
            for id, obj in source.objects.items():
                if obj.class_id in PHYSICS:
                    assert obj.get_raw_data() == checked.objects[id].get_raw_data(), (name,id,'physics/script changed')
            assert len(checked.objects) == len(original.objects)
            target = DEST/'Media'/name
            temporary = target.with_suffix(target.suffix+'.tmp')
            temporary.write_bytes(data);temporary.replace(target)
            manifest['changes'][name] = {'sha256':sha(data),'objects':len(checked.objects),'edits':changes}
        for file in SOURCE.rglob('*'):
            if file.is_file():manifest['original_files'][str(file.relative_to(SOURCE))]=sha(file.read_bytes())
        (DEST/'graphics-pack.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        print('Built',len(self.changes),'separate asset files; all original physics/scripts unchanged')


if __name__ == '__main__':
    if len(sys.argv)>1:
        DEST=ROOT/sys.argv[1]
        if DEST.resolve().parent!=ROOT.resolve() or not DEST.name.startswith('assets-enhanced'):
            raise ValueError('Destination must be a separate directory within the project')
    Pack().build()


