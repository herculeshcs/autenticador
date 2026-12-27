# Copyright (C) 2026 Hércules (herculeshcs)
# SPDX-License-Identifier: GPL-3.0-or-later
"""Autenticador: janela que gera códigos TOTP e guarda as contas em arquivo.

As contas ficam em dados/contas.json, ao lado desta pasta, para que copiar a
pasta inteira leve o programa e as contas juntos.
"""
import base64
import json
import os
import sys
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk

import pyotp
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

ARQUIVO = Path(__file__).resolve().parent.parent / "dados" / "contas.json"
# Cifra o arquivo quando não há senha. Impede ler as seeds abrindo o arquivo, mas
# não protege de quem tem o programa, porque a chave vai junto com ele. Não troque
# esta chave: os arquivos já salvos sem senha deixariam de abrir.
CHAVE_DO_PROGRAMA = "2XvZg0I6Dnv5K9IPLoAeWreZ0tbVTux99Z5HphUCM2c="
FUNDO, CARTAO, TEXTO, SUAVE, AZUL, VERMELHO = (
    "#f3f4f6", "#ffffff", "#111827", "#6b7280", "#1d4ed8", "#b91c1c")


# ---------- contas ----------

def ler_chave(texto):
    """Transforma uma chave ou um link otpauth:// nos dados de uma conta."""
    texto = texto.strip()
    if texto.lower().startswith("otpauth://"):
        try:
            totp = pyotp.parse_uri(texto)
        except ValueError as erro:
            raise ValueError("Este link otpauth:// não é válido.") from erro
        if type(totp) is not pyotp.TOTP:
            raise ValueError("Só links do tipo totp são aceitos.")
        nome = " - ".join(p for p in (totp.issuer, totp.name) if p)
        conta = {"nome": nome, "chave": totp.secret, "digitos": totp.digits,
                 "intervalo": totp.interval, "algoritmo": totp.digest().name}
    else:
        chave = "".join(texto.split()).replace("-", "").rstrip("=").upper()
        if not chave:
            raise ValueError("Informe a chave secreta (seed).")
        conta = {"nome": "", "chave": chave, "digitos": 6,
                 "intervalo": 30, "algoritmo": "sha1"}
    try:
        criar_totp(conta).now()
    except ValueError as erro:
        raise ValueError("A chave não é válida. Ela usa só letras de A a Z e "
                         "números de 2 a 7. Confira se copiou inteira.") from erro
    return conta


def criar_totp(conta):
    import hashlib
    return pyotp.TOTP(conta["chave"], digits=conta["digitos"],
                      interval=conta["intervalo"],
                      digest=getattr(hashlib, conta["algoritmo"]))


# ---------- arquivo ----------

class SenhaErrada(Exception):
    pass


