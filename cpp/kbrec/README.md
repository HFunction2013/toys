# kbrec

A Windows keyboard recorder in a single `.cpp` file. It polls `GetAsyncKeyState` for every
virtual-key code and appends what it sees to a log, tagging each line with the window that was
in focus — so the log reads as "in which application was which key pressed".

## Build

```bash
g++ keyboard_rec.cpp -o kbrec.exe        # MSVC or MinGW, Windows only
```

## Run

```bash
./kbrec.exe
```

Log path is hard-coded to `C:\Windows\Temp\system_log.txt` and opens in append mode, so
restarts add a `=== Keylogger Started: <timestamp> ===` separator instead of truncating the
earlier session. Window switches are logged as `Switched to: <title>`.

Only virtual-key names it knows are spelled out (`[ENTER]`, `[CTRL]`, `[F5]`, …); anything else
falls back to its numeric code. There is no UI and no exit path — it runs until the process is
killed.
