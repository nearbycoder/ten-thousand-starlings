#!/usr/bin/env python3
"""Turns one bloodshot export (hero, middle, far, perched, map card) into the game's files, and checks them.
   pack.py <export.glb> <kind name> <out dir> [--size 1024] [--only-hero]"""
import sys, json, struct, io
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')     # small sums: threads only burn the machine
import numpy as np
from PIL import Image

def read(path):
    d = open(path, 'rb').read(); n = struct.unpack_from('<I', d, 12)[0]
    return json.loads(d[20:20 + n]), d[20 + n + 8:]
def acc(js, bn, i):
    a = js['accessors'][i]; bv = js['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    dt = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; o = bv.get('byteOffset', 0) + a.get('byteOffset', 0); st = bv.get('byteStride', 0) or w * np.dtype(dt).itemsize
    r = np.ndarray((a['count'], w), dt, bn, o, (st, np.dtype(dt).itemsize)); return r.copy()
def image(js, bn, tex):
    im = js['images'][js['textures'][tex]['source']]; bv = js['bufferViews'][im['bufferView']]; return Image.open(io.BytesIO(bn[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]))

def write(path, P, N, U, I, maps=None, col=None, name='bird'):
    bn = bytearray(); views = []; accs = []
    def push(b, target=None):
        while len(bn) % 4: bn.append(0)
        v = {'buffer': 0, 'byteOffset': len(bn), 'byteLength': len(b)}
        if target: v['target'] = target
        bn.extend(b); views.append(v); return len(views) - 1
    def arr(a, typ, comp, target, mm=False):
        d = {'bufferView': push(a.tobytes(), target), 'componentType': comp, 'count': len(a), 'type': typ}
        if mm: d['min'] = [float(x) for x in a.min(0)]; d['max'] = [float(x) for x in a.max(0)]
        accs.append(d); return len(accs) - 1
    at = {'POSITION': arr(P.astype('<f4'), 'VEC3', 5126, 34962, True), 'NORMAL': arr(N.astype('<f4'), 'VEC3', 5126, 34962), 'TEXCOORD_0': arr(U.astype('<f4'), 'VEC2', 5126, 34962)}
    if col is not None: at['COLOR_0'] = arr(np.concatenate([col, np.ones((len(col), 1))], 1).astype('<f4'), 'VEC4', 5126, 34962)
    ix = arr(I.astype('<u2').reshape(-1), 'SCALAR', 5123, 34963)
    mat = {'name': name, 'pbrMetallicRoughness': {'metallicFactor': 0.0, 'roughnessFactor': 1.0 if maps else 0.55}, 'doubleSided': False}
    js = {'asset': {'version': '2.0', 'generator': 'bloodshot + pack.py'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}],
          'meshes': [{'name': name, 'primitives': [{'attributes': at, 'indices': ix, 'material': 0}]}], 'materials': [mat]}
    if maps:
        js['images'] = []; js['textures'] = []; js['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]
        for k, im in maps.items():
            b = io.BytesIO(); im.save(b, 'PNG', optimize=True); js['images'].append({'bufferView': push(b.getvalue()), 'mimeType': 'image/png', 'name': f'{name}_{k}'}); js['textures'].append({'source': len(js['images']) - 1, 'sampler': 0}); t = len(js['textures']) - 1
            if k == 'col': mat['pbrMetallicRoughness']['baseColorTexture'] = {'index': t}
            if k == 'nrm': mat['normalTexture'] = {'index': t}
            if k == 'orm': mat['pbrMetallicRoughness']['metallicRoughnessTexture'] = {'index': t}; mat['occlusionTexture'] = {'index': t}
    js['bufferViews'] = views; js['accessors'] = accs
    while len(bn) % 4: bn.append(0)
    js['buffers'] = [{'byteLength': len(bn)}]; j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(bn)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bn), 0x004E4942) + bytes(bn))

def check(path, name):
    js, bn = read(path); p = js['meshes'][0]['primitives'][0]; P = acc(js, bn, p['attributes']['POSITION']); N = acc(js, bn, p['attributes']['NORMAL']); U = acc(js, bn, p['attributes']['TEXCOORD_0']); I = acc(js, bn, p['indices']).reshape(-1, 3).astype(int)
    fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); area = np.linalg.norm(fn, axis=1); vn = N[I].mean(1); out = (np.einsum('ij,ij->i', fn, vn) > 0).mean()
    vol = np.einsum('ij,ij->i', P[I[:, 0]], np.cross(P[I[:, 1]], P[I[:, 2]])).sum() / 6
    bad = not (np.isfinite(P).all() and np.isfinite(N).all() and np.isfinite(U).all())
    s = P.max(0) - P.min(0); print(f'{name:18s} tris {len(I):5d} verts {len(P):5d} size {s.round(3)} min {P.min(0).round(3)} max {P.max(0).round(3)} facing {out:.3f} vol {vol:.5f} thin {(area < 1e-10).sum()} uv {U.min().round(3)}..{U.max().round(3)} maps {[i["name"].split("_")[-1] for i in js.get("images", [])]}{"  NON-FINITE" if bad else ""}')
    return not bad and out > 0.985

