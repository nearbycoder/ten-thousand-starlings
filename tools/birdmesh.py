#!/usr/bin/env python3
"""Turn the bloodshot bird GLBs into what FlockView loads: <name>.bytes (mesh, see FlockViewMeshes.cs Geo.Read) and <name>_col/_nrm/_orm.png.
   birdmesh.py <folder with .glb> <Resources/Birds folder> [names...]      Skips birds that have not changed. Raw glTF numbers are kept: right-handed
   counter-clockwise reads as clockwise in Unity, so the front faces stay the front."""
import sys, os, io, json, struct, glob
import numpy as np
from PIL import Image

CT = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def load(path):
    d = open(path, 'rb').read(); assert d[:4] == b'glTF'; o = 12; js = None; bn = b''
    while o < len(d):
        n, t = struct.unpack_from('<I4s', d, o); c = d[o + 8:o + 8 + n]; o += 8 + n
        if t == b'JSON': js = json.loads(c)
        elif t[:3] == b'BIN': bn = c
    return js, bn

def acc(js, bn, i):
    a = js['accessors'][i]; v = js['bufferViews'][a['bufferView']]; f, sz = CT[a['componentType']]; nc = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0) or sz * nc
    r = np.ndarray((a['count'], nc), dtype=np.dtype(f).newbyteorder('<'), buffer=bn, offset=o, strides=(st, sz)).copy()
    if a.get('normalized'): r = r.astype(np.float32) / np.iinfo(np.dtype(f)).max
    return r

def world(js):
    """mesh index -> node matrix"""
    out = []
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
        t = np.array(n.get('translation', [0, 0, 0]), float); s = np.array(n.get('scale', [1, 1, 1]), float); x, y, z, w = n.get('rotation', [0, 0, 0, 1])
        r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        m = np.eye(4); m[:3, :3] = r * s; m[:3, 3] = t; return m
    def walk(i, m):
        n = js['nodes'][i]; k = m @ mat(n)
        if 'mesh' in n: out.append((n['mesh'], k))
        for c in n.get('children', []): walk(c, k)
    for r in js['scenes'][js.get('scene', 0)]['nodes']: walk(r, np.eye(4))
    return out

def region(u, v):
    """part number from the shared atlas in models/birds/bird.blood (origin bottom left)"""
    p = np.zeros(len(u)); w = (u < 0.66) & (v > 0.193); p[w] = 1; p[(u < 0.487) & (v <= 0.193)] = 2; p[(u >= 0.487) & (u < 0.794) & (v <= 0.193)] = 5
    s = (u >= 0.794) & (v <= 0.193); cx = (u - 0.797) / 0.199 > 0.5; cy = (v - 0.004) / 0.184 > 0.5
    p[s & ~cx & cy] = 3; p[s & cx & cy] = 4; p[s & ~cx & ~cy] = 6; p[s & cx & ~cy] = 0; return p

def main():
    src, dst = sys.argv[1], sys.argv[2]; only = sys.argv[3:]; os.makedirs(dst, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(src, '*.glb'))):
        name = os.path.splitext(os.path.basename(path))[0]; perch = name.endswith('_perch')
        if only and name not in only: continue
        out = os.path.join(dst, name + '.bytes')
        if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(path) and not only: continue
        js, bn = load(path); P, N, U, T, C = [], [], [], [], []; base = 0; mats = set(); painted = False
        for mi, m in world(js):
            nm = np.linalg.inv(m[:3, :3]).T
            for pr in js['meshes'][mi]['primitives']:
                at = pr['attributes']; p = acc(js, bn, at['POSITION']) @ m[:3, :3].T + m[:3, 3]; n = acc(js, bn, at['NORMAL']) @ nm.T; u = acc(js, bn, at['TEXCOORD_0']) if 'TEXCOORD_0' in at else np.zeros((len(p), 2))
                t = acc(js, bn, pr['indices']).ravel().astype(np.int64) if 'indices' in pr else np.arange(len(p)); P.append(p); N.append(n); U.append(u); T.append(t + base); base += len(p)
                if 'COLOR_0' in at: C.append(acc(js, bn, at['COLOR_0'])[:, :3].astype(np.float32)); painted = True
                else: C.append(np.ones((len(p), 3), np.float32))
                if 'material' in pr: mats.add(pr['material'])
        P = np.concatenate(P); N = np.concatenate(N); U = np.concatenate(U).astype(np.float32); T = np.concatenate(T); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        U[:, 1] = 1 - U[:, 1]                                                                    # glTF counts from the top
        part = region(U[:, 0], U[:, 1])
        if perch:                                                                                # whichever way along X the bill points, it becomes +Z
            up = P[:, 1] > P[:, 1].max() * 0.7; k = 1 if P[up, 0].max() > -P[up, 0].min() else -1
            P = np.stack([-k * P[:, 2], P[:, 1], k * P[:, 0]], 1); N = np.stack([-k * N[:, 2], N[:, 1], k * N[:, 0]], 1)
        col = np.concatenate(C) if painted else np.full((len(P), 3), -1, np.float32)             # linear colour for each vertex, or -1: look in the texture
        v = np.concatenate([P, N, U, part[:, None], col], 1).astype('<f4')
        open(out, 'wb').write(b'BRD2' + struct.pack('<II', len(P), len(T)) + v.tobytes() + T.astype('<i4').tobytes())
        done = []
        if mats:
            mt = js['materials'][sorted(mats)[0]]; pb = mt.get('pbrMetallicRoughness', {})
            for key, tx in (('_col', pb.get('baseColorTexture')), ('_nrm', mt.get('normalTexture')), ('_orm', pb.get('metallicRoughnessTexture') or mt.get('occlusionTexture'))):
                if not tx: continue
                im = js['images'][js['textures'][tx['index']]['source']]; bv = js['bufferViews'][im['bufferView']]; o = bv.get('byteOffset', 0); im = Image.open(io.BytesIO(bn[o:o + bv['byteLength']])).convert('RGB')
                im.save(os.path.join(dst, name + key + '.png'), optimize=False); done.append(f'{key}{im.size}')
        e = os.path.join(src, name + '_ext.png')
        if os.path.exists(e): Image.open(e).convert('RGB').save(os.path.join(dst, name + '_ext.png')); done.append('_ext')
        lo, hi = P.min(0), P.max(0); cnt = {int(k): int(c) for k, c in zip(*np.unique(part, return_counts=True))}
        print(name, len(P), 'verts', len(T) // 3, 'tris', 'box', np.round(lo, 3), np.round(hi, 3), 'parts', cnt, *done)
main()
