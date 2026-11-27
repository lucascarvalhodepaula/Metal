# 03 - Arquitetura de Automação e Ferramentas de Leads (100% Nuvem)

## 1. Diretriz Técnica: Execução 100% em Nuvem e Versionamento Git
Toda a esteira de extração, enriquecimento e classificação roda em ambientes online gratuitos, sem instalação local, com controle de versão centralizado no GitHub:
- **Repositório GitHub Próprio:** Armazena a configuração customizada do scraper (`main.py`), os scripts do Google Apps Script (`.gs`) e o histórico de alterações/commits.
- **Extração Maps:** GitHub Codespaces (ambiente Linux em nuvem) executando o fork/clone de `omkarcloud/google-maps-scraper` (instalado via `python -m pip install botasaurus` + `requirements.txt` dentro da pasta correta).
- **Auditoria Social:** Apify (nuvem com créditos gratuitos mensais).
- **Orquestração e CRM:** Google Sheets + Google Apps Script.

---

## 2. Critérios de Filtro e Qualificação do Lead (Definidos)
Para garantir que apenas salões estruturados e com capacidade financeira (> R$ 15k/mês) entrem na fila de abordagem:
1. **Presença Digital:** Possuir perfil ativo no Instagram e página no Facebook.
2. **Audiência Mínima:** **Mais de 2.000 seguidores** no Instagram.
3. **Frequência de Postagem:** **Último post há menos de 15 dias OU pelo menos 4 posts nos últimos 30 dias**.
4. **Canal de Atendimento:** Número de WhatsApp ativo (preferencialmente WhatsApp Business).
5. **Capacidade Financeira (> R$ 15k/mês):** Volume relevante de avaliações no Google Maps (mínimo de 50 avaliações como referência).
6. **Cidades da Primeira Varredura:** Jundiaí, Itupeva, Louveira, Várzea Paulista, Campo Limpo Paulista e Itatiba.

---

## 3. Stack de Ferramentas Online (Versões Gratuitas e Limites)

### Etapa A: Extração Base em Nuvem (Google Maps + Links Sociais)
- **Principal — `omkarcloud/google-maps-scraper` via GitHub Codespaces:**
  - *Setup sem erro no Codespaces:* Verificar o diretório raiz (`ls -la`) ou instalar diretamente as dependências do framework (`python3 -m pip install botasaurus google-maps-scraper`).
  - *Função:* Extrai nome, endereço, telefone, nota, total de avaliações no Google e visita o site/link da bio cadastrado no Maps para capturar os links exatos de **Instagram e Facebook**.
  - *Custo / Limite Free:* **100% gratuito e sem limite de registros** (dentro das 60h/mês gratuitas do GitHub Codespaces).
- **Backup Rápido — Instant Data Scraper (Extensão Chrome):**
  - *Função:* Raspa resultados diretamente da tela de pesquisa do Google Maps para CSV caso ocorra alguma mudança no layout do Google.
  - *Custo / Limite Free:* **100% gratuito e ilimitado**.

### Etapa B: Auditoria de Instagram em Nuvem (Seguidores e Frequência)
- **Apify (Instagram Profile Scraper):**
  - *Função:* Recebe a lista de URLs/@ do Instagram extraídos na Etapa A e retorna: contagem exata de seguidores (`> 2000`), texto da bio (capturando links `wa.me`), flag de conta comercial e **data das últimas postagens** para validar a regra (`último post < 15 dias` OU `>= 4 posts nos últimos 30 dias`).
  - *Custo / Limite Free:* **\$5,00 de crédito gratuito renovável todo mês** (sem cartão de crédito), permitindo auditar entre **1.800 e 10.000 perfis/mês**.

### Etapa C: Validação de Porte (Faturamento > R$ 15k), a validação não é obrigatório mas recomendável
- **BrasilAPI / ReceitaWS (Consulta CNPJ via Google Apps Script):**
  - *Função:* API pública gratuita consultada diretamente pelo Apps Script na planilha para verificar o porte da empresa pelo CNPJ (quando extraído do site/rodapé), descartando **MEI** e priorizando **ME/EPP**.
  - *Custo / Limite Free:* **Gratuito** (3 consultas/minuto na ReceitaWS; sem limite rígido na BrasilAPI).

### Etapa D: Orquestração e CRM (Google Sheets + Apps Script + Clasp/GitHub)
- **Planilha Centralizadora (Google Drive):** Recebe os CSVs gerados no Codespaces e no Apify.
- **Automação via Apps Script (Versionado no GitHub):**
  - Cruza as abas pelo `@` do Instagram ou nome do salão.
  - Aplica a régua de corte (`Seguidores > 2000` e `Último post < 15 dias` ou `>= 4 posts em 30 dias`).
  - Calcula o *Lead Score* e gera o **Link Direto para WhatsApp (`https://api.whatsapp.com/send?phone=...&text=...`)** com a mensagem personalizada.
  - Controla o funil (`Não Contatado`, `Mensagem Enviada`, `Vídeo Enviado`, `Reunião Agendada`, `Fechado`, `Descartado`).
