import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any


PADRAO_ARQUIVO_VIDEO = re.compile(r"^\d{2}-.+\.md$", re.IGNORECASE)
PADROES_SECAO = (
    "# Principais tópicos",
    "## 00:00",
    "## 1. Resumo Executivo",
    "# Conclusões",
)
PALAVRAS_COMUNS = {
    "a", "as", "o", "os", "um", "uma", "de", "do", "da", "dos", "das",
    "e", "ou", "para", "por", "com", "sem", "em", "no", "na", "nos", "nas",
    "sobre", "como", "que", "seu", "sua", "seus", "suas", "mais", "menos",
    "muito", "muitas", "muitos", "ser", "ter", "fazer", "the", "and", "of",
    "to", "in", "how", "what", "why", "with", "from",
}


def normalizar(texto: str) -> str:
    """Remove acentos e normaliza texto para comparar categorias e termos."""
    decomposed = unicodedata.normalize("NFKD", texto.casefold())
    sem_acentos = "".join(char for char in decomposed if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", " ", sem_acentos).strip()


def carregar_indice(caminho_indice: Path) -> dict[str, Any]:
    """Carrega o índice JSON existente ou retorna estrutura inicial."""
    if caminho_indice.exists():
        return json.loads(caminho_indice.read_text(encoding="utf-8"))
    return {"topics": {}, "processed_files": []}


def salvar_indice(caminho_indice: Path, indice: dict[str, Any]) -> None:
    """Salva o índice JSON formatado."""
    caminho_indice.parent.mkdir(parents=True, exist_ok=True)
    caminho_indice.write_text(
        json.dumps(indice, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def validar_estrutura(conteudo: str) -> tuple[bool, str]:
    """Valida se o arquivo segue uma estrutura reconhecível de resumo/transcrição."""
    linhas = [linha.strip() for linha in conteudo.splitlines() if linha.strip()]
    if not linhas or not linhas[0].startswith("# "):
        return False, "Falta título principal (# Título) na primeira linha."

    texto_normalizado = normalizar(conteudo)
    secoes_normalizadas = [normalizar(secao.lstrip("# ")) for secao in PADROES_SECAO]
    if not any(secao in texto_normalizado for secao in secoes_normalizadas):
        return False, "Faltam seções padrão de análise/resumo."

    return True, ""


def extrair_sinais(conteudo: str) -> tuple[str, list[str]]:
    """Extrai título e termos de cabeçalhos para a classificação local de apoio."""
    linhas = [linha.strip() for linha in conteudo.splitlines() if linha.strip()]
    titulo = linhas[0][2:].strip() if linhas and linhas[0].startswith("# ") else ""
    termos: list[str] = []
    for linha in linhas[1:]:
        if linha.startswith("#"):
            texto_cabecalho = re.sub(r"^#+\s*", "", linha)
            texto_cabecalho = re.sub(r"^\d{1,2}:\d{2}(?::\d{2})?\s*[-–—:]?\s*", "", texto_cabecalho)
            texto_cabecalho = re.sub(r"^\d+[.)]\s*", "", texto_cabecalho)
            if normalizar(texto_cabecalho) not in {normalizar(s.lstrip("# ")) for s in PADROES_SECAO}:
                termos.extend(palavras_chave(texto_cabecalho))
    termos.extend(palavras_chave(titulo))
    return titulo, list(dict.fromkeys(termos))


def palavras_chave(texto: str) -> list[str]:
    return [
        token for token in normalizar(texto).split()
        if len(token) > 2 and token not in PALAVRAS_COMUNS
    ]


def extrair_assunto_principal(
    conteudo: str, assuntos_existentes: list[str] | None = None
) -> tuple[str, str, str]:
    """Classifica localmente por sinais textuais; a skill usa análise semântica do agente."""
    titulo, termos = extrair_sinais(conteudo)
    if not titulo:
        return "Outros", "baixa", "Não foi possível identificar um título."

    existentes = assuntos_existentes or []
    termos_conteudo = set(termos)
    melhor_assunto = ""
    melhor_score = 0.0
    for assunto in existentes:
        termos_assunto = set(palavras_chave(assunto))
        if not termos_assunto:
            continue
        intersecao = len(termos_conteudo & termos_assunto)
        score = intersecao / len(termos_assunto)
        if score > melhor_score:
            melhor_assunto, melhor_score = assunto, score

    if melhor_assunto and melhor_score >= 0.5:
        confianca = "alta" if melhor_score >= 0.75 else "média"
        motivo = f"{int(melhor_score * 100)}% dos termos do tema existente aparecem no título ou nos tópicos."
        return melhor_assunto, confianca, motivo

    # Para assuntos inéditos, usa o título como rótulo explícito em vez de forçar
    # o vídeo para uma taxonomia fixa ou inferir um tema a partir de palavras genéricas.
    tema = re.sub(r"\s+", " ", titulo).strip(" -–—:;,.!?")[:60] or "Outros"
    if termos:
        return tema, "média", "Tema novo sugerido pelo título; confirme a semântica ao usar a skill."
    return tema, "baixa", "Tema baseado apenas no título, sem tópicos úteis para comparação."


def indexar_pasta(pasta_videos: Path, caminho_indice: Path) -> dict[str, Any]:
    """Varre a pasta, processa apenas arquivos novos válidos e atualiza o índice."""
    indice = carregar_indice(caminho_indice)
    processados = set(indice.get("processed_files", []))
    novos_adicionados: list[dict[str, str]] = []
    ignorados_invalidos: list[tuple[str, str]] = []

    if not pasta_videos.exists():
        raise FileNotFoundError(f"Pasta não encontrada: {pasta_videos}")

    topicos = indice.setdefault("topics", {})
    for arquivo in sorted(pasta_videos.iterdir()):
        if not arquivo.is_file() or not PADRAO_ARQUIVO_VIDEO.match(arquivo.name):
            continue
        if arquivo.name in processados:
            continue

        conteudo = arquivo.read_text(encoding="utf-8")
        valido, motivo = validar_estrutura(conteudo)
        if not valido:
            ignorados_invalidos.append((arquivo.name, motivo))
            continue

        assunto, confianca, justificativa = extrair_assunto_principal(
            conteudo, list(topicos.keys())
        )
        slug = arquivo.stem
        lista_assunto = topicos.setdefault(assunto, [])
        if slug not in lista_assunto:
            lista_assunto.append(slug)

        indice.setdefault("processed_files", []).append(arquivo.name)
        processados.add(arquivo.name)
        novos_adicionados.append({
            "arquivo": arquivo.name,
            "assunto": assunto,
            "confianca": confianca,
            "justificativa": justificativa,
        })

    salvar_indice(caminho_indice, indice)
    return {
        "novos_adicionados": novos_adicionados,
        "ignorados_invalidos": ignorados_invalidos,
        "total_processados": len(indice.get("processed_files", [])),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Indexa novos arquivos de transcrição de vídeos do YouTube."
    )
    parser.add_argument(
        "--pasta",
        type=Path,
        default=Path("tools/youtube-transcriber"),
        help="Pasta onde ficam os arquivos XX-slug.md",
    )
    parser.add_argument(
        "--indice",
        type=Path,
        default=Path("knowledge-base/youtube-playbooks/transcripts_index.json"),
        help="Caminho do arquivo JSON de índice",
    )
    args = parser.parse_args()

    resultado = indexar_pasta(args.pasta, args.indice)
    print(f"Novos indexados: {len(resultado['novos_adicionados'])}")
    for item in resultado["novos_adicionados"]:
        print(
            f"  + {item['arquivo']} -> {item['assunto']} "
            f"(confiança {item['confianca']}: {item['justificativa']})"
        )
    if resultado["ignorados_invalidos"]:
        print(f"Ignorados (estrutura inválida): {len(resultado['ignorados_invalidos'])}")
        for nome, motivo in resultado["ignorados_invalidos"]:
            print(f"  ! {nome}: {motivo}")
    print(f"Total no índice: {resultado['total_processados']}")


if __name__ == "__main__":
    main()
