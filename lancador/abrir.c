/* Copyright (C) 2026 Hércules (herculeshcs)
   SPDX-License-Identifier: GPL-3.0-or-later */
/* Abre app\autenticador.py com o Python que vem na mesma pasta. */
#include <windows.h>
#include <wchar.h>
#define MAX 4096
static int falha(const wchar_t *texto) {
    MessageBoxW(NULL, texto, L"Autenticador", MB_OK | MB_ICONERROR);
    return 1;
}
int WINAPI wWinMain(HINSTANCE a, HINSTANCE b, PWSTR c, int d) {
    static wchar_t pasta[MAX], python[MAX + 64], comando[2 * MAX + 128];
    (void)a; (void)b; (void)c; (void)d;
    DWORD n = GetModuleFileNameW(NULL, pasta, MAX);
    if (n == 0 || n >= MAX) return falha(L"O caminho da pasta \u00e9 longo demais.");
    *wcsrchr(pasta, L'\\') = 0;
    _snwprintf(python, MAX + 63, L"%ls\\python\\pythonw.exe", pasta);
    if (GetFileAttributesW(python) == INVALID_FILE_ATTRIBUTES)
        return falha(L"N\u00e3o encontrei a pasta \"python\".\n\nExtraia o zip inteiro e deixe "
                     L"o Autenticador.exe junto das outras pastas.");
    _snwprintf(comando, 2 * MAX + 127, L"\"%ls\" -I -B \"%ls\\app\\autenticador.py\"", python, pasta);
    STARTUPINFOW inicio = {.cb = sizeof inicio};
    PROCESS_INFORMATION processo;
    if (!CreateProcessW(python, comando, NULL, NULL, FALSE, 0, NULL, pasta, &inicio, &processo))
        return falha(L"O Windows n\u00e3o conseguiu abrir o programa.");
    AllowSetForegroundWindow(processo.dwProcessId);
    CloseHandle(processo.hThread);
    CloseHandle(processo.hProcess);
    return 0;
}
