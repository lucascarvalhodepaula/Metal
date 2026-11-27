# Scraper e Qualificação de Leads — Salões de Festas Infantis

Esteira 100% em nuvem e de custo zero para coleta, enriquecimento e qualificação de salões de festas e buffets infantis na região de Jundiaí e entorno.

---

## 🧭 Visão Geral do Fluxo Real (100% Apify + Google Sheets)

Eliminamos necessidade de Codespaces ou Python local para extração. Usamos o Apify para tudo:

```
[Apify] Google Maps Scraper (compass/crawler-google-places)
  └─► CSV Bruto do Maps (582 locais)
        └─► Filtrar 7 colunas essenciais ──► raw_maps_limpo.csv (Aba: Raw_Maps)
        └─► Extrair usernames de Instagram ──► instagram_usernames.txt (64 @perfis)
                                                       │
[Apify] Instagram Profile Scraper                      ▼
  └─► CSV Bruto do Instagram (63 perfis)
        └─► Filtrar 4 colunas essenciais ──► raw_instagram_limpo.csv (Aba: Raw_Instagram)
                                                       │
                                                       ▼
[Google Sheets + Apps Script (code.gs.js)]
  └─► Cruzamento, Filtro de Corte e Cálculo de Lead Score
        └─► Aba: Leads_Qualificados (Ordenada por Score com Link do WhatsApp)
```

---

## 💰 Gestão de Cotas e Limite de Gastos no Apify (Calculado)

O Apify disponibiliza **$5,00 USD/mês** no plano Free (renovado mensalmente).

### Consumo real da nossa extração:
1. **Google Maps Scraper (`compass/crawler-google-places`):**
   - Custo médio: ~$1,00 a $2,00 por 1.000 locais.
   - Nossos 18 termos (582 locais coletados): gastou aproximadamente **$0,60 a $1,00 USD**.
2. **Instagram Profile Scraper:**
   - Custo médio: ~$2,50 a $3,00 por 1.000 perfis (~$0,003 por perfil).
   - Nossos 64 perfis: gastou aproximadamente **$0,20 a $0,30 USD**.

**Consumo total da rodada:** ~**$1,00 a $1,30 USD** (restam ~$3,70 USD livres no mês).

### 🛡️ Lembrete Obrigatório: Configurar Limite de Proteção (Max USD)
Para garantir que a execução nunca ultrapasse seu crédito gratuito:
- Na tela de configuração do Actor (no Apify), antes de clicar em **Start**:
  - Abra a aba **Options** (ou **Pre-run settings**).
  - No campo **Max spend / Max cost limit**, defina:
    - Para o Maps Scraper: **`$2.00 USD`**
    - Para o Instagram Scraper: **`$1.00 USD`**
- Com isso, se houver qualquer loop ou excesso de resultados, o Apify pausa o scraper automaticamente sem cobrar do cartão nem estourar a cota.

---

## 📥 ETAPA 1: Google Maps Scraper (Apify)

- **Ator:** `compass/crawler-google-places`
- **Search terms:** 18 termos regionais (Buffet infantil, Salão de festas, Espaço para festas em Jundiaí, Itupeva, Louveira, Várzea Paulista, Campo Limpo Paulista e Itatiba).
- **Max results per search:** 100.
- **Exportação do Apify:** Vá em *Storage > Dataset > Export* e baixe como CSV.

### Colunas que usamos no Sheets (`Raw_Maps`):
Se você exportar direto do Apify selecionando colunas ou usar o script local para gerar o `raw_maps_limpo.csv`, as 7 colunas devem estar **exatamente nesta ordem**:

| Posição | Coluna / Campo Apify | Descrição |
| :---: | :--- | :--- |
| **A (0)** | `title` | Nome do Salão / Buffet |
| **B (1)** | `phone` | Telefone com DDD |
| **C (2)** | `city` | Cidade (Jundiaí, Itatiba, etc.) |
| **D (3)** | `reviewsCount` | Quantidade de avaliações no Google |
| **E (4)** | `totalScore` | Nota média (ex: 4.8) |
| **F (5)** | `website` | Site ou link cadastrado |
| **G (6)** | `instagram_url` | URL do Instagram (se o website for instagram.com) |

