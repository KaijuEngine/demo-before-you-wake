"""Lossless transport filter for Before You Wake's Kaiju web release.

Run after the ordinary release export and spring.py. Requires NumPy and Node.js 18+ for the round-trip test.
Example: python tools/web_pack.py build/web "C:/staging/Before You Wake"
The output directory must be empty, with the matching wasm_exec.js in its parent.
The original index, asset lengths, CRCs and chunk boundaries remain unchanged.
"""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import struct
import subprocess
import numpy as np


def word(buf, offset):
    return struct.unpack_from('<I', buf, offset)[0]


def index(data):
    assets = {}
    i = 18
    for _ in range(word(data, 6)):
        end = data.index(0, i)
        name = data[i:end].decode()
        offset, size = struct.unpack_from('<QI', data, end+1)
        if offset + size > len(data):
            raise ValueError('Invalid archive entry ' + name)
        assets[name] = offset, size
        i = end + 17
    if i != 18 + struct.unpack_from('<Q', data, 10)[0]:
        raise ValueError('Unexpected Kaiju archive format')
    return assets


def geometry_pages(data, assets):
    # KVG1 metadata stores the number of indices per cluster. Page vertices
    # precede the uint16 indices and contain 16 little-endian float words.
    groups = {}
    for name, (off, size) in assets.items():
        if not name.startswith('.vg/') or name.count('/') != 1 or data[off:off+4] != b'KVG1':
            continue
        asset = name[4:].split('#')[0]
        section = word(data, off+4)
        i = off + 48
        for group in range(word(data, off+32)):
            count = word(data, i+24)
            i += 28
            indices = sum(word(data, i+j*12+8) for j in range(count))
            i += 12*count
            page, length = assets[f'.vg/{asset}/{section}/{group}']
            n, extra = divmod(length-2*indices, 64)
            if extra or n <= 0 or i > off+size:
                raise ValueError('Unexpected KVG1 vertex layout')
            groups.setdefault((asset, section), []).append((page, n))
    return groups


def accessor(doc, start, number, kind, component):
    acc = doc['accessors'][number]
    view = doc['bufferViews'][acc['bufferView']]
    if ('sparse' in acc or 'byteStride' in view or view.get('buffer', 0)
            or acc['componentType'] != component or acc['type'] != kind):
        return None
    return (start + view.get('byteOffset', 0) + acc.get('byteOffset', 0), acc['count'])


def compact_pages(data, doc, start, primitive, pages):
    # Match the *bytes* of the complete vertex, including signed zeros.
    # Unmatched vertices are carried verbatim so nothing gets quantized.
    fields = [('POSITION','VEC3',12), ('NORMAL','VEC3',12),
              ('TEXCOORD_0','VEC2',8), ('COLOR_0','VEC4',16)]
    streams = []
    for name, kind, width in fields:
        if name not in primitive['attributes']:
            return None
        stream = accessor(doc, start, primitive['attributes'][name], kind, 5126)
        if not stream or (streams and streams[0][1] != stream[1]):
            return None
        streams.append(stream)
    offsets = [s[0] for s in streams]
    pos, normal, uv, color = offsets
    count = streams[0][1]
    view = memoryview(data)
    table = {}
    for v in range(count):
        vertex = (data[pos:pos+12] + data[normal:normal+12] + bytes(16)
                  + data[uv:uv+8] + data[color:color+16])
        table[bytes(vertex)] = v+1
        pos, normal, uv, color = pos+12, normal+12, uv+8, color+16
    records = []
    for base, n in pages:
        refs = np.empty(n, dtype='<u4')
        literals = bytearray()
        for v in range(n):
            i = base+64*v
            vertex = bytes(view[i:i+64])
            refs[v] = table.get(vertex, 0)
            if not refs[v]:
                literals.extend(vertex)
        if len(literals) > 32*n:
            continue
        # Byte planes give gzip long runs of zero high bytes.
        packed = refs.view('u1').reshape(n,4).T.tobytes() + literals
        view[base:base+64*n] = packed.ljust(64*n, b'\0')
        records.extend((base, n))
    return offsets + [count, records] if records else None


