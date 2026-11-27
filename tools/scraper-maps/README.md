# Scraper de Prospecção — Salões de Festas Infantis

Esteira completa de coleta e qualificação de leads para a região de Jundiaí e entorno.

---

## Visão Geral do Fluxo

```
Codespaces + omkarcloud/google-maps-scraper
  └─► output/all_places.csv  (Raw_Maps)
                                        ┐
Apify — Instagram Profile Scraper       ├─► Google Sheets ──► Apps Script ──► Leads_Qualificados
  └─► export.csv             (Raw_Instagram)                                    (Score + WhatsApp)
```

---

## Arquivos gerados

| Arquivo | Descrição |
|---------|-----------|
| `dataset_crawler-google-places_*.csv` | CSV bruto do Apify Maps (582 registros) |
| `raw_maps_limpo.csv` | CSV limpo do Google Maps (7 colunas prontas para o Sheets) |
| `instagram_usernames.txt` | Lista dos 64 @usernames extraídos |
| `dataset_instagram-profile-scraper_*.csv` | CSV bruto do Apify Instagram (2.000 colunas) |
| `raw_instagram_limpo.csv` | **CSV limpo do Instagram (4 colunas prontas para o Sheets)** |

---

## Como importar no Google Sheets

Crie uma planilha no Google Sheets com 3 abas:

1. **Aba `Raw_Maps`**: Importe o arquivo `raw_maps_limpo.csv` (Arquivo > Importar > Fazer upload > Substituir dados na aba atual).
2. **Aba `Raw_Instagram`**: Importe o arquivo `raw_instagram_limpo.csv` (Arquivo > Importar > Fazer upload > Substituir dados na aba atual).
3. **Aba `Leads_Qualificados`**: Crie a aba em branco.

---

## Executar o Google Apps Script (`code.gs.js`)

1. Na sua planilha: menu **Extensões** > **Apps Script**.
2. Cole todo o código de [`code.gs.js`](file:///c:/Antigravity/Metal/tools/scraper-maps/code.gs.js).
3. Salve e clique em **Executar** (`processarLeadsSaloes`).
4. Autorize a execução na janela do Google.
5. Volte na aba `Leads_Qualificados`: os leads estarão ranqueados por Score, com links de WhatsApp prontos e separados por cores (verde para verificados, amarelo para validar).

### Pré-requisitos
- Conta GitHub (gratuita): [github.com](https://github.com)
- Acesso ao GitHub Codespaces (60h/mês grátis no plano Free)

### Passo a passo

```bash
# 1. Clonar o repositório base do scraper
git clone https://github.com/omkarcloud/google-maps-scraper
cd google-maps-scraper

# 2. Instalar dependências
python -m pip install -r requirements.txt

# 3. Copiar nosso script customizado como main.py
cp /workspaces/Metal/tools/scraper-maps/run_extracao.py main.py

# 4. Validar com 3 queries (modo teste)
python main.py --teste

# 5. Se funcionou, rodar a extração completa (18 queries, ~30–60 min)
python main.py
```

### Output
- Arquivo gerado: `output/all_places.csv`
- Colunas esperadas: `name, phone, address, reviews, rating, instagram_url, facebook_url, website, ...`
- Baixe via botão direito → **Download** no explorador de arquivos do Codespaces

---

## ETAPA 2 — Coleta de Dados do Instagram (Apify)

### Pré-requisitos
- Conta Apify (gratuita, $5/mês de crédito incluso): [apify.com](https://apify.com)

### Passo a passo

1. Acesse **apify.com → Store** → busque `Instagram Profile Scraper`
2. Em **Input**, campo **Usernames**: cole a lista de @usernames extraída da coluna `instagram_url` do CSV do Maps
3. Clique em **Start** e aguarde (~5 min para 100 perfis)
4. Vá em **Storage → Dataset → Export → CSV** e baixe o arquivo

### Colunas esperadas no CSV do Apify (ordem importa para o Apps Script)

| Coluna | Campo | Descrição |
|--------|-------|-----------|
| A | `username` | @ do perfil (sem @) |
| B | `followersCount` | Número de seguidores |
| C | `latestPosts` | Datas dos posts recentes (separadas por vírgula) |
| D | `externalUrl` | Link da bio (WhatsApp/site) |

> **⚠️ Atenção:** se o CSV do Apify tiver colunas em ordem diferente, ajuste os índices `row[0]`, `row[1]`, `row[2]`, `row[3]` em `code.gs.js` (linhas 29–38).

---

## ETAPA 3 — Google Sheets (Importar dados)

### Estrutura de abas necessárias

| Aba | Origem | Como criar |
|-----|--------|-----------|
| `Raw_Maps` | CSV do Codespaces | Arquivo → Importar → Upload |
| `Raw_Instagram` | CSV do Apify | Arquivo → Importar → Upload |
| `Leads_Qualificados` | Gerada pelo script | Criar aba vazia manualmente |

> **Regra:** A linha 1 de cada aba deve ser o **cabeçalho** (não dados). O Apps Script pula a linha 1.

---

## ETAPA 4 — Apps Script (`code.gs.js`)

### Passo a passo

1. Na planilha Google Sheets: **Extensões → Apps Script**
2. Apague o código padrão e cole o conteúdo de `code.gs.js`
3. Salve (Ctrl+S)
4. No seletor de função, escolha `processarLeadsSaloes`
5. Clique em **▶ Executar**
6. Na primeira vez: **Revisar permissões → Avançado → Ir para o script → Permitir**
7. Aguarde o alerta: `"Processamento concluído! X salões qualificados."`

### Régua de qualificação aplicada pelo script

| Critério | Regra |
|----------|-------|
| Seguidores | > 2.000 |
| Frequência | Último post < 15 dias **OU** ≥ 4 posts nos últimos 30 dias |
| Faturamento estimado | Implícito via volume de avaliações Google (≥ 50 → R$15k+) |

### Cálculo do Lead Score (0–100 pts)

| Fator | Pontos |
|-------|--------|
| Seguidores ≥ 10.000 | +40 pts |
| Seguidores ≥ 5.000 | +25 pts |
| Seguidores > 2.000 | +15 pts |
| Avaliações ≥ 150 | +40 pts |
| Avaliações ≥ 50 | +25 pts |
| Avaliações < 50 | +10 pts |
| ≥ 8 posts/30 dias | +20 pts |
| ≥ 4 posts/30 dias | +10 pts |

---

## Cidades-alvo

- Jundiaí SP
- Itupeva SP
- Louveira SP
- Várzea Paulista SP
- Campo Limpo Paulista SP
- Itatiba SP

## Custo mensal estimado

| Serviço | Plano | Custo |
|---------|-------|-------|
| GitHub Codespaces | Free | 0 (60h/mês) |
| Apify | Free | 0 ($5 crédito/mês) |
| Google Sheets + Apps Script | Google Account | 0 |
| **Total** | | **R$ 0,00** |
