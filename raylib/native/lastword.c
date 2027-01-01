// What the program says as it stops at a fault goes to a file: a game started from a desktop has no terminal, and
// on Windows not even a place to write to. Whatever it could write to before stays if the file can't be opened.
#include <stdio.h>
#ifdef _WIN32
#include <io.h>
#include <windows.h>
#else
#include <unistd.h>
#endif

int LastWords(const char *path) {
#ifdef _WIN32
    // The path is UTF-8, and a player's folder may have letters that Windows' old functions don't take.
    wchar_t wide[1024];
    if (!MultiByteToWideChar(CP_UTF8, 0, path, -1, wide, 1024)) return 0;
    FILE *f = _wfopen(wide, L"w");
    if (!f) return 0;
    if (_fileno(stderr) == 2) {
        fflush(stderr);
        _dup2(_fileno(f), 2);
        fclose(f);
    } else {
        // A program without a console has no stderr to lose, and the file is known to open.
        fclose(f);
        if (!_wfreopen(wide, L"w", stderr)) return 0;
        _dup2(_fileno(stderr), 2);
    }
    SetStdHandle(STD_ERROR_HANDLE, (HANDLE)_get_osfhandle(2));
#else
    FILE *f = fopen(path, "w");
    if (!f) return 0;
    fflush(stderr);
    dup2(fileno(f), 2);
    fclose(f);
#endif
    setvbuf(stderr, NULL, _IONBF, 0);
    return 1;
}