def pack(data):
    assets = index(data)
    pages = geometry_pages(data, assets)
    recipe = dict(vertices=[], indices=[])
    done = set()
    for name, (off, size) in assets.items():
        if data[off:off+4] != b'glTF' or word(data, off+4) != 2:
            continue
        end = off+20+word(data, off+12)
        doc = json.loads(data[off+20:end])
        start = end+8
        for section, mesh in enumerate(doc.get('meshes', [])):
            prim = mesh['primitives'][0]
            if (name, section) in pages:
                record = compact_pages(data, doc, start, prim, pages[name, section])
                if record:
                    recipe['vertices'].append(record)
            # Delta coding the original triangle index buffer is reversible
            # modulo 2^32. Leave unsupported streams completely untouched.
            if 'indices' not in prim:
                continue
            idx = accessor(doc, start, prim['indices'], 'SCALAR', 5125)
            if not idx or idx in done:
                continue
            done.add(idx)
            base, count = idx
            arr = np.frombuffer(data, '<u4', count, base)
            diff = np.diff(arr, prepend=np.zeros(1, dtype='<u4'))
            arr.view('u1')[:] = diff.view('u1').reshape(count,4).T.flatten()
            recipe['indices'].append(idx)
    return recipe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    src, dst = args.source, args.output
    if dst.exists() and any(dst.iterdir()):
        raise ValueError('Choose an empty staging folder')
    if (src/'wasm_exec.js').read_bytes() != (dst.parent/'wasm_exec.js').read_bytes():
        raise ValueError('The parent Go runtime does not match this release')
    html = (src/'index.html').read_text(encoding='utf8')
    loader = (src/'main.js').read_text(encoding='utf8')
    manifest = json.loads(re.search(r'id="parts">(\[.*?\])</script>',html).group(1))
    attach = '    globalThis.kaijuArchives ='
    if (loader.count('async function startGame()') != 1
            or html.count('src="wasm_exec.js"') != 1 or loader.count(attach) != 1
            or any(not re.fullmatch(r'game\.dat(?:\.\d+)?\.gz', x['Name']) for x in manifest)):
        raise ValueError('Unsupported web launcher or texture variants')
    # Newer Kaiju exports already contain the lossless geometry decoder and
    # recipe. Running the legacy filter on that stream would pack it twice.
    if 'id="geometry"' in html:
        if 'unpackGeometry(data,' not in loader:
            raise ValueError('Missing Kaiju geometry decoder')
        dst.mkdir(exist_ok=True)
        digest = sha256((html + loader).encode('utf8'))
        for name in ['game.wasm.gz', *(part['Name'] for part in manifest)]:
            content = (src/name).read_bytes()
            inflated = gzip.decompress(content)
            if name == 'game.wasm.gz':
                if not inflated.startswith(b'\0asm'):
                    raise ValueError('Invalid WebAssembly module')
            elif len(inflated) != next(p['Bytes'] for p in manifest if p['Name'] == name):
                raise ValueError('Incorrect chunk length')
            digest.update(content)
            (dst/name).write_bytes(content)
        publish(dst, html, loader, digest.hexdigest()[:16])
        return
    data = bytearray()
    for part in manifest:
        buf = gzip.decompress((src/part['Name']).read_bytes())
        if len(buf) != part['Bytes']:
            raise ValueError('Incorrect chunk length')
        data.extend(buf)
    digest = sha256(data).hexdigest()
    recipe = pack(data)
    print('Archive SHA-256', digest)
    print('Mesh sections',len(recipe['vertices']),'index buffers',len(recipe['indices']),flush=True)
    decoder = Path(__file__).with_name('web_unpack.js').read_text(encoding='utf8')
    call = '    unpackGeometry(data, ' + json.dumps(recipe,separators=(',',':')) + ');\n'
    loader = loader.replace(attach, call+attach)
    loader = loader.replace('async function startGame()', decoder+'\nasync function startGame()')
    dst.mkdir(exist_ok=True)
    # Address all pieces by release. GitHub Pages may cache yesterday's
    # decoder or chunk under a stable name after the manifest changes.
    version = sha256(loader.encode('utf8') + (src/'game.wasm.gz').read_bytes() + digest.encode()).hexdigest()[:16]
    (dst/'game.wasm.gz').write_bytes((src/'game.wasm.gz').read_bytes())
    offset = 0
    for part in manifest:
        end = offset + part['Bytes']
        chunk = gzip.compress(memoryview(data)[offset:end],compresslevel=8,mtime=0)
        (dst/part['Name']).write_bytes(chunk)
        offset = end
    # Test the shipping decoder, including its handling of unaligned offsets,
    # against the full pre-pack archive before writing the launch page.
    check = """
const fs = require("node:fs");
const zlib = require("node:zlib");
const crypto = require("node:crypto");
const parts = JSON.parse(process.argv[2]);
const data = Buffer.concat(parts.map(p => zlib.gunzipSync(fs.readFileSync(p.Name))));
""" + decoder + call + """
const digest = crypto.createHash("sha256").update(data).digest("hex");
if (digest !== process.argv[3]) throw Error("Geometry archive mismatch: " + digest);
console.log("Verified reconstructed archive", digest);
"""
    subprocess.run(['node','-',json.dumps(manifest),digest], input=check,
                   cwd=dst, encoding='utf8', check=True)
    publish(dst, html, loader, version)


def publish(dst, html, loader, version):
    if loader.count('fetch(name,') != 1 or html.count('src="main.js"') != 1:
        raise ValueError('Unsupported release URL layout')
    loader = loader.replace('fetch(name,', 'fetch(name + "?v=' + version + '",')
    html = html.replace('src="main.js"', 'src="main.js?v=' + version + '"')
    (dst/'main.js').write_bytes(loader.encode('utf8'))
    html = html.replace('src="wasm_exec.js"', 'src="../wasm_exec.js"')
    (dst/'index.html').write_bytes(html.encode('utf8'))
    print('Release bytes',sum(f.stat().st_size for f in dst.iterdir()))


if __name__ == '__main__':
    main()

