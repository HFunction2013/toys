# toys

Small experiments, one-off programs and odd little ideas — collected in one place instead of
living in twenty separate repositories.

Every project keeps its **complete original git history**: the commits were rewritten only to
move each tree under its folder here, so `git log -- python/file-pic` still shows the real
history of that program, with original dates and authorship. The right-hand column links the
repository each folder was imported from.

## Layout

| Path | Language | What it is | Imported from |
|---|---|---|---|
| [`python/visualizers`](python/visualizers) | Python | Math/algorithm visualization sketches | [visualizers](https://github.com/HFunction2013/visualizers) |
| [`python/file-pic`](python/file-pic) | Python | Encode a file into a lossless PNG and read it back | [file-pic](https://github.com/HFunction2013/file-pic) |
| [`python/dpi_changer`](python/dpi_changer) | Python | Batch-generate one image at many target sizes | [dpi_changer](https://github.com/HFunction2013/dpi_changer) |
| [`python/terminal_snake`](python/terminal_snake) | Python | Terminal snake game (curses, cross-platform) | [terminal_snake](https://github.com/HFunction2013/terminal_snake) |
| [`python/echolang`](python/echolang) | Python | Interpreter for a palindromic esolang | [echolang](https://github.com/HFunction2013/echolang) |
| [`python/zipbin`](python/zipbin) | Python | Pack files into base85 text, and unpack them | [zipbin](https://github.com/HFunction2013/zipbin) |
| [`python/fake_encypted_zip`](python/fake_encypted_zip) | Python | Toggle the ZIP pseudo-encryption flag | [fake_encypted_zip](https://github.com/HFunction2013/fake_encypted_zip) |
| [`python/camping_master`](python/camping_master) | Python | Trees and Tents puzzle | [camping_master](https://github.com/HFunction2013/camping_master) |
| [`python/polyomino_finder`](python/polyomino_finder) | Python | Enumerate polyominoes (async search, text/image output) | [polyomino_finder](https://github.com/HFunction2013/polyomino_finder) |
| [`python/poly_coeff_from_values`](python/poly_coeff_from_values) | Python | Express polynomial coefficients as exact combinations of f(1)..f(n+1) | py-scripts |
| [`python/flask-oj`](python/flask-oj) | Python (Flask) | Online-judge site with daily check-in fortune draw — toy, do **not** expose publicly | — |
| [`cpp/kbrec`](cpp/kbrec) | C++ | Windows keyboard recorder | [kbrec](https://github.com/HFunction2013/kbrec) |
| [`cpp/crazy_fork`](cpp/crazy_fork) | C++ | Single-file crossroads game | [crazy_fork](https://github.com/HFunction2013/crazy_fork) |
| [`cpp/USB-Tools`](cpp/USB-Tools) | C++ | Small USB utilities | [USB-Tools](https://github.com/HFunction2013/USB-Tools) |
| [`cpp/SparseFileCreator`](cpp/SparseFileCreator) | C++ | Create 16 TB / 16 PB sparse files on Windows | [SparseFileCreator](https://github.com/HFunction2013/SparseFileCreator) |
| [`cpp/HZFYVM`](cpp/HZFYVM) | C++ | Single-header stack VM with a hand-assembled bytecode stream | [HZFYVM](https://github.com/HFunction2013/HZFYVM) |
| [`cpp/Brainfuck-Compiler`](cpp/Brainfuck-Compiler) | C++ | Windows bfc: embeds Brainfuck source into a stub interpreter exe | [Brainfuck-Compiler](https://github.com/HFunction2013/Brainfuck-Compiler) |
| [`c/terminal_video_player`](c/terminal_video_player) | C | Play a video as ASCII art in the terminal (FFmpeg) | [terminal_video_player](https://github.com/HFunction2013/terminal_video_player) |
| [`c/Ring3BSOD`](c/Ring3BSOD) | C | Two user-mode programs that trigger a bugcheck | [Ring3BSOD](https://github.com/HFunction2013/Ring3BSOD) |
| [`java/ImagePixelator`](java/ImagePixelator) | Java | Pixelate images at nine resolution levels | [ImagePixelator](https://github.com/HFunction2013/ImagePixelator) |
| [`web/chroma_drop`](web/chroma_drop) | HTML/JS | Single-file browser falling-colour game | [chroma_drop](https://github.com/HFunction2013/chroma_drop) |
| [`web/circuitJS-16bit-calculator`](web/circuitJS-16bit-calculator) | CircuitJS | 4-bit signed hex calculator as a circuit | [circuitJS-16bit-calculator](https://github.com/HFunction2013/circuitJS-16bit-calculator) |
| [`web/circuitJS-single`](web/circuitJS-single) | HTML/JS | CircuitJS1 bundled into one offline HTML file (GPL) | [circuitJS-single](https://github.com/HFunction2013/circuitJS-single) |
| [`notes/OI-Algorithms`](notes/OI-Algorithms) | Markdown | Competitive-programming algorithm notes | [OI-Algorithms](https://github.com/HFunction2013/OI-Algorithms) |
| [`misc/WenyanProject`](misc/WenyanProject) | Wenyan | Programs written in Classical Chinese | [WenyanProject](https://github.com/HFunction2013/WenyanProject) |
| [`misc/Fractal`](misc/Fractal) | Apophysis | Fractal-flame parameter files | [Fractal](https://github.com/HFunction2013/Fractal) |

## Conventions

Each folder is an independent little project with its own README and its own build or run
instructions — there is no shared build at the repository root, and nothing here depends on
anything else here. Browse the folder you care about and ignore the rest.

Projects that grew into real software (a language toolchain, a terminal chat client, a puzzle
solver with a GUI, Minecraft mods, …) deliberately stay in their own repositories.

## History

The import was done once, per project, by rewriting that project's commits so its files sit
under the folder it now occupies; every commit, author and date was preserved, and the tag
`import/<project>` marks the tip of each imported history. Each folder also keeps the LICENSE
file it originally shipped with.

## License

MIT — see [LICENSE](LICENSE), with one exception:

`web/circuitJS-single` redistributes CircuitJS1 and is **GPL v3** under its own
`LICENSE`. The repository-level MIT license does not extend to that folder.