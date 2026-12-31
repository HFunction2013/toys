#include <windows.h>
#include <fstream>
#include <iostream>
#include <vector>

#define IDR_STUB 101
#define IDR_BF   102

int main(int argc, char* argv[]) {
    if (argc != 3) {
        std::cerr << "Usage: bfc input.bf output.exe\n";
        return 1;
    }

    std::ifstream bf_in(argv[1], std::ios::binary);
    if (!bf_in) {
        std::cerr << "Cannot open BF file\n";
        return 1;
    }

    std::vector<char> bf(
        (std::istreambuf_iterator<char>(bf_in)),
        std::istreambuf_iterator<char>()
    );

    HMODULE hMod = GetModuleHandleA(NULL);
    HRSRC hStub = FindResource(hMod, MAKEINTRESOURCE(IDR_STUB), RT_RCDATA);
    if (!hStub) {
        std::cerr << "Stub resource not found in bfc.exe\n";
        return 1;
    }

    HGLOBAL hStubData = LoadResource(hMod, hStub);
    DWORD stubSize = SizeofResource(hMod, hStub);
    const char* stub = (const char*)LockResource(hStubData);

    HANDLE h = CreateFileA(argv[2], GENERIC_WRITE,
                           0, NULL, CREATE_ALWAYS, 0, NULL);
    if (h == INVALID_HANDLE_VALUE) {
        std::cerr << "Cannot create output exe\n";
        return 1;
    }

    DWORD written;
    WriteFile(h, stub, stubSize, &written, NULL);
    CloseHandle(h); 
	
    HANDLE upd = BeginUpdateResourceA(argv[2], FALSE);
    if (!upd) {
        std::cerr << "BeginUpdateResource failed\n";
        return 1;
    }

    BOOL ok = UpdateResourceA(
        upd,
        RT_RCDATA,
        MAKEINTRESOURCE(IDR_BF),
        0,
        bf.data(),
        bf.size()
    );

    if (!ok) {
        std::cerr << "UpdateResource failed\n";
        return 1;
    }

    EndUpdateResourceA(upd, FALSE);

    std::cout << "Generated: " << argv[2] << "\n";
    return 0;
}