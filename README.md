# Autenticador

Programa para Windows que gera os códigos de verificação em duas etapas (TOTP), os mesmos do Google Authenticator. Roda direto de uma pasta, sem instalar nada.

![Janela do Autenticador com uma conta de exemplo](imagens/janela.png)

Joga Ragnarok Online LATAM? Veja [como usar com o OTP do jogo](#ragnarok-online-latam-usar-com-o-otp-do-jogo).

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

## Ragnarok Online LATAM: usar com o OTP do jogo

O site do jogo pede o Google Authenticator, mas este programa gera os mesmos códigos a partir da mesma chave. Este projeto não tem ligação com a Gravity.

A chave (seed) aparece no site no campo **Senha**, ao lado do QR code. Ela não é a senha da sua conta.

### Ainda não ativei o OTP

1. Entre na sua conta no [site do GnJoy](https://gnjoyamericas.com/) e clique no seu perfil.
2. No menu da esquerda, clique em **Conexão OTP** e depois em **Solicitação de serviço OTP**.
3. Digite o código que chegou no e-mail da conta e clique em **Verificação concluída**.
4. Copie a chave do campo **Senha**, circulado em vermelho na imagem. Na imagem, a chave e o QR code estão cobertos de preto. No site, você verá os seus.

   ![Tela "Autenticação do serviço OTP" do site, com a chave circulada em vermelho no campo Senha](imagens/ragnarok-otp-seed.png)

5. No Autenticador, clique em **+ Adicionar conta**, use um nome como `Ragnarok LATAM`, cole a chave e clique em **Salvar**.
6. Copie o código de 6 dígitos do Autenticador, cole no campo do fim da página do site e confirme.
7. Volte a **Conexão OTP** e confira se o OTP aparece como ativo.

Depois disso, o jogo pede o código do Autenticador após o login e a senha.

### Já tenho o OTP ativo em outro aplicativo

Para usar este programa você precisa de uma chave nova. O caminho é remover o OTP atual e ativar de novo:

1. Mantenha o aplicativo antigo por perto até terminar, porque o site pode pedir um código dele.
2. Entre na sua conta no [site do GnJoy](https://gnjoyamericas.com/), clique no seu perfil e abra **Conexão OTP**.
3. Remova o OTP atual. Se não encontrar essa opção ou não tiver mais o aplicativo antigo, peça ajuda ao [suporte oficial](https://gravityus.freshdesk.com/support/home).
4. Clique em **Solicitação de serviço OTP**, digite o código que chegou no e-mail e clique em **Verificação concluída**.
5. Copie a chave nova do campo **Senha**, circulado em vermelho:

   ![Tela "Autenticação do serviço OTP" do site, com a chave circulada em vermelho no campo Senha](imagens/ragnarok-otp-seed.png)

6. No Autenticador, clique em **+ Adicionar conta**, cole a chave nova e clique em **Salvar**.
7. Digite no site o código de 6 dígitos do Autenticador e confirme.
8. Entre no jogo com o código novo. Se funcionar, apague a conta antiga do outro aplicativo.

### Cuidados

- Nunca mostre essa tela a ninguém nem publique uma foto dela. O QR code contém a mesma chave do campo **Senha**.
- Se alguém viu a sua chave, remova o OTP e ative de novo para gerar outra.
- Se o login der **Error 500 [9101]**, confira o código e use o e-mail escrito exatamente como no cadastro do OTP.

Fontes: [como ativar o OTP](https://ro.gnjoyamericas.com/pt/news/notice/11), [o que é OTP](https://gravityus.freshdesk.com/en/support/solutions/articles/157000359719-what-is-otp-) e [erro 9101](https://ro.gnjoyamericas.com/en/news/notice/125), do suporte oficial.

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
| `testes/` | Testes das chaves, do arquivo de contas e da janela com várias contas |

## Licença

O código deste projeto é software livre, sob a [GNU General Public License](LICENSE), versão 3 ou posterior. Você pode usar, estudar, modificar e distribuir o programa. Se distribuir uma versão modificada, ela precisa manter a mesma licença e oferecer o código-fonte. O programa vem sem nenhuma garantia. A licença também vale para o código do release v4, publicado antes deste arquivo.

O zip inclui o Python e outras bibliotecas, que continuam com as próprias licenças. Elas estão em `python\licencas`. A imagem da página do Ragnarok Online LATAM pertence aos seus donos e não faz parte desta licença.
