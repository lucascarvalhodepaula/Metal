---
name: youtube_transcriber_indexer
description: Verifica a pasta de transcrições do YouTube, analisa apenas arquivos novos fora do índice, valida a estrutura padrão, identifica o assunto principal e atualiza o índice JSON.
---

# YouTube Transcriber Indexer

Esta skill automatiza a catalogação de novos resumos/transcrições gerados pelo `transcrever_videos_copilot.py`.

## O que ela faz

1. Varre a pasta de saída (`tools/youtube-transcriber/` por padrão) buscando arquivos no padrão `XX-*.md`.
2. Compara com `knowledge-base/youtube-playbooks/transcripts_index.json` e processa **apenas arquivos novos** (que ainda não estão em `processed_files`).
3. Valida se o arquivo está dentro da estrutura padrão (título `# ...` + seções esperadas de análise/resumo).
4. Analisa o conteúdo do vídeo (título, tópicos e corpo) para determinar o **assunto principal**.
5. Atualiza `transcripts_index.json`, incluindo o arquivo em um assunto existente ou criando um novo assunto.

## Como executar

```bash
python skills/youtube_transcriber_indexer/index_transcripts.py
```

Parâmetros opcionais:
- `--pasta`: caminho da pasta com os arquivos `.md` (padrão: `tools/youtube-transcriber`).
- `--indice`: caminho do arquivo JSON de índice (padrão: `knowledge-base/youtube-playbooks/transcripts_index.json`).
