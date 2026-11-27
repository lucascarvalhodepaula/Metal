# Esteira de prospecção para salões de festas

Este procedimento reúne a extração do Google Maps, a auditoria de perfis no Instagram e a classificação dos leads em uma planilha Google. Execute as etapas na ordem indicada. O script de planilha depende da posição das colunas descrita abaixo.

## Critérios de qualificação

Um perfil entra em `Leads_Qualificados` quando atende simultaneamente a:

- Mais de **2.000 seguidores** no Instagram.
- Última publicação há **menos de 15 dias** ou pelo menos **4 publicações nos últimos 30 dias**.
- Estar em uma destas cidades: **Jundiaí, Itupeva, Louveira, Várzea Paulista, Campo Limpo Paulista ou Itatiba**.

O script também precisa encontrar o perfil auditado no CSV do Apify e o respectivo Instagram no CSV do Maps. Ele não filtra a cidade: a lista de cidades limita as buscas do Maps, e endereços que não forem reconhecidos aparecem como “Região de Jundiaí”. Para contexto adicional dos critérios operacionais, consulte `knowledge-base/operacional/03-automacao-ferramentas-leads.md`.

## Passo 1 — Extrair empresas do Google Maps no GitHub Codespaces

1. Abra o repositório da Agência Metal no GitHub e crie/abra um Codespace pela opção **Code > Codespaces**. Aguarde o ambiente ficar pronto.
2. No terminal do Codespaces, confirme que está na raiz do repositório (onde está a pasta `tools`) e instale as dependências:

   ```bash
   python -m pip install botasaurus google-maps-scraper
   ```

   Se `python` não existir no ambiente, use `python3` nos comandos de instalação e execução.
3. Execute o scraper:

   ```bash
   python tools/scraper-maps/run_extracao.py
   ```

4. O script dispara 18 buscas: três termos (`Buffet infantil`, `Salão de festas`, `Espaço para festas e eventos`) em seis cidades. Aguarde a mensagem `Extração concluída!` e confira a pasta `output` indicada pelo scraper. Localize o CSV mais recente e confira se há linhas de resultados e colunas de nome, telefone, endereço, avaliações, nota e Instagram.
5. Baixe o CSV para o computador pelo explorador de arquivos do Codespaces ou pelo menu de contexto do arquivo. Não edite a ordem das colunas: o Apps Script lê os campos do Maps pelas posições 1 a 6, contando a primeira coluna como posição 1:

   | Coluna | Conteúdo esperado |
   | --- | --- |
   | A | Nome (`name`) |
   | B | Telefone (`phone`) |
   | C | Endereço/cidade (`address`) |
   | D | Número de avaliações (`reviews`) |
   | E | Nota (`rating`) |
   | F | URL do Instagram (`instagram_url`) |
   | G | URL do Facebook (`facebook_url`, não usada no cruzamento) |

   O cabeçalho do CSV pode ter nomes diferentes, mas confirme que a ordem e os dados correspondem ao mapa acima. Se não corresponderem, não prossiga sem ajustar os índices em `code.gs.js`.

## Passo 2 — Auditar os perfis no Apify

1. A partir da coluna F do CSV do Maps, separe os usernames/URLs de Instagram válidos. Remova duplicados e descarte células vazias ou links que não sejam de perfil. O script relaciona os dados pelo username; mantenha o mesmo username para poder cruzar os CSVs.
2. No Apify, abra o ator **Instagram Profile Scraper** e forneça a lista de perfis. Use a modalidade gratuita disponível na conta; a franquia e os limites podem mudar.
3. Configure a coleta para incluir o username, contagem de seguidores e datas das publicações recentes. Execute a coleta e exporte os resultados como CSV.
4. Antes de colar, organize/confirme as colunas nesta ordem exata, mantendo a linha 1 como cabeçalho:

   | Coluna | Conteúdo esperado |
   | --- | --- |
   | A | Username, com ou sem `@` (`username`) |
   | B | Seguidores como número (`followersCount`) |
   | C | Datas das publicações em texto, separadas por vírgulas ou ponto e vírgula (`latestPosts`) |
   | D | Link da bio (`externalUrl`, opcional) |

   A coluna C precisa conter datas que o Google Apps Script consiga interpretar, por exemplo `2026-11-20, 2026-11-10, 2026-10-30`. Se o CSV exportado tiver objetos JSON, timestamps ou outra estrutura, converta-a para uma lista de datas antes da colagem. Não deixe datas de vários posts em células/colunas separadas: o script lê somente a coluna C.

## Passo 3 — Cruzar CSVs no Google Sheets e gerar os leads

1. Crie ou abra a planilha Google de prospecção. Crie estas três abas com os nomes exatos (maiúsculas/minúsculas e sublinhados): `Raw_Maps`, `Raw_Instagram` e `Leads_Qualificados`.
2. Em `Raw_Maps`, cole o CSV do Maps começando pela célula A1, incluindo o cabeçalho. Preserve a ordem A–G indicada no Passo 1.
3. Em `Raw_Instagram`, cole o CSV do Apify começando pela célula A1, incluindo o cabeçalho. Preserve a ordem A–D indicada no Passo 2.
4. Na planilha, abra **Extensões > Apps Script**. Copie todo o conteúdo de `tools/scraper-maps/code.gs.js` para o editor do projeto, salve e autorize as permissões solicitadas pelo Google na primeira execução. O arquivo tem extensão `.js` no repositório, mas seu conteúdo é Google Apps Script.
5. No seletor de funções do editor, escolha `processarLeadsSaloes` e clique em **Executar**. Concluída a execução, volte à planilha e aceite o alerta com a contagem de salões qualificados. `Leads_Qualificados` é limpa e preenchida novamente a cada execução; mantenha o histórico/exportação necessário antes de rodar de novo.
6. Confira a aba de saída: os leads aprovados estarão ordenados por `Score`, com seguidores, atividade, avaliações e `Link WhatsApp Pronto`. Se a coluna de telefone estiver vazia, o link exibirá `Sem Telefone`.

## Verificação e solução de problemas

- **Alerta de abas ausentes:** confira os nomes exatos das três abas.
- **Zero leads:** confirme a ordem das colunas nos dois CSVs, usernames coincidentes, datas válidas na coluna C e os cortes de seguidores/frequência. O script ignora perfis sem auditoria correspondente no Apify.
- **Cidade exibida como “Região de Jundiaí”:** o endereço da linha do Maps não continha uma das seis cidades reconhecidas. Confira a coluna C e a grafia do endereço.
- **Datas sem contagem ou frequência reprovada:** verifique se a coluna C contém texto com datas interpretáveis, separadas por vírgula ou ponto e vírgula. Sem datas válidas, o perfil não passa no critério de frequência.
- **Telefone/link ausente:** confira a coluna B do Maps. O script normaliza números brasileiros com DDD para o formato internacional usado no link de WhatsApp.
- **Cabeçalho sai certo, mas os dados parecem trocados:** o código lê colunas por índice, não pelo texto do cabeçalho. Reordene o CSV para os mapas das etapas 1 e 2 ou ajuste conscientemente os índices nos comentários correspondentes de `code.gs.js`.

## Resultado

A aba `Leads_Qualificados` contém somente perfis que passam os cortes de seguidores e frequência, cruzados entre Maps e Apify, em ordem decrescente de Lead Score. O script gera um link de WhatsApp com mensagem pré-preenchida quando há telefone disponível.
