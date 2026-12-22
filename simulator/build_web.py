"""Builds the no-install web version into ../docs (served by GitHub Pages).

Needs a clang that can target WebAssembly, for example from Homebrew's llvm or conda's clang.
"""
import glob, gzip, json, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from brain import Brain, HERE, REPO

OUT = REPO / 'docs'


def varints(v):
    v = v.astype(np.uint32); n = 1 + (v > 127) + (v > 16383)
    assert v.max() < 1 << 21
    out = np.zeros(n.sum(), np.uint8); at = np.r_[0, np.cumsum(n)[:-1]]
    for k in range(3):
        m = n > k; out[at[m] + k] = ((v[m] >> (7 * k)) & 127) | ((n[m] > k + 1) << 7)
    return out.tobytes()


def leb(n):
    out = b''
    while True:
        out += bytes([n & 127 | (128 if n > 127 else 0)]); n >>= 7
        if not n: return out


def read_leb(b, p):
    v = s = 0
    while True:
        v |= (b[p] & 127) << s; s += 7; p += 1
        if b[p - 1] < 128: return v, p


def compile_wasm():
    """Compile to one self-contained object and export its function, so no linker is needed."""
    tools = [os.environ.get('WASM_CLANG'), *glob.glob('/usr/local/opt/llvm*/bin/clang'), *glob.glob('/opt/homebrew/opt/llvm*/bin/clang'),
             str(Path(sys.executable).parent / 'clang'), shutil.which('clang')]
    clang = next((c for c in tools if c and os.path.exists(c) and
                  'wasm32' in subprocess.run([c, '--print-targets'], capture_output=True, text=True).stdout), None)
    if not clang: raise SystemExit('No clang with WebAssembly support found. Set WASM_CLANG to one.')
    obj = HERE / 'build' / 'engine.o'; obj.parent.mkdir(exist_ok=True)
    subprocess.run([clang, '--target=wasm32', '-O3', '-msimd128', '-ffreestanding', '-fno-builtin', '-nostdlib', '-c',
                    str(HERE / 'web' / 'engine.c'), '-o', str(obj)], check=True)
    b = obj.read_bytes(); p, parts, imported = 8, {}, 0
    while p < len(b):
        kind = b[p]; size, q = read_leb(b, p + 1); body = b[q:q + size]; p = q + size
        if kind: parts[kind] = body
    assert parts[3][0] == 1 and 11 not in parts, 'expected exactly one function and no data'
    parts[7] = b'\x01' + leb(8) + b'sim_step' + b'\x00' + leb(imported)
    order = [k for k in (1, 2, 3, 4, 5, 6, 7, 9, 10) if k in parts]
    return b[:8] + b''.join(bytes([k]) + leb(len(parts[k])) + parts[k] for k in order)


def main():
    import neurons
    b = Brain(); pre = np.repeat(np.arange(b.n), np.diff(b._start)); w = np.rint(b._w / 0.275).astype(int)
    o = np.lexsort((b._post, pre)); post, w = b._post[o].astype(np.int64), w[o]
    gap = np.diff(post, prepend=0); first = b._start[:-1][np.diff(b._start) > 0]; gap[first] = post[first]
    sign = np.ones(b.n, int); neg = np.unique(pre[w < 0]); sign[neg] = -1
    assert (np.sign(w) == sign[pre]).all(), 'each neuron must be purely excitatory or inhibitory'
    raw = b.ids.astype('<u8').tobytes() + (np.diff(b._start) * sign).astype('<i4').tobytes() + varints(gap) + varints(np.abs(w))
    packed = gzip.compress(raw, 9, mtime=0)
    OUT.mkdir(exist_ok=True)
    (OUT / 'brain.bin.gz').write_bytes(packed)
    (OUT / 'brain.json').write_text(json.dumps(dict(neurons.collect(b), n=b.n, edges=len(post), packed=len(packed))))
    (OUT / 'engine.wasm').write_bytes(compile_wasm())
    page = (HERE / 'index.html').read_text(); mark = '<script src="fly3d.js"></script>\n<script>\nconst $='
    assert page.count(mark) == 1
    (OUT / 'index.html').write_text(page.replace(mark, '<script src="local.js"></script>\n' + mark))
    for f in ('local.js', 'worker.js', 'sim.js'): shutil.copy(HERE / 'web' / f, OUT / f)
    for f in ('fly3d.js', 'experiments.js'): shutil.copy(HERE / f, OUT / f)
    (OUT / '.nojekyll').touch()
    print('\n'.join(f'{f.stat().st_size / 1e6:8.2f} MB  {f.name}' for f in sorted(OUT.iterdir())))


if __name__ == '__main__': main()
