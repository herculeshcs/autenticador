#!/bin/sh
# Copyright (C) 2026 Hércules (herculeshcs)
# SPDX-License-Identifier: GPL-3.0-or-later
# Monta a pasta portátil para Windows em build/. Roda em Linux ou WSL.
# Precisa de: micromamba, mingw-w64 (x86_64), python3 e zip.
set -eu
cd "$(dirname "$0")/.."
export MAMBA_ROOT_PREFIX="$PWD/build/mamba"
if [ -e build ]; then echo "Apague a pasta build/ antes de empacotar." >&2; exit 1; fi
mkdir build
"${MICROMAMBA:-micromamba}" create -y --platform win-64 --always-copy \
    -p "$PWD/build/env" -f empacotar/pacotes-win-64.txt
(cd lancador && x86_64-w64-mingw32-windres recursos.rc ../build/recursos.o)
x86_64-w64-mingw32-gcc -Wall -Wextra -O2 -s -municode -mwindows -static \
    lancador/abrir.c build/recursos.o -o build/Autenticador.exe
python3 empacotar/montar.py
(cd build && zip -qr9 Autenticador-portatil.zip Autenticador)
echo "Pronto: build/Autenticador-portatil.zip"
