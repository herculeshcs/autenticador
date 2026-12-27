# Copyright (C) 2026 Hércules (herculeshcs)
# SPDX-License-Identifier: GPL-3.0-or-later
"""Testes da janela com várias contas. Precisam de uma tela.

Os códigos são comparados com um cálculo próprio da RFC 6238, sem o pyotp.
Todas as chaves são inventadas.
"""
import base64
import hashlib
import hmac
import sys
import tempfile
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "app"))
import autenticador as a


def chave(n):
    return base64.b32encode(hashlib.sha1(b"teste %d" % n).digest()).decode()


def codigo_esperado(seed, instante, digitos=6, intervalo=30, algoritmo="sha1"):
    contador = int(instante // intervalo).to_bytes(8, "big")
    resumo = hmac.new(base64.b32decode(seed), contador, algoritmo).digest()
    inicio = resumo[-1] & 15
    numero = int.from_bytes(resumo[inicio:inicio + 4], "big") & 0x7FFFFFFF
    return str(numero % 10 ** digitos).zfill(digitos)


# nome, texto colado e os parâmetros do código
CONTAS = [
    ("Loja", chave(1), {}),
    ("Jogo", chave(2).lower(), {}),
    ("Jogo", chave(3), {}),  # mesmo nome, outra seed
    ("Banco", f"otpauth://totp/x?secret={chave(4)}&digits=8&period=60&algorithm=SHA256",
     {"digitos": 8, "intervalo": 60, "algoritmo": "sha256"}),
    ("E-mail", " ".join(chave(5)[i:i + 4] for i in range(0, 32, 4)), {}),
]


def filhos(widget):
    for filho in widget.winfo_children():
        yield filho
        yield from filhos(filho)


class VariasContas(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.enterContext(mock.patch.object(a, "ARQUIVO", Path(pasta.name) / "contas.json"))
        self.erro = self.enterContext(mock.patch.object(a.messagebox, "showerror"))
        self.abrir()
        self.addCleanup(self.fechar)

    def abrir(self):
        try:
            self.janela = a.Janela()
        except tk.TclError as erro:
            self.skipTest(f"sem tela: {erro}")
        self.assertTrue(self.janela.carregar())
        self.janela.update()

    def fechar(self):
        for tarefa in self.janela.tk.splitlist(self.janela.tk.call("after", "info")):
            self.janela.after_cancel(tarefa)
        self.janela.destroy()

    def reabrir(self):
        self.fechar()
        self.abrir()

    def adicionar(self, nome, texto):
        def preencher():
            dialogo = next((w for w in self.janela.winfo_children()
                            if isinstance(w, a.DialogoConta) and w.grab_status()), None)
            if dialogo is None:  # ainda não terminou de aparecer
                self.janela.after(50, preencher)
                return
            dialogo.nome.insert(0, nome)
            dialogo.chave.insert(0, texto)
            dialogo.ok()
        self.janela.after(50, preencher)
        self.janela.adicionar()
        self.janela.update()

    def cartoes(self):
        """Devolve (nome, código mostrado, botão Copiar, rótulo Remover) de cada conta."""
        resultado = []
        for cartao in self.janela.lista.winfo_children():
            textos = [w for w in filhos(cartao) if isinstance(w, tk.Label)]
            botao = next(w for w in filhos(cartao) if isinstance(w, a.ttk.Button))
            remover = next(w for w in textos if w["text"] == "Remover")
            nome = next(w for w in textos if w.master is remover.master and w is not remover)
            codigo = next(w for w in textos if w["text"].replace(" ", "").isdigit())
            resultado.append((nome["text"], codigo["text"].replace(" ", ""), botao, remover))
        return resultado

    def conferir(self, contas):
        """Confere os códigos na tela e na área de transferência, conta por conta."""
        while time.time() % 30 > 25:  # não medir na virada do código
            time.sleep(0.2)
        fim = time.time() + 0.4
        while time.time() < fim:
            self.janela.update()
        cartoes = self.cartoes()
        self.assertEqual([c[0] for c in cartoes], [c[0] for c in contas])
        for (_, mostrado, botao, _), (_, texto, opcoes) in zip(cartoes, contas):
            seed = a.ler_chave(texto)["chave"]
            esperado = codigo_esperado(seed, time.time(), **opcoes)
            self.assertEqual(mostrado, esperado)
            botao.invoke()
            self.assertEqual(self.janela.clipboard_get(), esperado)
        self.assertEqual(len({c[1] for c in cartoes}), len(contas))
        self.erro.assert_not_called()

    def test_varias_contas(self):
        for nome, texto, _ in CONTAS:
            self.adicionar(nome, texto)
        self.conferir(CONTAS)
        self.reabrir()
        self.conferir(CONTAS)

        # Remove só a segunda das duas contas com o mesmo nome.
        with mock.patch.object(a.messagebox, "askyesno", return_value=True):
            self.cartoes()[2][3].event_generate("<Button-1>")
            self.janela.update()
        restantes = CONTAS[:2] + CONTAS[3:]
        self.conferir(restantes)
        self.reabrir()
        self.conferir(restantes)

        self.janela.cofre.mudar_senha("segredo")
        with mock.patch.object(a.simpledialog, "askstring", side_effect=["errada", "segredo"]):
            self.reabrir()
        self.erro.assert_called_once()
        self.erro.reset_mock()
        self.conferir(restantes)

    def test_cancelar_a_remocao_mantem_a_conta(self):
        self.adicionar(*CONTAS[0][:2])
        with mock.patch.object(a.messagebox, "askyesno", return_value=False):
            self.cartoes()[0][3].event_generate("<Button-1>")
            self.janela.update()
        self.conferir(CONTAS[:1])

    def test_codigo_muda_na_virada(self):
        self.adicionar(*CONTAS[0][:2])
        self.adicionar(*CONTAS[1][:2])
        for instante in (1_800_000_029, 1_800_000_030):
            with mock.patch.object(a.time, "time", return_value=instante):
                for cartao in self.janela.cartoes:
                    self.janela.pintar(*cartao)
                self.assertEqual([c[1] for c in self.cartoes()],
                                 [codigo_esperado(chave(n), instante) for n in (1, 2)])

    def test_trinta_contas(self):
        contas = [(f"Conta {n}", chave(n), {}) for n in range(30)]
        self.janela.cofre.salvar([{**a.ler_chave(t), "nome": n} for n, t, _ in contas])
        self.reabrir()
        self.conferir(contas)
        self.assertGreater(self.janela.lista.winfo_height(), self.janela.tela.winfo_height())
        self.janela.tela.yview_moveto(1)
        self.assertEqual(self.janela.tela.yview()[1], 1.0)


if __name__ == "__main__":
    unittest.main()
