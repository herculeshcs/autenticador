# Autenticador

Programa para Windows que gera os códigos de verificação em duas etapas (TOTP), os mesmos do Google Authenticator. Roda direto de uma pasta, sem instalar nada.

![Janela do Autenticador com uma conta de exemplo](imagens/janela.png)

## Como usar

### 1. Baixar e abrir

1. Baixe o arquivo `Autenticador-portatil-v4.zip` na [página do release](../../releases/latest).
2. Clique com o botão direito no zip, abra **Propriedades**, marque **Desbloquear** e clique em **OK**. Isso evita o aviso "O Windows protegeu o computador", que aparece para programas baixados e pouco conhecidos. Faça isso só se você baixou o zip desta página.
3. Clique com o botão direito no zip e escolha **Extrair tudo**.
4. Abra a pasta `Autenticador` e dê dois cliques em **Autenticador.exe**.

Funciona em Windows 10 ou 11 de 64 bits. O `Autenticador.exe` precisa ficar junto das outras pastas. Para abrir pela área de trabalho, crie um atalho.

### 2. Adicionar uma conta

1. No site que você quer proteger, ative a verificação em duas etapas com **aplicativo autenticador**.
2. Quando aparecer o QR code, procure uma opção como "não consigo ler o QR code" ou "inserir chave manualmente". O site mostra uma chave de letras e números, que é a seed.
3. No programa, clique em **+ Adicionar conta**, dê um nome e cole a chave. Um link `otpauth://totp/...` também serve.
4. Clique em **Salvar** e digite no site o código que apareceu.

Guarde também os códigos de recuperação que o site oferece. Eles são a saída se você perder a pasta.

### 3. Usar o código

Clique em **Copiar** e cole no site com Ctrl+V. O número ao lado mostra quantos segundos faltam para o código mudar. Se faltarem poucos, espere o próximo.

### 4. Definir uma senha (recomendado)

Clique em **Senha...** e digite a senha duas vezes. O programa passa a pedi-la ao abrir. Para tirar a senha, abra a mesma tela e salve com os dois campos vazios.

**Se você esquecer a senha, não há como recuperar as contas.**

### 5. Levar para outro computador

Feche o programa e copie a pasta `Autenticador` inteira. As contas vão junto.

### 6. Atualizar para uma versão nova

1. Feche o programa e extraia a versão nova em outro lugar.
2. Copie a pasta `dados` da versão antiga para dentro da nova pasta `Autenticador`.
3. Abra a nova, confira os códigos e só então apague a antiga.

## Segurança

As contas ficam em `dados\contas.json`, sempre cifradas.

| | Protege de quem só abre o arquivo | Protege de quem também tem o programa |
|---|---|---|
| **Sem senha** | Sim | Não, porque a chave vai dentro do programa |
| **Com senha** | Sim | Sim, desde que a senha seja forte |

Nunca envie a pasta `dados` nem as suas seeds a ninguém.

## Problemas comuns

- **O site recusa o código:** ligue o ajuste automático de data e hora do Windows. O código depende do relógio.
- **"Não encontrei a pasta python":** o `Autenticador.exe` foi movido, ou o zip não foi extraído inteiro.
- **"A chave não é válida":** a chave usa só letras de A a Z e números de 2 a 7. Copie de novo, inteira.
- **O antivírus diz que encontrou uma ameaça:** não libere o arquivo sem conferir. Confirme que ele veio desta página e envie-o para análise do fabricante do antivírus.

## Para quem programa

Para rodar o código direto, com Python 3 e tkinter:

```
pip install -r requirements.txt
python app/autenticador.py
```

Testes: `python -m unittest discover testes`

Para gerar o zip portátil em Linux ou WSL, com micromamba, mingw-w64 e zip: `empacotar/empacotar.sh`

| Pasta | Conteúdo |
|---|---|
| `app/` | O programa |
| `lancador/` | O `Autenticador.exe`, que abre o programa com o Python da pasta |
| `empacotar/` | A montagem do zip |
| `testes/` | Testes das chaves e do arquivo de contas |

O zip inclui o Python e outras bibliotecas. As licenças delas estão em `python\licencas`.