class Cofre:
    """Lê e grava as contas, sempre cifradas: com a senha, se houver, ou com a
    chave do programa."""

    def __init__(self, arquivo):
        self.arquivo = arquivo
        self.contas = []
        self.sal = None
        self.fernet = None
        self.original = arquivo.read_bytes() if arquivo.exists() else None
        self.dados = json.loads(self.original) if self.original is not None else {"contas": []}
        if "contas" in self.dados:  # arquivo novo ou das versões sem cifra
            self.contas = self._conferir(self.dados["contas"])
        elif not self.protegido:
            try:
                self.contas = self._decifrar(Fernet(CHAVE_DO_PROGRAMA))
            except InvalidToken:
                raise ValueError("O arquivo está danificado ou foi alterado.") from None

    @property
    def precisa_converter(self):
        return self.original is not None and "contas" in self.dados

    def _decifrar(self, fernet):
        return self._conferir(json.loads(fernet.decrypt(self.dados["cifrado"].encode())))

    @property
    def protegido(self):
        return "sal" in self.dados

    @staticmethod
    def _conferir(contas):
        for conta in contas:
            conta["nome"]
            criar_totp(conta).now()
        return contas

    @staticmethod
    def _derivar(senha, sal):
        kdf = Scrypt(salt=sal, length=32, n=2 ** 16, r=8, p=1)
        return Fernet(base64.urlsafe_b64encode(kdf.derive(senha.encode("utf-8"))))

    def abrir(self, senha):
        sal = base64.b64decode(self.dados["sal"])
        fernet = self._derivar(senha, sal)
        try:
            contas = self._decifrar(fernet)
        except InvalidToken:
            raise SenhaErrada from None
        self.contas, self.sal, self.fernet = contas, sal, fernet

    def salvar(self, contas):
        self._gravar(contas, self.sal, self.fernet)

    def mudar_senha(self, senha):
        """Com uma senha vazia, volta a usar só a chave do programa."""
        sal = os.urandom(16) if senha else None
        self._gravar(self.contas, sal, self._derivar(senha, sal) if senha else None)

    def _gravar(self, contas, sal, fernet):
        atual = self.arquivo.read_bytes() if self.arquivo.exists() else None
        if atual != self.original:
            raise OSError("O arquivo de contas foi alterado por outra janela do "
                          "programa. Feche esta janela e abra de novo.")
        cifra = fernet or Fernet(CHAVE_DO_PROGRAMA)
        dados = {"cifrado": cifra.encrypt(json.dumps(contas).encode()).decode()}
        if fernet:
            dados["sal"] = base64.b64encode(sal).decode()
        novo = json.dumps(dados, ensure_ascii=False, indent=2).encode("utf-8")
        # Grava ao lado e troca, para uma queda de energia não estragar o arquivo.
        self.arquivo.parent.mkdir(parents=True, exist_ok=True)
        temporario = self.arquivo.with_suffix(".tmp")
        with open(temporario, "wb") as f:
            f.write(novo)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporario, self.arquivo)
        self.original, self.dados = novo, dados
        self.contas, self.sal, self.fernet = contas, sal, fernet


# ---------- janela ----------

class DialogoConta(simpledialog.Dialog):
    def body(self, quadro):
        self.title("Adicionar conta")
        ttk.Label(quadro, text="Nome (por exemplo, Google):").pack(anchor="w")
        self.nome = ttk.Entry(quadro, width=46)
        self.nome.pack(fill="x", pady=(2, 10))
        ttk.Label(quadro, text="Chave secreta (seed) ou link otpauth://").pack(anchor="w")
        self.chave = ttk.Entry(quadro, width=46)
        self.chave.pack(fill="x", pady=(2, 6))
        return self.nome

    def validate(self):
        try:
            conta = ler_chave(self.chave.get())
        except ValueError as erro:
            messagebox.showerror("Adicionar conta", str(erro), parent=self)
            return False
        conta["nome"] = self.nome.get().strip() or conta["nome"]
        if not conta["nome"]:
            messagebox.showerror("Adicionar conta", "Dê um nome para a conta.", parent=self)
            return False
        self.result = conta
        return True

    def buttonbox(self):
        botoes(self, "Salvar")


class DialogoSenha(simpledialog.Dialog):
    def body(self, quadro):
        self.title("Senha do arquivo")
        ttk.Label(quadro, justify="left", wraplength=self.master.px(360), text=(
            "O arquivo de contas já é cifrado, mas quem copiar a pasta inteira "
            "consegue abrir o programa. Com uma senha, ele só abre para quem souber "
            "a senha. Se você esquecer a senha, não há como recuperar as contas."
            "\n\nDeixe os dois campos vazios para ficar sem senha."
        )).pack(anchor="w", pady=(0, 10))
        self.campos = []
        for rotulo in ("Nova senha:", "Repita a senha:"):
            ttk.Label(quadro, text=rotulo).pack(anchor="w")
            campo = ttk.Entry(quadro, show="•", width=46)
            campo.pack(fill="x", pady=(2, 8))
            self.campos.append(campo)
        return self.campos[0]

    def validate(self):
        senha, repetida = (c.get() for c in self.campos)
        if senha != repetida:
            messagebox.showerror("Senha", "As senhas não são iguais.", parent=self)
            return False
        self.result = senha
        return True

    def buttonbox(self):
        botoes(self, "Salvar")


