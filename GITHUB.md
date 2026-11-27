# GitHub e Codespaces no Metal

Este guia descreve como conectar esta pasta ao GitHub e manter o Codespace e o Antigravity sincronizados. O repositório deve ser **privado**. Antes de cada commit e envio, revise as mudanças e aprove os arquivos que serão publicados.

## 1. Preparar o computador e o Antigravity

1. Instale o Git for Windows pelo site oficial e reinicie o Antigravity para atualizar o `PATH`.
2. No terminal integrado, confirme com `git --version`.
3. Configure sua identidade de commits (use o e-mail associado à sua conta GitHub, ou o endereço privado fornecido pelo GitHub):

   ```powershell
   git config --global user.name "Seu nome"
   git config --global user.email "seu-email-do-github"
   ```

4. No Antigravity, abra a pasta `Metal` e use o painel de controle de versão para autenticar no GitHub. Se abrir o navegador, conclua a autorização por lá. Não cole tokens em arquivos do projeto.

## 2. Criar e conectar o repositório

1. No GitHub, crie um repositório chamado `Metal`, marque-o como **Private** e deixe-o vazio (sem README, licença ou `.gitignore` inicial).
2. No terminal do Antigravity, na raiz `Metal`, inicialize o repositório e defina a branch principal:

   ```powershell
   git init
   git branch -M main
   git remote add origin https://github.com/SEU-USUARIO/Metal.git
   ```

3. Confirme o destino antes de preparar arquivos:

   ```powershell
   git remote -v
   git status --short
   ```

## 3. Revisar e fazer o primeiro envio

O `.gitignore` exclui credenciais comuns, caches, ambientes virtuais e exports locais de leads. Ele **não** exclui contratos, propostas nem transcrições; esses arquivos poderão fazer parte do histórico do repositório privado.

1. Inspecione a lista completa de arquivos que seriam adicionados:

   ```powershell
   git status --short --untracked-files=all
   ```

2. Revise o conteúdo dos arquivos privados e confirme que não há dados que não devam ficar no histórico remoto. O repositório privado restringe acesso, mas não substitui essa revisão.
3. Adicione somente os arquivos aprovados. Para selecionar tudo após a revisão:

   ```powershell
   git add -A
   git diff --cached --name-status
   git diff --cached
   ```

4. Se a revisão estiver correta, faça o primeiro commit e envio:

   ```powershell
   git commit -m "Inicializa workspace Metal"
   git push -u origin main
   ```

Não execute o passo 4 até revisar o diff staged. Se algo não for para o GitHub, remova-o do staging com `git restore --staged -- caminho/do/arquivo` e ajuste o `.gitignore` se for um padrão local recorrente.

## 4. Ciclo de trabalho com validação

Para cada tarefa local:

1. Atualize sua cópia antes de começar:

   ```powershell
   git pull --rebase
   ```

2. Faça a alteração e rode a validação local apropriada ao arquivo alterado.
3. Revise `git status`, `git diff` e os arquivos alterados no Antigravity. Não inclua arquivos alheios à tarefa.
4. Depois da sua validação, prepare somente os caminhos aprovados e revise novamente:

   ```powershell
   git add caminho/aprovado
   git diff --cached
   ```

5. Quando aprovar o diff staged, registre e envie:

   ```powershell
   git commit -m "Descreve a mudança"
   git push
   ```

`git update` não é um comando Git padrão. Use `git pull --rebase` para buscar e reaplicar seus commits locais sobre as atualizações remotas. Faça commits pequenos, com mensagens que expliquem a mudança.

## 5. Usar GitHub Codespaces

1. No repositório privado do GitHub, crie um Codespace a partir da branch `main`.
2. O Codespace é outro clone de trabalho; ele não espelha automaticamente a pasta local. Em cada ambiente, busque mudanças com `git pull --rebase` antes de trabalhar e envie commits com `git push` após revisar e validar.
3. Para evitar divergências, não edite simultaneamente o mesmo arquivo nos dois ambientes. Se ambos tiverem commits, sincronize com `git pull --rebase`, resolva conflitos e revise o diff antes de enviar.

## Checklist antes de publicar

- [ ] Estou no repositório e branch esperados (`git status --short --branch`).
- [ ] Revisei os nomes e o conteúdo dos arquivos staged (`git diff --cached`).
- [ ] Não incluí credenciais, exports locais, nem dados que não devam ficar no histórico remoto.
- [ ] Rodei a validação local adequada às mudanças.
- [ ] Aprovei explicitamente o commit e o push.
