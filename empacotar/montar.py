# Copyright (C) 2026 Hércules (herculeshcs)
# SPDX-License-Identifier: GPL-3.0-or-later
"""Copia para build/Autenticador só o que o programa usa. Chamado por empacotar.sh."""
import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BUILD = RAIZ / "build"
ENV = BUILD / "env"
SAIDA = BUILD / "Autenticador"
PYTHON = SAIDA / "python"

FORA = {
    ".": {"lib", "bin", "etc", "share", "include", "libs", "conda-meta", "Tools", "Scripts",
          "vcamp140.dll", "vcomp140.dll", "concrt140.dll"},
    "Lib": {"test", "idlelib", "ensurepip", "pydoc_data", "venv"},
    "Library": {"include", "share", "ssl"},
    "Library/bin": {"vcamp140.dll", "vcomp140.dll", "concrt140.dll"},
}
PREFIXOS_FORA = ("cmake", "nmake", "pkgconfig", "tdbc", "sqlite", "itcl", "thread")


def ignorar(pasta, nomes):
    relativa = Path(pasta).relative_to(ENV).as_posix()
    fora = {n for n in nomes if n.endswith((".pdb", ".lib", ".sh"))}
    fora |= FORA.get(relativa, set()) & set(nomes)
    if relativa == "Library/bin":
        fora |= {n for n in nomes if n.endswith((".exe", ".pl"))}
    if relativa == "Library/lib":
        fora |= {n for n in nomes if n.startswith(PREFIXOS_FORA)}
    return fora


(SAIDA / "dados").mkdir(parents=True)
shutil.copytree(RAIZ / "app", SAIDA / "app", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copy(RAIZ / "empacotar/LEIA-ME.txt", SAIDA)
shutil.copy(BUILD / "Autenticador.exe", SAIDA)
shutil.copy(RAIZ / "LICENSE", SAIDA / "LICENCA.txt")
shutil.copytree(ENV, PYTHON, ignore=ignorar)
# No Linux, o micromamba separa os pacotes sem código nativo em "lib" minúsculo.
for pasta in (ENV / "lib/python3.13/site-packages").iterdir():
    if pasta.name.startswith(("pyotp", "pycparser", "cryptography")):
        shutil.copytree(pasta, PYTHON / "Lib/site-packages" / pasta.name)
for licenca in (BUILD / "mamba/pkgs").rglob("info/licenses"):
    shutil.copytree(licenca, PYTHON / "licencas" / licenca.parent.parent.name, dirs_exist_ok=True)

# O Windows não diferencia maiúsculas, então dois nomes assim se misturariam.
nomes = [str(p.relative_to(SAIDA)).lower() for p in SAIDA.rglob("*")]
assert len(nomes) == len(set(nomes)), "há nomes que só mudam em maiúsculas"