def botoes(dialogo, confirmar):
    quadro = ttk.Frame(dialogo)
    ttk.Button(quadro, text=confirmar, command=dialogo.ok).pack(side="right", padx=5, pady=8)
    ttk.Button(quadro, text="Cancelar", command=dialogo.cancel).pack(side="right", pady=8)
    quadro.pack(fill="x", padx=5)
    dialogo.bind("<Return>", dialogo.ok)
    dialogo.bind("<Escape>", dialogo.cancel)


class Janela(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Autenticador")
        if sys.platform == "win32":
            self.iconbitmap(default=str(Path(__file__).with_name("icone.ico")))
        self.escala = self.winfo_fpixels("1i") / 96  # telas com zoom de 125%, 150%...
        self.geometry(f"{self.px(460)}x{self.px(560)}")
        self.minsize(self.px(380), self.px(300))
        self.configure(bg=FUNDO)
        self.cartoes = []
        self.aviso_timer = None

        topo = tk.Frame(self, bg=FUNDO)
        topo.pack(fill="x", padx=14, pady=(14, 8))
        ttk.Button(topo, text="+ Adicionar conta", command=self.adicionar).pack(side="left")
        ttk.Button(topo, text="Senha...", command=self.senha).pack(side="right")

        self.aviso = tk.Label(self, bg=FUNDO, fg=SUAVE, font=("Segoe UI", 9))
        self.aviso.pack(side="bottom", pady=(4, 10))

        meio = tk.Frame(self, bg=FUNDO)
        meio.pack(fill="both", expand=True, padx=(14, 4))
        self.tela = tk.Canvas(meio, bg=FUNDO, highlightthickness=0)
        self.barra = ttk.Scrollbar(meio, command=self.tela.yview)
        self.tela.configure(yscrollcommand=self.barra.set)
        self.barra.pack(side="right", fill="y")
        self.tela.pack(side="left", fill="both", expand=True)
        self.lista = tk.Frame(self.tela, bg=FUNDO)
        item = self.tela.create_window(0, 0, window=self.lista, anchor="nw")
        self.lista.bind("<Configure>", lambda e: self.tela.configure(
            scrollregion=self.tela.bbox("all")))
        self.tela.bind("<Configure>", lambda e: self.tela.itemconfigure(item, width=e.width))
        self.bind_all("<MouseWheel>", self.rolar)

    def px(self, valor):
        return round(valor * self.escala)

    def report_callback_exception(self, tipo, erro, rastro):
        messagebox.showerror("Autenticador", f"Algo deu errado: {erro}", parent=self)

    def carregar(self):
        """Devolve False se não for para continuar."""
        try:
            self.cofre = Cofre(ARQUIVO)
            while self.cofre.protegido and self.cofre.fernet is None:
                senha = simpledialog.askstring(
                    "Autenticador", "Senha do arquivo de contas:", show="•", parent=self)
                if senha is None:
                    return False
                try:
                    self.cofre.abrir(senha)
                except SenhaErrada:
                    messagebox.showerror("Autenticador", "Senha incorreta.", parent=self)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as erro:
            messagebox.showerror("Autenticador", (
                f"Não consegui ler o arquivo de contas:\n{ARQUIVO}\n\n{erro}\n\n"
                "O arquivo não foi alterado."), parent=self)
            return False
        self.desenhar()
        self.atualizar()
        if self.cofre.precisa_converter and self.gravar(self.cofre.salvar, self.cofre.contas):
            self.avisar("As contas salvas agora estão cifradas.")
        return True

    def rolar(self, evento):
        if self.lista.winfo_height() > self.tela.winfo_height():
            self.tela.yview_scroll(-1 if evento.delta > 0 else 1, "units")

    def avisar(self, texto):
        if self.aviso_timer:
            self.after_cancel(self.aviso_timer)
        self.aviso.configure(text=texto, fg=AZUL)
        self.aviso_timer = self.after(2500, self.dica)

    def dica(self):
        self.aviso_timer = None
        self.aviso.configure(fg=SUAVE, text=(
            "Clique em Copiar para usar o código." if self.cofre.contas else ""))

    def desenhar(self):
        for filho in self.lista.winfo_children():
            filho.destroy()
        self.cartoes = []
        if not self.cofre.contas:
            tk.Label(self.lista, bg=FUNDO, fg=SUAVE, font=("Segoe UI", 11), text=(
                "Nenhuma conta ainda.\nClique em \"Adicionar conta\" para incluir a sua seed.")
            ).pack(pady=80)
        for conta in self.cofre.contas:
            self.desenhar_conta(conta)
        self.dica()

    def desenhar_conta(self, conta):
        cartao = tk.Frame(self.lista, bg=CARTAO, padx=14, pady=10)
        cartao.pack(fill="x", pady=(0, 10), padx=(0, 8))
        topo = tk.Frame(cartao, bg=CARTAO)
        topo.pack(fill="x")
        remover = tk.Label(topo, text="Remover", bg=CARTAO, fg=SUAVE,
                           cursor="hand2", font=("Segoe UI", 9))
        remover.pack(side="right", anchor="n")
        remover.bind("<Button-1>", lambda e: self.remover(conta))
        tk.Label(topo, text=conta["nome"], bg=CARTAO, fg=TEXTO, anchor="w", justify="left",
                 wraplength=self.px(300), font=("Segoe UI", 10)).pack(side="left")
        linha = tk.Frame(cartao, bg=CARTAO)
        linha.pack(fill="x")
        codigo = tk.Label(linha, bg=CARTAO, fg=AZUL, cursor="hand2",
                          font=("Consolas", 26, "bold"))
        codigo.pack(side="left")
        totp = criar_totp(conta)
        botao = ttk.Button(linha, text="Copiar", width=10)
        botao.configure(command=lambda: self.copiar(conta, totp, botao))
        botao.pack(side="right")
        tempo = tk.Label(linha, bg=CARTAO, fg=SUAVE, font=("Segoe UI", 11))
        tempo.pack(side="right", padx=(0, 12))
        codigo.bind("<Button-1>", lambda e: self.copiar(conta, totp, botao))
        self.cartoes.append((totp, codigo, tempo))
        self.pintar(*self.cartoes[-1])

    @staticmethod
    def pintar(totp, codigo, tempo):
        agora = int(time.time())
        valor, meio = totp.at(agora), totp.digits // 2
        resta = totp.interval - agora % totp.interval
        cor = VERMELHO if resta <= 5 else AZUL
        codigo.configure(text=f"{valor[:meio]} {valor[meio:]}", fg=cor)
        tempo.configure(text=f"{resta} s")

    def atualizar(self):
        for cartao in self.cartoes:
            self.pintar(*cartao)
        self.after(250, self.atualizar)

    def copiar(self, conta, totp, botao):
        self.clipboard_clear()
        self.clipboard_append(totp.now())
        self.avisar(f"Código de {conta['nome']} copiado.")
        botao.configure(text="Copiado!")
        self.after(1500, lambda: botao.winfo_exists() and botao.configure(text="Copiar"))

    def gravar(self, acao, *args):
        try:
            acao(*args)
            return True
        except OSError as erro:
            messagebox.showerror("Autenticador", f"Não consegui salvar.\n\n{erro}", parent=self)
            return False

    def adicionar(self):
        conta = DialogoConta(self).result
        if conta and self.gravar(self.cofre.salvar, self.cofre.contas + [conta]):
            self.desenhar()
            self.avisar("Conta salva.")

    def remover(self, conta):
        if messagebox.askyesno("Remover conta", (
                f"Remover \"{conta['nome']}\"?\n\nA seed será apagada do arquivo. Sem outra "
                "cópia dela, você não conseguirá mais gerar os códigos desta conta."),
                icon="warning", default="no", parent=self):
            if self.gravar(self.cofre.salvar, [c for c in self.cofre.contas if c is not conta]):
                self.desenhar()

    def senha(self):
        senha = DialogoSenha(self).result
        if senha is not None and self.gravar(self.cofre.mudar_senha, senha):
            self.avisar("Senha definida." if senha else "O programa agora abre sem senha.")


def main():
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # texto nítido
    janela = Janela()
    if janela.carregar():
        janela.mainloop()


if __name__ == "__main__":
    main()
