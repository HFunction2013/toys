# circuitJS-single

[CircuitJS1](https://github.com/pfalstad/circuitjs1) — Paul Falstad's browser circuit
simulator — packaged as **one self-contained HTML file** that runs offline: no server, no
build step, no network. Open the file in a browser and simulate.

## The file

`circuitJS-single-offline.html` (~2.2 MB) is the whole application — JavaScript, CSS and
assets inlined — so it works from a `file://` URL or from a USB stick on a machine with no
internet access.

It is **not in this repository's history** — the file was committed once in the very first
commit, removed again a few commits later, and that blob has since been filtered out of history so
a plain `git clone` stays small. Get it from the **`legacy-assets` release** of this repository,
which holds the exact bytes that shipped with the old `circuitJS-single` release
(`release-v1.0.0`, sha256 `d557f85ad6c515c6726a58e9ec5c15e2b79c4c3f2d9d17b6c7f374f8c9091b28`).

## Usage

Open the HTML, then use CircuitJS as usual: **File → Open File** to load a `.txt` circuit.
The circuits from this repository's sibling folder
[`web/circuitJS-16bit-calculator`](../circuitJS-16bit-calculator) load straight into it.

## License

**GPL v3**, not MIT — see [LICENSE](LICENSE). This folder is a redistribution of CircuitJS1,
which is GPL; the repository-level MIT license does not apply to it. Upstream:
[pfalstad/circuitjs1](https://github.com/pfalstad/circuitjs1), online at
[falstad.com/circuit](https://www.falstad.com/circuit/).

## Why it exists

`falstad.com/circuit` needs a network and the upstream build produces a multi-file bundle.
This is the "put it on a machine that has no internet" version. The sibling
[`web/circuitJS-16bit-calculator`](../circuitJS-16bit-calculator) is a circuit *file* for it,
not another build.