def main():
    a = sys.argv; src, name, out = a[1], a[2], a[3]; size = int(a[a.index('--size') + 1]) if '--size' in a else 1024
    psize = int(a[a.index('--perch') + 1]) if '--perch' in a else 512
    js, bn = read(src); m0 = js['materials'][js['meshes'][js['nodes'][0]['mesh']]['primitives'][0]['material']]
    col = image(js, bn, m0['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGB'); nrm = image(js, bn, m0['normalTexture']['index']).convert('RGB'); orm = image(js, bn, m0['pbrMetallicRoughness']['metallicRoughnessTexture']['index']).convert('RGB')
    m1 = js['materials'][js['meshes'][js['nodes'][4]['mesh']]['primitives'][0]['material']]; ext = image(js, bn, m1['pbrMetallicRoughness']['baseColorTexture']['index']).convert('RGB'); hero_only = '--only-hero' in a; ms = []
    for i in range(1 if hero_only else 4):
        pr = js['meshes'][js['nodes'][i]['mesh']]['primitives'][0]; ms.append((acc(js, bn, pr['attributes']['POSITION']).astype(float), acc(js, bn, pr['attributes']['NORMAL']).astype(float), acc(js, bn, pr['attributes']['TEXCOORD_0']), acc(js, bn, pr['indices']).reshape(-1, 3)))
    sys.exit(0 if finish(ms, col, nrm, orm, ext, name, out, size, psize, hero_only) else 1)
def finish(ms, col, nrm, orm, ext, name, out, size, psize, hero_only):
    def fit(im, n): return im if im.width == n else im.resize((n, n), Image.LANCZOS)
    def fitn(im, n):
        q = np.asarray(fit(im, n)).astype(float) / 127.5 - 1; q /= np.maximum(np.linalg.norm(q, axis=2, keepdims=True), 1e-6); return Image.fromarray(((q * 0.5 + 0.5) * 255).round().astype(np.uint8))
    lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    # far birds carry one colour for each vertex and no maps, so the occlusion must be in that colour (matt feathers have a lifted colour under a dark occlusion)
    lit = lin(np.asarray(col.convert('RGB')).astype(float) / 255) * (np.asarray(orm.convert('RGB').resize(col.size, Image.BILINEAR)).astype(float)[:, :, :1] / 255)
    k = col.width // 64; soft = lit.reshape(64, k, 64, k, 3).mean((1, 3))
    def far(P, U, I, n=14):
        # wings and tail: the vertex colours which, spread over the triangles, come closest to the painted bird (least squares, weighed by area)
        # body and small parts: the mean of the paint around the vertex, else a white belly climbs onto the dark back
        g = np.array([(a + 1 / 3, b + 1 / 3) for a in range(n) for b in range(n - a)]) / n; w = np.stack([1 - g.sum(1), g[:, 0], g[:, 1]], 1); w = np.clip(w, 0, 1); w /= w.sum(1, keepdims=True)
        uv = np.einsum('sk,tkc->tsc', w, U[I]); h = lit.shape[0]; c = lit[np.clip((uv[:, :, 1] * h).astype(int), 0, h - 1), np.clip((uv[:, :, 0] * h).astype(int), 0, h - 1)]
        area = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1) + 1e-9; area /= area.mean()
        A = np.zeros((len(P), len(P))); B = np.zeros((len(P), 3)); M = np.einsum('sk,sl->kl', w, w) / len(w); R = np.einsum('sk,tsc->tkc', w, c) / len(w)
        for k in range(3):
            np.add.at(B, I[:, k], R[:, k] * area[:, None])
            for l in range(3): np.add.at(A, (I[:, k], I[:, l]), M[k, l] * area)
        # a little pull towards the plain mean around each vertex keeps the fit calm
        d = np.zeros(len(P)); m = np.zeros((len(P), 3)); mean = c.mean(1)
        for k in range(3): np.add.at(d, I[:, k], area); np.add.at(m, I[:, k], mean * area[:, None])
        q = 0.06 * d; best = np.clip(np.linalg.solve(A + np.diag(q + 1e-9), B + m / np.maximum(d, 1e-9)[:, None] * q[:, None]), 0.002, 1)
        near = soft[np.clip((U[:, 1] * 64).astype(int), 0, 63), np.clip((U[:, 0] * 64).astype(int), 0, 63)]
        return np.where((U[:, :1] < 0.66) & ((U[:, 1:] < 0.807) | (U[:, :1] < 0.487)), best, near)
    ok = True
    for i, lod in enumerate(['l0', 'l1', 'l2', 'perch']):
        if hero_only and i > 0: break
        P, N, U, I = ms[i]
        fn = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1); I = I[fn > 1e-10]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        if lod == 'perch': P = P * [-1, 1, -1]; N = N * [-1, 1, -1]      # Unity's importer mirrors X, so -X here is +X in the game
        elif not hero_only: k = 1.0 / (P[:, 0].max() - P[:, 0].min()); P = P * k if abs(k - 1) < 0.1 else P
        P = np.round(P, 6); used = np.unique(I); mp = np.zeros(len(P), int); mp[used] = np.arange(len(used)); P, N, U, I = P[used], N[used], U[used], mp[I]
        f = f'{out}/{name}.glb' if hero_only else f'{out}/{name}_{lod}.glb'
        if lod in ('l1', 'l2'):
            c = far(P, U, I); write(f, P, N, U, I, None, c, f'{name}_{lod}')
        else:
            n = size if lod == 'l0' else psize; write(f, P, N, U, I, {'col': fit(col, n), 'nrm': fitn(nrm, n), 'orm': fit(orm, n // 2)}, None, name if hero_only else f'{name}_{lod}')
        ok &= check(f, f'{name}_{lod}')
    if not hero_only: fit(ext, size // 2).save(f'{out}/{name}_l0_ext.png', optimize=True)
    return ok
if __name__ == '__main__': main()
