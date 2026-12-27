# Copyright (C) 2026 Hércules (herculeshcs)
# SPDX-License-Identifier: GPL-3.0-or-later
"""Testes sem janela. Rode com: python -m unittest discover testes"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
import autenticador as a

# Chave pública de exemplo da RFC 6238, não é de nenhuma conta real.
CHAVE = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"


def conta(nome="João"):
    return {**a.ler_chave(CHAVE), "nome": nome}


class Chaves(unittest.TestCase):
    def test_valores_da_rfc_6238(self):
        totp = a.criar_totp(a.ler_chave(f"otpauth://totp/x?digits=8&secret={CHAVE}"))
        for instante, codigo in ((59, "94287082"), (1111111109, "07081804"),
                                 (1234567890, "89005924"), (20000000000, "65353130")):
            self.assertEqual(totp.at(instante), codigo)

    def test_aceita_espacos_hifens_e_minusculas(self):
        self.assertEqual(a.ler_chave(" gezd gnbv-gy3tqojqgezdgnbvgy3tqojq ")["chave"], CHAVE)

    def test_recusa_chaves_invalidas(self):
        for texto in ("", "abc1!", f"otpauth://hotp/a?counter=1&secret={CHAVE}",
                      "otpauth://totp/a", "otpauth://x"):
            with self.subTest(texto), self.assertRaises(ValueError):
                a.ler_chave(texto)


class Arquivo(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.arquivo = Path(pasta.name) / "dados" / "contas.json"

    def conferir_cifrado(self):
        conteudo = self.arquivo.read_bytes()
        self.assertNotIn(CHAVE.encode(), conteudo)
        self.assertNotIn("contas", json.loads(conteudo))

    def test_sem_senha_fica_cifrado_e_reabre(self):
        a.Cofre(self.arquivo).salvar([conta()])
        self.conferir_cifrado()
        self.assertEqual(a.Cofre(self.arquivo).contas, [conta()])

    def test_senha(self):
        cofre = a.Cofre(self.arquivo)
        cofre.salvar([conta()])
        cofre.mudar_senha("ç senha")
        self.conferir_cifrado()
        aberto = a.Cofre(self.arquivo)
        self.assertEqual(aberto.contas, [])
        with self.assertRaises(a.SenhaErrada):
            aberto.abrir("errada")
        aberto.abrir("ç senha")
        self.assertEqual(aberto.contas, [conta()])
        aberto.mudar_senha("")
        self.assertEqual(a.Cofre(self.arquivo).contas, [conta()])

    def test_converte_arquivo_antigo(self):
        self.arquivo.parent.mkdir()
        self.arquivo.write_text(json.dumps({"contas": [conta()]}), encoding="utf-8")
        cofre = a.Cofre(self.arquivo)
        self.assertTrue(cofre.precisa_converter)
        cofre.salvar(cofre.contas)
        self.conferir_cifrado()
        self.assertEqual(a.Cofre(self.arquivo).contas, [conta()])

    def test_nao_sobrescreve_mudanca_de_outra_janela(self):
        primeira, segunda = a.Cofre(self.arquivo), a.Cofre(self.arquivo)
        primeira.salvar([conta()])
        with self.assertRaises(OSError):
            segunda.salvar([])

    def test_arquivo_danificado(self):
        a.Cofre(self.arquivo).salvar([conta()])
        self.arquivo.write_bytes(self.arquivo.read_bytes().replace(b"gAAAA", b"gAAAB"))
        with self.assertRaises(ValueError):
            a.Cofre(self.arquivo)


if __name__ == "__main__":
    unittest.main()
