#include <windows.h>
#include <cstdio>

#define IDR_BF 102

int main() {
    HMODULE hMod = GetModuleHandleA(NULL);

    HRSRC hRes = FindResource(hMod, MAKEINTRESOURCE(IDR_BF), RT_RCDATA);
    if (!hRes) {
        MessageBoxA(NULL, "BF resource missing", "Error", MB_ICONERROR);
        return 1;
    }

    HGLOBAL hData = LoadResource(hMod, hRes);
    DWORD size = SizeofResource(hMod, hRes);
    const char* bf = (const char*)LockResource(hData);

    char mem[30000]{};
    char* p = mem;
    const char* ip = bf;

    while (*ip) {
        switch (*ip) {
        case '>': ++p; break;
        case '<': --p; break;
        case '+': ++*p; break;
        case '-': --*p; break;
        case '.': putchar(*p); break;
        case ',': *p = getchar(); break;
        case '[':
            if (!*p) {
                int b = 1;
                while (b) {
                    ++ip;
                    if (*ip == '[') ++b;
                    if (*ip == ']') --b;
                }
            }
            break;
        case ']':
            if (*p) {
                int b = 1;
                while (b) {
                    --ip;
                    if (*ip == '[') --b;
                    if (*ip == ']') ++b;
                }
            }
            break;
        }
        ++ip;
    }
}