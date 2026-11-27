# Metal — Agência de Tráfego para Salões de Festas

**Dono:** Lucas (Analista de Sistemas / Gestor de Tráfego)
**Parceira Criativa:** Denirene (artes estáticas 1080x1350 e 1080x1920)
**Nicho:** Salões de festas infantis, buffets e espaços de eventos
**Região:** Jundiaí, Itupeva, Louveira, Várzea Paulista, Campo Limpo Paulista e Itatiba

---

## Mapa do Projeto

```
Metal/
├── README.md                     ← Você está aqui
├── AGENTS.md                     ← Contexto e regras para o agente IA
│
├── knowledge-base/
│   ├── operacional/              ← Documentação interna da agência
│   │   ├── 01-modelo-negocio-precificacao.md
│   │   ├── 02-rotina-operacional-tarefas.md
│   │   ├── 03-automacao-ferramentas-leads.md
│   │   └── 04-playbook-comercial-scripts.md
│   │
│   ├── youtube-playbooks/        ← Resumos processados de vídeos de referência
│   │   ├── _INDEX.md             ← Índice de decisão — consultar primeiro
│   │   ├── 00-template-resumo-video.md
│   │   └── raw/                  ← Transcrições brutas (.txt) dos vídeos
│   │
│   └── meta-ads-best-practices.md ← Boas práticas Meta Ads 2025/2026
│
├── clientes/                     ← Um subdiretório por cliente ativo
│   └── _TEMPLATE-CLIENTE/        ← Copiar ao fechar novo cliente
│       ├── briefing.md
│       ├── relatorios/
│       └── criativos/
│
├── comercial/                    ← Prospecção e vendas
│   ├── Proposta-Trafego-Pago-Padrao.pdf
│   └── leads/                    ← Outputs do scraper de leads (CSVs)
│
├── tools/
│   └── youtube-transcriber/      ← Script Python de transcrição automática
│       ├── transcrever_videos_copilot.py
│       ├── resumos_videos.md
│       └── README.md
│
└── .agent/
    ├── rules/                    ← Regras adicionais para o agente IA
    └── workflows/
        └── process-youtube-transcript.md
```

---

## Decisões de Negócio (Resumo Executivo)

| Item | Definição |
| :--- | :--- |
| **Oferta** | Solução única — sem pacotes. Gestão Meta Ads + Copy + Relatórios |
| **Honorário** | R$ 1.000 a R$ 1.200 / mês |
| **Verba de mídia** | R$ 700 a R$ 1.000 / mês (pago direto ao Meta) |
| **ICP (cliente ideal)** | Salões com faturamento > R$ 15.000/mês |
| **Filtro financeiro** | Investimento total ≤ 10% do faturamento bruto |
| **Janela operacional** | Máximo 10h/semana — terças e sextas à noite + sábados |
| **Captação** | Outbound cirúrgico (sem anúncios próprios por enquanto) |
| **Criativos** | Artes estáticas pela Denirene — Feed (1080x1350) e Stories (1080x1920) |

---

## Fluxo Semanal

```
Segunda a Sexta (10-15 min/dia)
  └── Monitoramento: verba entregue, saldo, bloqueios → NÃO otimizar

Terça à noite
  └── Otimização 1: métricas, pausar perdedores, escalar vencedores

Sexta à noite
  └── Otimização 2: subir novos criativos para o fim de semana

Sábado de manhã
  └── Comercial: onboarding de novos clientes ou calls de fechamento
```

---

## Onde encontrar o quê

| Precisa de... | Vá para... |
| :--- | :--- |
| Regras de campanha Meta Ads | `knowledge-base/meta-ads-best-practices.md` |
| Scripts de prospecção e abordagem | `knowledge-base/operacional/04-playbook-comercial-scripts.md` |
| Critérios de qualificação de lead | `knowledge-base/operacional/03-automacao-ferramentas-leads.md` |
| Qual playbook do YouTube consultar | `knowledge-base/youtube-playbooks/_INDEX.md` |
| Template para novo cliente | `clientes/_TEMPLATE-CLIENTE/briefing.md` |
| Como usar o script de transcrição | `tools/youtube-transcriber/README.md` |
| Proposta comercial em PDF | `comercial/Proposta-Trafego-Pago-Padrao.pdf` |

---

## Regras do Agente IA (Resumo)
> Veja o arquivo `AGENTS.md` para a versão completa.

1. Sempre consultar `knowledge-base/youtube-playbooks/_INDEX.md` antes de propor estruturas de campanha ou copy.
2. Nunca propor workflows que exijam edições diárias de campanha.
3. Nunca expor dados de clientes ativos (LGPD).
4. Respeitar a janela de 10h/semana em qualquer sugestão operacional.


## GitHub e Codespaces

Veja [GITHUB.md](GITHUB.md) para configurar o GitHub, validar altera��es e sincronizar este workspace com um Codespace.
