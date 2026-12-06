# terminal_video_player

Play a video as ASCII art in the terminal. FFmpeg decodes, `swscale` converts every frame to
grayscale at the requested character width, and the frame is written out as text; with `-a`
the audio track is resampled and played through SDL2 so picture and sound stay together.

## Build

```bash
# Linux / macOS
gcc -O2 terminal_video_player.c -o terminal_video_player \
    $(pkg-config --cflags --libs libavformat libavcodec libswscale \
                  libswresample libavutil sdl2)

# Windows (MSYS2 / MinGW64): same command
```

FFmpeg 4.x through 8.x are handled — the channel-layout API switch is detected at compile
time, so the same source builds against both old and new headers. SDL2 is only needed for
audio, but the code links it unconditionally.

## Usage

```bash
./terminal_video_player video.mp4          # video only, 100 columns
./terminal_video_player -a video.mp4 120   # video + audio, 120 columns
```

| Option | Meaning |
|---|---|
| `-a`, `--audio` | play the audio track (off by default) |
| `-h`, `--help` | usage |
| positional | input file, then optional output width in characters (minimum 10) |

Playback is paced against the stream clock rather than `sleep`, so a slow terminal drops
frames instead of drifting behind the audio.
