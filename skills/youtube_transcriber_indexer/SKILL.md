---
name: youtube_transcriber_indexer
description: Analisa novas transcrições do YouTube sobre qualquer assunto, classifica semanticamente o tema principal e atualiza o índice JSON.
---

# YouTube Transcriber Indexer

Use esta skill para catalogar resumos e transcrições gerados pelo `transcrever_videos_copilot.py`, independentemente do assunto do vídeo.

## Fluxo

1. Procure na pasta de saída (`tools/youtube-transcriber/` por padrão) arquivos no padrão `XX-*.md`.
2. Leia `knowledge-base/youtube-playbooks/transcripts_index.json`, se existir. Processe apenas arquivos ainda não listados em `processed_files`.
3. Valide cada arquivo novo: a primeira linha deve ser um título `# ...` e o conteúdo deve conter uma seção de análise/resumo reconhecível.
4. Para cada arquivo válido, leia o título, a seção de principais tópicos e o conteúdo do resumo/transcrição. Determine o assunto central com base no que o vídeo ensina ou discute, e não em ocorrências isoladas de palavras.
5. Compare semanticamente com os temas já existentes. Reutilize o tema mais adequado quando representar a mesma área; crie um novo tema curto e claro quando o assunto for diferente. Não force temas de marketing nem use `Outros` apenas porque o assunto não é conhecido.
6. Classifique automaticamente mesmo quando houver alguma ambiguidade. Para cada arquivo, informe no resultado o tema escolhido, a confiança (`alta`, `média` ou `baixa`) e uma justificativa curta. Use confiança baixa quando o título for vago, o resumo for insuficiente ou houver mais de uma interpretação plausível.
7. Atualize `topics` e `processed_files`, preservando os demais dados e o formato JSON existente. Não inclua justificativa ou confiança no JSON.

## Script local de apoio

O script oferece uma classificação heurística quando executado diretamente, sem serviço externo ou modelo. Ele compara título/tópicos com os temas existentes e sugere um tema novo pelo título quando não encontra correspondência. Use o resultado como apoio; ao operar pela skill, prefira a interpretação semântica do conteúdo descrita acima.

```bash
python skills/youtube_transcriber_indexer/index_transcripts.py
```

Parâmetros opcionais:
- `--pasta`: caminho da pasta com os arquivos `.md` (padrão: `tools/youtube-transcriber`).
- `--indice`: caminho do arquivo JSON de índice (padrão: `knowledge-base/youtube-playbooks/transcripts_index.json`).
