# Ring3BSOD

Two tiny C programs that show how ordinary **user-mode (ring 3) code can take the whole
machine down** — no driver, no kernel exploit, just documented-but-dangerous Win32 APIs
misused on purpose.

| File | What it does |
|---|---|
| `NtRaiseHardError.c` | Enables `SeShutdownPrivilege` and calls `NtRaiseHardError` with `ResponseOption = OptionShutdownSystem`, so the "hard error" dialog turns into a bugcheck. |
| `SetSelfAsCriticalProcess.c` | Marks the current process as *critical* via `RtlSetProcessIsCritical`, so terminating it makes the kernel treat the exit as fatal. |

Both are self-contained single files; the undocumented structures (`UNICODE_STRING`,
`HARDERROR_RESPONSE_OPTION`, `HARDERROR_RESPONSE`) are declared locally instead of pulling in
`ntdll` headers.

## Build

```bat
cl /nologo /W4 /MT SetSelfAsCriticalProcess.c advapi32.lib /Fe:SetSelfAsCriticalProcess.exe
cl /nologo /W4 /MT NtRaiseHardError.c /Fe:NtRaiseHardError.exe
```

MSVC on x64; MinGW should work with the same sources. CI builds both with MSVC on
`windows-latest` — see `.github/workflows/ring3bsod.yml` at the repository root.

## Warning

**Running either binary will crash or reboot the machine and you may lose unsaved work.**
They exist to demonstrate an API abuse, not to be used. `SetSelfAsCriticalProcess` is
especially unforgiving: once the flag is set, even Task Manager cannot kill the process
without a bugcheck, so run it in a VM only.