*(O arquivo pronto [`raw_maps_limpo.csv`](file:///c:/Antigravity/Metal/tools/scraper-maps/raw_maps_limpo.csv) já está nessa ordem exata).*

---

## 📸 ETAPA 2: Instagram Profile Scraper (Apify)

- **Ator:** `apify/instagram-profile-scraper`
- **Input:** Cole os usernames de [`instagram_usernames.txt`](file:///c:/Antigravity/Metal/tools/scraper-maps/instagram_usernames.txt).
- **Opções:** Limite de gasto em `$1.00 USD`.
- **Exportação do Apify:** Como o CSV bruto tem 2.000 colunas (aninhamento de posts), utilize a seleção de campos do Apify (*Selected fields*) ao exportar, ou utilize o arquivo [`raw_instagram_limpo.csv`](file:///c:/Antigravity/Metal/tools/scraper-maps/raw_instagram_limpo.csv) já gerado.

### Colunas que usamos no Sheets (`Raw_Instagram`):
As 4 colunas essenciais devem estar **exatamente nesta ordem**:

| Posição | Coluna / Campo Apify | Descrição |
| :---: | :--- | :--- |
| **A (0)** | `username` | Identificador do Instagram (sem @) |
| **B (1)** | `followersCount` | Número total de seguidores |
| **C (2)** | `latestPosts` *(ou timestamps)* | Datas dos posts recentes (separados por ponto-e-vírgula `;`) |
| **D (3)** | `externalUrl` | Link da bio (WhatsApp, Linktree ou site) |

---

## 📊 ETAPA 3: Montagem no Google Sheets

Crie uma planilha com 3 abas:
1. **`Raw_Maps`**: Importe [`raw_maps_limpo.csv`](file:///c:/Antigravity/Metal/tools/scraper-maps/raw_maps_limpo.csv).
2. **`Raw_Instagram`**: Importe [`raw_instagram_limpo.csv`](file:///c:/Antigravity/Metal/tools/scraper-maps/raw_instagram_limpo.csv).
3. **`Leads_Qualificados`**: Crie a aba vazia.

---

## ⚡ ETAPA 4: Execução do Apps Script (`code.gs.js`)

1. No Sheets: **Extensões** > **Apps Script**.
2. Cole o código de [`code.gs.js`](file:///c:/Antigravity/Metal/tools/scraper-maps/code.gs.js).
3. Salve e execute a função **`processarLeadsSaloes`**.
4. Conceda a permissão na primeira execução.

### Resultado gerado na aba `Leads_Qualificados`:
- 🟩 **Leads Verificados (Verde claro):** Salões que cruzaram Maps + Instagram e passaram no corte (> 2.000 seguidores + post recente nos últimos 15 dias ou 4 posts/mês).
- 🟨 **Verificar Instagram (Amarelo claro):** Salões com mais de 50 avaliações no Google que não tinham o Instagram no Maps (prospecção manual recomendada).
- **Link do WhatsApp:** Mensagem de abordagem consultiva já montada pronta para envio em 1 clique.

---

## 📁 Arquivos do Repositório

| Arquivo | Função |
| :--- | :--- |
| [`raw_maps_limpo.csv`](file:///c:/Antigravity/Metal/tools/scraper-maps/raw_maps_limpo.csv) | Base limpa do Google Maps (582 estabelecimentos) |
| [`instagram_usernames.txt`](file:///c:/Antigravity/Metal/tools/scraper-maps/instagram_usernames.txt) | 64 perfis extraídos para input no Apify |
| [`raw_instagram_limpo.csv`](file:///c:/Antigravity/Metal/tools/scraper-maps/raw_instagram_limpo.csv) | Base limpa de métricas do Instagram (63 perfis analisados) |
| [`code.gs.js`](file:///c:/Antigravity/Metal/tools/scraper-maps/code.gs.js) | Script de cruzamento e cálculo de Lead Score |
| [`run_extracao.py`](file:///c:/Antigravity/Metal/tools/scraper-maps/run_extracao.py) | Script alternativo (caso queira rodar local/Codespaces no futuro) |
