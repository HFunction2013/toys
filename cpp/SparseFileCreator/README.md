# SparseFileCreator

Create **sparse files of absurd size** on Windows — 16 TB on a client install, up to 16 PB on
Server — without actually allocating the space. The file reports its full length to every
program that asks, while the volume only grows by the clusters you really write.

## Usage

```bat
SparseFileCreator.exe <path> <size in bytes>
```

```bat
SparseFileCreator.exe E:\16TB.img 17592186044416
SparseFileCreator.exe E:\8PB.img   9007199254740992
```

The size is a plain byte count; larger unit suffixes are not parsed, so pass the raw number.
Exit code is `0` on success and `1` on failure, with the Win32 error code and message printed
to stderr.

## How it works

1. Creates the file, then marks it sparse with `DeviceIoControl(FSCTL_SET_SPARSE)`.
2. Extends it to the requested length — this sets the logical size without allocating clusters.
3. Optionally calls `SetFileValidData` so the tail is readable immediately instead of reading
   back as zeros.

Client SKUs cap a single file at 16 TB and Server at 16 PB; both limits are printed at startup
depending on the SKU. **ReFS is recommended over NTFS** for these sizes — NTFS gets unhappy
well before the theoretical maximum.

## Notes

- Windows only (`windows.h`, Win32 file APIs).
- Build with MinGW-w64: `g++ -O2 -municode SparseFileCreator.cpp -o SparseFileCreator.exe`.
- This is a port of a Bilibili author's tool (`SYSTEM-RAMOS-ZDY`); `README.txt` keeps the
  original Chinese note and attribution. The GUI in the original release was written in
  易语言 and is not part of this source tree.
- The prebuilt binaries from the old release (`SparseFileCreator.exe`,
  `SparseFileCreator-GUI.exe`) live in the `legacy-assets` release of this repository.
