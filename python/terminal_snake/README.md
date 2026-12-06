# terminal_snake

Snake in the terminal, written against `curses` so the same file runs on Unix-likes and on
Windows (through `windows-curses`).

## Usage

```bash
python3 snake.py
```

On Windows install the shim first:

```bash
pip install -r requirements-windows.txt
```

Arrow keys steer, the game redraws inside the current terminal size and exits cleanly on
`q`/`Q`. Nothing to build, nothing to configure.
