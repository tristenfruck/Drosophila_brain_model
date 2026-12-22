"""Loads the fly connectome and drives the compiled engine."""
import ast, ctypes, json, os, pickle, re, shutil, subprocess
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
MAPS = {630: ('2023_03_23_completeness_630_final.csv', '2023_03_23_connectivity_630_final.parquet'),
        783: ('Completeness_783.csv', 'Connectivity_783.parquet')}   # FlyWire release: (neurons, wiring)
MN9 = [720575940660219265, 720575940645521262]  # proboscis motor neurons


def notebook_groups():
    """Neuron ID lists and single IDs, as defined by the authors in figures.ipynb."""
    cells = json.loads((REPO / 'figures.ipynb').read_text())['cells']
    src = '\n'.join(''.join(c['source']) for c in cells if c['cell_type'] == 'code')
    lists = {m[1]: ast.literal_eval(m[2])
             for m in re.finditer(r'^(neu_\w+)\s*=\s*(\[[\s\d,]*\])', src, re.M)}
    ids = {m[1]: int(m[2]) for m in re.finditer(r'^(id_\w+)\s*=\s*(\d{18})', src, re.M)}
    return lists, ids


class _PlainUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        raise pickle.UnpicklingError('only plain data is allowed')


def cell_types():
    with open(REPO / 'sez_neurons.pickle', 'rb') as f:
        return _PlainUnpickler(f).load()


def _library():
    src, out = HERE / 'engine.cpp', HERE / 'build' / 'engine.so'
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        out.parent.mkdir(exist_ok=True)
        compiler = next((c for c in ('/usr/bin/clang++', shutil.which('c++'), shutil.which('g++')) if c and os.path.exists(c)), None)
        if not compiler: raise SystemExit('A C++ compiler is needed. On a Mac, run: xcode-select --install')
        subprocess.run([compiler, '-O3', '-march=native', '-ffp-contract=fast', '-std=c++17',
                        '-shared', '-fPIC', str(src), '-o', str(out)], check=True)
    lib = ctypes.CDLL(str(out))
    P, I = ctypes.c_void_p, ctypes.c_int
    for name, res, args in [('sim_new', P, [I, P, P, P, ctypes.c_uint64]), ('sim_free', None, [P]),
                            ('sim_clear', None, [P]), ('sim_silence', None, [P, I, I]),
                            ('sim_rate', None, [P, I, ctypes.c_float]),
                            ('sim_step', ctypes.c_int64, [P, I, P])]:
        f = getattr(lib, name); f.restype, f.argtypes = res, args
    return lib


class Brain:
    def __init__(self, seed=1, version=630):
        cells, wiring = MAPS[version]
        self.ids = pd.read_csv(REPO / cells, index_col=0).index.to_numpy()
        self.n = len(self.ids)
        self.index = {int(f): i for i, f in enumerate(self.ids)}
        con = pd.read_parquet(REPO / wiring,
                              columns=['Presynaptic_Index', 'Postsynaptic_Index', 'Excitatory x Connectivity'])
        pre = con['Presynaptic_Index'].to_numpy()
        order = np.argsort(pre, kind='stable')
        self._post = con['Postsynaptic_Index'].to_numpy()[order].astype(np.int32)
        self._w = (con['Excitatory x Connectivity'].to_numpy()[order] * 0.275).astype(np.float32)
        self._start = np.concatenate([[0], np.cumsum(np.bincount(pre, minlength=self.n))]).astype(np.int64)
        self.connections = len(con)
        self.lib = _library()
        self.sim = self.lib.sim_new(self.n, self._start.ctypes.data, self._post.ctypes.data,
                                    self._w.ctypes.data, seed)

    def fork(self, seed):
        """A second, independent brain sharing the same wiring."""
        b = object.__new__(Brain); b.__dict__.update(self.__dict__)
        b.sim = self.lib.sim_new(self.n, self._start.ctypes.data, self._post.ctypes.data,
                                 self._w.ctypes.data, seed)
        return b

    def close(self):
        self.lib.sim_free(self.sim); self.sim = None

    def outputs(self, i):
        """(neurons, signed synapse counts) that neuron i talks to."""
        s = slice(self._start[i], self._start[i + 1])
        return self._post[s], np.rint(self._w[s] / 0.275).astype(int)

    def inputs(self, i):
        j = np.flatnonzero(self._post == i)
        return np.searchsorted(self._start, j, side='right') - 1, np.rint(self._w[j] / 0.275).astype(int)

    def drive(self, flyids, hz):
        for f in flyids:
            self.lib.sim_rate(self.sim, self.index[f], hz)

    def silence(self, i, on=True):
        self.lib.sim_silence(self.sim, int(i), int(on))

    def clear(self):
        self.lib.sim_clear(self.sim)

    def step(self, steps):
        """Advance by steps of 0.1 ms; returns spikes per neuron."""
        counts = np.zeros(self.n, np.int32)
        self.lib.sim_step(self.sim, steps, counts.ctypes.data)
        return counts
