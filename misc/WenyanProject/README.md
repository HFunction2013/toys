# WenyanProject

Programs written in **文言 (wenyan-lang)**, the classical-Chinese programming language. The tree
is a small library rather than one program: each folder is a self-contained piece with its own
`序.wy` entry file, its own README, and examples where they make sense.

## Layout

| Path | What it is |
|---|---|
| `藏書樓/` | the collection proper — one folder per topic, each with its own README |
| `化境之術/`, `快照秘術/`, `恍惚/`, `決策術館/`, `算經之二/`, `簡化運算/` | standalone pieces kept at the top level |
| `吉司機線段樹.wy` / `.cpp` | segment tree, in wenyan and the C++ variant |
| `render.cmd`, `compile.cmd`, `execute.cmd` | Windows helpers that call the `wenyan` CLI |
| `j2f.py` | simplified → traditional Chinese converter (OpenCC), used while writing the sources |

## Requirements

```bash
npm install -g @wenyanlang/cli
```

Then, inside a folder:

```bash
wenyan 序.wy              # run
wenyan 序.wy --render     # compile to JavaScript
```

Filenames and identifiers are traditional Chinese on purpose — the language's phrases read
better that way. `j2f.py` reads lines from stdin and prints the converted form; `q` quits.
