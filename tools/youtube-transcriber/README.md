# YouTube Transcriber — Guia de Uso

Script Python que usa a API do Google Gemini para baixar, transcrever e gerar resumos estruturados de vídeos do YouTube, salvando o resultado em Markdown.

---

## Arquivos desta pasta

| Arquivo | Descrição |
| :--- | :--- |
| `transcrever_videos_copilot.py` | Script principal — não editar sem autorização |
| `resumos_videos.md` | Output consolidado com todos os resumos gerados |
| `checkpoint_videos.json` | Estado de progresso (evita reprocessar vídeos já transcritos) |

---

## Dependências
```bash
pip install google-generativeai
```
Ou conforme o `requirements.txt` do projeto (se houver).

---

## Como adicionar novos vídeos para transcrever

1. Abra `transcrever_videos_copilot.py`.
2. Localize a lista `URLS_VIDEOS` no início do arquivo.
3. Adicione a URL do vídeo do YouTube desejado.
4. Execute o script: `python transcrever_videos_copilot.py`
5. O resumo será adicionado ao `resumos_videos.md` e também salvo em um arquivo individual `XX-slug-do-video.md` na mesma pasta.

---

## Indexação automática (Skill)

Para catalogar apenas os novos arquivos `XX-*.md` no índice (`knowledge-base/youtube-playbooks/transcripts_index.json`), execute:

```bash
python skills/youtube_transcriber_indexer/index_transcripts.py
```

---

## Fluxo completo (da transcrição ao playbook)

```
1. Adicionar URL em URLS_VIDEOS
        ↓
2. Rodar o script → resumos_videos.md atualizado
        ↓
3. Revisar o resumo gerado
        ↓
4. Criar playbook estruturado em:
   knowledge-base/youtube-playbooks/NN-tema-curto.md
   (usar o template: knowledge-base/youtube-playbooks/00-template-resumo-video.md)
        ↓
5. Atualizar o índice em:
   knowledge-base/youtube-playbooks/_INDEX.md
```

---

## Onde ficam as transcrições brutas
Transcrições `.txt` brutas (pré-processamento) estão em:
```
knowledge-base/youtube-playbooks/raw/
```

---

## Observações
- O script usa **checkpoint automático** — se interrompido, retoma de onde parou.
- Modelos utilizados: configurados diretamente no script (`URLS_VIDEOS` e parâmetros no topo do arquivo).
- **Não mover nem renomear** `checkpoint_videos.json` enquanto houver vídeos pendentes.
