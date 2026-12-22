# Live fly brain simulator

Poke a simulated fruit fly brain in real time: 127,400 neurons and 14.7 million connections, in your browser.

![The simulator: a cartoon fly eating, its circuit map, and a neuron inspector](screenshot.png)

**[Try it in your browser](https://tristenfruck.github.io/Drosophila_brain_model/)**, nothing to install. It loads about 30 MB, then the whole
brain runs inside the page. A computer is best; phones may run short of memory.

## Run it on your own computer

This version is faster, and you can build on it.

You need Python 3.10 or newer and a C++ compiler (on a Mac, `xcode-select --install`).

```bash
git clone https://github.com/tristenfruck/Drosophila_brain_model
cd Drosophila_brain_model/simulator
./start.command
```

The first start sets up `simulator/.venv` if numpy, pandas and pyarrow are missing. Then open
http://127.0.0.1:8791. The page is only reachable from your own computer. Press Ctrl+C to stop.
If the port is taken, use `FLY_PORT=9000 ./start.command`.

Developed and tested on an Intel Mac. The engine also compiles for Apple chips, but has not been run on
one. Linux should work and is untested. Windows is not supported.

## What you can do

- **Drag sugar, bitter, water or dust onto the fly** and watch it eat or groom. It is a 3D model: drag the scene to look around it.
- **Follow the signal** on the 3D circuit map, from the senses to the behaviour neurons.
- **Inspect any neuron:** see its strongest connections, poke it, or switch it off.
- **Run the fuse test:** it switches off up to 100 busy neurons one by one and shows which ones matter.

## What is real

The wiring, the neuron equations and the firing are the model from the paper. The body is a cartoon: its mouth
follows the MN9 feeding motor neurons, and its front legs follow the aDN1/aDN2 grooming neurons. Flying is
only an animation, though the fly lands when its feeding or grooming neurons fire. The model
has no learning, hormones, vision input, muscles or background activity, so an unstimulated fly is silent.

## Accuracy

`engine.cpp` reimplements `../model.py` for speed. With identical non-random input for 60 ms, it gave the same
spike count as Brian2 for every neuron. Against the published sugar example (100 Hz, 30 trials), firing rates
correlate at 0.9994. Run `python check_accuracy.py` to repeat that second comparison.

The web version (`web/`) uses the same engine compiled to WebAssembly and passes the same exact test. After changing
`index.html` or `web/`, run `python build_web.py` to rebuild `../docs`, which GitHub Pages serves.

## Credit

The model, data and neuron lists are by Philip Shiu, Nico Spiller and colleagues
([original repository](https://github.com/philshiu/Drosophila_brain_model),
[paper](https://www.biorxiv.org/content/10.1101/2023.05.02.539144v1)), built on the
[FlyWire](https://flywire.ai/) connectome. The simulator was written with Claude Code. MIT license, as in `../LICENSE`.
