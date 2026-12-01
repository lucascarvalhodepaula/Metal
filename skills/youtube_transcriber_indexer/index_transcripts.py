import argparse
import json
import re
from pathlib import Path
from typing import Any


# Mapeamento de assuntos conhecidos e palavras-chave para classificação automática
ASSUNTOS_PALAVRAS_CHAVE: dict[str, list[str]] = {
    "Tráfego Pago": [
        "tráfego pago",
        "meta ads",
        "facebook ads",
        "anúncio",
        "anúncios",
        "campanha",
        "cpm",
        "ctr",
        "pixel",
        "criativo",
    ],
    "Prospecção e Vendas": [
        "prospecção",
        "venda",
        "vendas",
        "fechamento",
        "objeção",
        "objeções",
        "whatsapp",
        "follow-up",
        "cliente",
        "negociação",
    ],
    "Copywriting": [
        "copywriting",
        "copy",
        "headline",
        "gancho",
        "cta",
        "persuasão",
        "gatilho mental",
        "gatilhos mentais",
    ],
    "Redes Sociais e Instagram": [
        "instagram",
        "stories",
        "reels",
        "algoritmo",
        "seguidores",
        "engajamento",
        "enquete",
    ],
    "Oferta e Precificação": [
        "oferta",
        "low ticket",
        "ancoragem",
        "preço",
        "precificação",
        "produto",
        "funil",
    ],
    "Gestão e Estratégia": [
        "estratégia",
        "patrimônio",
        "gestão",
        "posicionamento",
        "branding",
        "escala",
    ],
}

PADRAO_ARQUIVO_VIDEO = re.compile(r"^\d{2}-.+\.md$")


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
    """Valida se o arquivo segue a estrutura padrão de transcrição/resumo."""
    linhas = [linha.strip() for linha in conteudo.splitlines() if linha.strip()]
    if not linhas or not linhas[0].startswith("# "):
        return False, "Falta título principal (# Título) na primeira linha."

    tem_secao_esperada = any(
        marcador in conteudo
        for marcador in (
            "# Principais tópicos",
            "## 00:00",
            "## 1. Resumo Executivo",
            "# Conclusões",
        )
    )
    if not tem_secao_esperada:
        return False, "Faltam seções padrão de análise/resumo."

    return True, ""


def extrair_assunto_principal(conteudo: str) -> str:
    """Analisa o texto da transcrição/resumo e retorna o assunto principal."""
    texto_lower = conteudo.lower()
    pontuacao: dict[str, int] = {}

    for assunto, palavras in ASSUNTOS_PALAVRAS_CHAVE.items():
        score = sum(texto_lower.count(palavra) for palavra in palavras)
        if score > 0:
            pontuacao[assunto] = score

    if pontuacao:
        return max(pontuacao, key=lambda k: pontuacao[k])

    # Caso não bata com nenhum assunto conhecido, cria um novo a partir do título
    primeira_linha = conteudo.splitlines()[0].lstrip("# ").strip()
    return primeira_linha[:50] if primeira_linha else "Outros"


def indexar_pasta(pasta_videos: Path, caminho_indice: Path) -> dict[str, Any]:
    """Varre a pasta, processa apenas arquivos novos válidos e atualiza o índice."""
    indice = carregar_indice(caminho_indice)
    processados = set(indice.get("processed_files", []))
    novos_adicionados: list[str] = []
    ignorados_invalidos: list[tuple[str, str]] = []

    if not pasta_videos.exists():
        raise FileNotFoundError(f"Pasta não encontrada: {pasta_videos}")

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

        assunto = extrair_assunto_principal(conteudo)
        slug = arquivo.stem
        topicos = indice.setdefault("topics", {})
        lista_assunto = topicos.setdefault(assunto, [])
        if slug not in lista_assunto:
            lista_assunto.append(slug)

        indice.setdefault("processed_files", []).append(arquivo.name)
        processados.add(arquivo.name)
        novos_adicionados.append(f"{arquivo.name} -> {assunto}")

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
        print(f"  + {item}")
    if resultado["ignorados_invalidos"]:
        print(f"Ignorados (estrutura inválida): {len(resultado['ignorados_invalidos'])}")
        for nome, motivo in resultado["ignorados_invalidos"]:
            print(f"  ! {nome}: {motivo}")
    print(f"Total no índice: {resultado['total_processados']}")


if __name__ == "__main__":
    main()
