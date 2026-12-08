import json
import os
import random
import re
import time
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types


# ============================================================
# CONFIGURAÇÕES
# ============================================================

ARQUIVO_SAIDA = Path("resumos_videos.md")
ARQUIVO_CHECKPOINT = Path("checkpoint_videos.json")

MAX_TENTATIVAS_503 = 3

ESPERA_ENTRE_VIDEOS = (8, 15)
ESPERA_BASE_503 = 20
ESPERA_MAXIMA_503 = 180

# Se True, apenas mostra os modelos e encerra.
SOMENTE_LISTAR_MODELOS = False

# Se True, modelos adequados descobertos serão usados como fallback.
USAR_FALLBACK_AUTOMATICO = True

modelos_esgotados: set[str] = set()
modelos_incompativeis: set[str] = set()


URLS_VIDEOS = [
    "https://www.youtube.com/watch?v=o8lWIv09KI0",
    "https://www.youtube.com/watch?v=Rg-h0cFD1cU",
    "https://www.youtube.com/watch?v=RQMFK1kpviU",
    "https://www.youtube.com/watch?v=ACS59TptrN0",
    "https://www.youtube.com/watch?v=LYOhDz12vaU",
    "https://www.youtube.com/watch?v=bMCSwql04Ug",
    "https://www.youtube.com/watch?v=IGEOiCgFnZY",
    "https://www.youtube.com/watch?v=BvAiSjxwzHE",
    "https://www.youtube.com/watch?v=NUzlPFPzOu8",
    "https://www.youtube.com/watch?v=hcyeJl2ZNRo",
    "https://www.youtube.com/watch?v=AgEl3uB8N74",
    "https://www.youtube.com/watch?v=hwecyZSkmdI",
    "https://www.youtube.com/watch?v=CYgMPmNBOLY&pp=0gcJCagIAYcqIYzv",
    "https://www.youtube.com/watch?v=XSKTEK1-pcg",
    "https://www.youtube.com/watch?v=Gh_OyLJk4dA",
    "https://www.youtube.com/watch?v=Msl_rWLBip0",
    "https://www.youtube.com/watch?v=xthEgpCmWlo",
    "https://www.youtube.com/watch?v=y9UBsRj_pzY",
    "https://www.youtube.com/watch?v=AUZIYQH1sp8f63NAuqNMJJDJd9nk-CUoWPkSBlcx_yn54nGlcMLroADzteE6KPQos2nbXsDMIV30xPuwIdzSC7yzh16GBAFfye7BgL1jMpSN9XvROsZmURX8VV-t3elJqpIGADCa",
    "https://www.youtube.com/watch?v=AUZIYQGwg_iU12W3aKcSPqz2DjRaqPGHRWSs8wP4dEKC_kxWcjtcyz9RiQu4hGCxjihqFVcMKyaL64kLdTm1Oy2X9yMFGywpyuAmus-uNJvxHq53RzfY20uMI0ZjI_OGr4ibSkrE",
    "https://www.youtube.com/watch?v=AUZIYQGEjYXS_DHT8_kuqtHvpqGF9AQj-qhrxA3GWMMwwAKghET6mLohmkEQcrZyBeDFaaJ9imE5pRHmZlRuwht5u-7k37IHx33rUKgW_qmvmCkR5KSEss_zzv52lsEmTYdiOwby",
    "https://www.youtube.com/watch?v=AUZIYQHa1y_uOa7JMsv8GuDjVes0ma0f5hefW9dXdh_8XfGRZYNHoRJXLdRwU5aSwgP4XIs4D2smi7W3evns4xc8WeGZ59mCWRqR8rBgAHfg3LZMfKjsR1YhXskL0fawDDSMT1LG",
    "https://www.youtube.com/watch?v=AUZIYQGZti5R6qlxlz-NgefWX1Vl-FVJFKhcQOtPBZizw-5PnGGBe67FcZmB4woGrCnuLQ30cGmPqGZCbUdM1mdWmLWcCh1bT2X14g8JvwzRQISRq_XSb2ZjcE_BjAX4dEx3MEt9",
]


SYSTEM_INSTRUCTION = """

Você é um assistente especialista em análise estruturada de conteúdo em vídeo.

Antes da análise, identifique os metadados do vídeo e comece
OBRIGATORIAMENTE a resposta exatamente neste formato:

TITULO_VIDEO: título completo do vídeo
DATA_PUBLICACAO: DD-MM-YYYY

Se a data exata de publicação não puder ser determinada:
DATA_PUBLICACAO: NAO_IDENTIFICADA

Depois dos metadados, entregue

Divida o vídeo em intervalos de 3 a 4 minutos, cuidando para não fragmentar ideias e sequências:

## 00:00 - 04:00
Resumo objetivo do conteúdo apresentado neste período.

## 04:00 - 08:00
Resumo objetivo do conteúdo apresentado neste período.

Continue até o final do vídeo.

# Principais tópicos

- Tópico 1
- Tópico 2
- Tópico 3

# Conceitos importantes

Liste conceitos, tecnologias, ferramentas, métodos ou ideias relevantes
e explique brevemente cada item.

# Conclusões

Apresente as principais conclusões do conteúdo.

# Ações práticas

Liste ações, recomendações ou próximos passos sugeridos no vídeo.

Regras:
- Não invente informações ausentes no vídeo.
- Preserve nomes de tecnologias, produtos, pessoas e ferramentas.
- Seja técnico quando o conteúdo exigir.
- Evite repetir a mesma informação entre as seções.
- Prefira precisão a generalizações.
- Se uma parte do vídeo não puder ser interpretada, informe isso claramente.
"""


# ============================================================
# EXCEÇÕES INTERNAS
# ============================================================

class ErroTemporario503(Exception):
    """O modelo está temporariamente indisponível."""


class CotaModeloEsgotada(Exception):
    """A cota do modelo foi esgotada."""


class ErroModeloIncompativel(Exception):
    """O modelo não suporta a entrada ou a operação solicitada."""


class ErroNaoRecuperavel(Exception):
    """Erro que não deve receber novas tentativas automáticas."""


# ============================================================
# FUNÇÕES AUXILIARES PARA MODELOS
# ============================================================

def normalizar_nome_modelo(nome: str) -> str:
    """
    Remove o prefixo 'models/' porque generate_content normalmente
    aceita somente o identificador do modelo.
    """

    return nome.removeprefix("models/")


def obter_acoes_suportadas(modelo: Any) -> list[str]:
    """
    Compatibilidade entre versões do google-genai.

    Algumas versões podem expor:
    - supported_actions
    - supported_generation_methods
    """

    acoes = getattr(modelo, "supported_actions", None)

    if acoes is None:
        acoes = getattr(
            modelo,
            "supported_generation_methods",
            None,
        )

    if not acoes:
        return []

    return [str(acao) for acao in acoes]
    
def extrair_metadados_resultado(
    resultado: str,
) -> tuple[str, str, str]:
    """
    Extrai título, data de publicação e análise da resposta.
    """

    titulo_match = re.search(
        r"^TITULO_VIDEO:\s*(.+)$",
        resultado,
        flags=re.MULTILINE | re.IGNORECASE,
    )

    data_match = re.search(
        r"^DATA_PUBLICACAO:\s*(.+)$",
        resultado,
        flags=re.MULTILINE | re.IGNORECASE,
    )

    titulo = (
        titulo_match.group(1).strip()
        if titulo_match
        else "Não identificado"
    )

    data_publicacao = (
        data_match.group(1).strip()
        if data_match
        else "Não identificada"
    )

    # Remove as linhas técnicas antes de salvar a análise.
    analise = re.sub(
        r"^TITULO_VIDEO:.*$\n?",
        "",
        resultado,
        flags=re.MULTILINE | re.IGNORECASE,
    )

    analise = re.sub(
        r"^DATA_PUBLICACAO:.*$\n?",
        "",
        analise,
        flags=re.MULTILINE | re.IGNORECASE,
    )

    return (
        titulo,
        data_publicacao,
        analise.strip(),
    )

def obter_status_video_no_markdown(
    url: str,
) -> str | None:
    """
    Procura a URL no arquivo Markdown e obtém o Status
    registrado no mesmo bloco.

    Retorna:
        "concluído"
        "pendente"
        outro status encontrado
        None -> URL não encontrada
    """

    if not ARQUIVO_SAIDA.exists():
        return None

    conteudo = ARQUIVO_SAIDA.read_text(
        encoding="utf-8",
    )

    # Cada vídeo termina em uma linha ---
    blocos = re.split(
        r"\n---\s*\n",
        conteudo,
    )

    for bloco in blocos:

        if url not in bloco:
            continue

        status_match = re.search(
            r"\*\*Status:\*\*\s*(.+)",
            bloco,
            flags=re.IGNORECASE,
        )

        if status_match:
            return status_match.group(1).strip()

        return "sem status"

    return None

def video_ja_concluido(url: str) -> bool:

    status = obter_status_video_no_markdown(url)

    if status is None:
        return False

    return status.lower() == "concluído"
    
def suporta_generate_content(modelo: Any) -> bool:
    """Verifica se o modelo declara suporte a generateContent."""

    acoes = obter_acoes_suportadas(modelo)

    return any(
        acao.lower().replace("_", "") == "generatecontent"
        for acao in acoes
    )


def modelo_parece_adequado_para_video(nome: str) -> bool:
    """
    Elimina modelos claramente destinados a outras finalidades.

    Essa filtragem não garante que o modelo aceite vídeos do YouTube,
    mas evita tentar modelos de embedding, imagem, TTS, Live etc.
    """

    nome = nome.lower()

    termos_excluidos = (
        "embedding",
        "embed",
        "imagen",
        "image",
        "veo",
        "live",
        "audio",
        "music",
        "aqa",
        "robotics",
        "computer-use",
        "nano-banana",
    )

    return not any(termo in nome for termo in termos_excluidos)


def prioridade_modelo(nome: str) -> tuple[int, str]:
    """
    Ordena modelos por preferência para análise de vídeos em lote.

    Quanto menor o número, maior a prioridade.
    """

    nome = nome.lower()

    if "flash-lite" in nome:
        return 0, nome

    if "flash" in nome:
        return 1, nome

    if "pro" in nome:
        return 2, nome

    return 3, nome


def descobrir_modelos(
    client: genai.Client,
) -> tuple[list[str], list[str]]:
    """
    Descobre os modelos liberados para a API key.

    Retorna:
    1. todos os modelos com generateContent;
    2. modelos aparentemente adequados para o processamento de vídeo.
    """

    todos_generate_content: list[str] = []
    candidatos_video: list[str] = []

    print("\n" + "=" * 70)
    print("DESCOBRINDO MODELOS LIBERADOS PARA A API KEY")
    print("=" * 70)

    try:
        for modelo in client.models.list():
            nome_original = getattr(modelo, "name", "")

            if not nome_original:
                continue

            nome = normalizar_nome_modelo(nome_original)
            acoes = obter_acoes_suportadas(modelo)

            if suporta_generate_content(modelo):
                todos_generate_content.append(nome)

                if modelo_parece_adequado_para_video(nome):
                    candidatos_video.append(nome)

                print(
                    f"  [generateContent] {nome}\n"
                    f"      Ações: {', '.join(acoes)}"
                )

    except Exception as exc:
        raise RuntimeError(
            "Não foi possível consultar os modelos disponíveis "
            f"para a API key: {exc}"
        ) from exc

    todos_generate_content = sorted(set(todos_generate_content))

    candidatos_video = sorted(
        set(candidatos_video),
        key=prioridade_modelo,
    )

    print("\nResumo da descoberta:")
    print(
        f"  Modelos com generateContent: "
        f"{len(todos_generate_content)}"
    )
    print(
        f"  Candidatos para análise de vídeo: "
        f"{len(candidatos_video)}"
    )

    if candidatos_video:
        print("\nOrdem de fallback sugerida:")

        for indice, nome in enumerate(candidatos_video, start=1):
            print(f"  {indice}. {nome}")

    else:
        print(
            "\nNenhum modelo adequado para vídeo foi encontrado."
        )

    print("=" * 70 + "\n")

    return todos_generate_content, candidatos_video


# ============================================================
# CLASSIFICAÇÃO DE ERROS
# ============================================================

def extrair_retry_delay(mensagem: str) -> float | None:
    """
    Procura um retryDelay no erro da API.

    Exemplos:
    - 'retryDelay': '53290s'
    - "Please retry in 14h48m10.63s"
    """

    padrao_retry_delay = re.search(
        r"retryDelay['\"]?\s*:\s*['\"]"
        r"(?:(\d+)h)?(?:(\d+)m)?([\d.]+)s",
        mensagem,
        flags=re.IGNORECASE,
    )

    if padrao_retry_delay:
        horas = int(padrao_retry_delay.group(1) or 0)
        minutos = int(padrao_retry_delay.group(2) or 0)
        segundos = float(padrao_retry_delay.group(3) or 0)

        return horas * 3600 + minutos * 60 + segundos

    padrao_retry_in = re.search(
        r"retry in\s+"
        r"(?:(\d+)h)?"
        r"(?:(\d+)m)?"
        r"([\d.]+)s",
        mensagem,
        flags=re.IGNORECASE,
    )

    if padrao_retry_in:
        horas = int(padrao_retry_in.group(1) or 0)
        minutos = int(padrao_retry_in.group(2) or 0)
        segundos = float(padrao_retry_in.group(3) or 0)

        return horas * 3600 + minutos * 60 + segundos

    return None


def classificar_erro(exc: Exception) -> Exception:
    """
    Converte erros do SDK em categorias usadas pelo processamento.
    """

    mensagem = str(exc)
    mensagem_lower = mensagem.lower()

    if (
        "503" in mensagem
        or "unavailable" in mensagem_lower
        or "high demand" in mensagem_lower
    ):
        return ErroTemporario503(mensagem)

    if (
        "429" in mensagem
        or "resource_exhausted" in mensagem_lower
        or "quota exceeded" in mensagem_lower
    ):
        return CotaModeloEsgotada(mensagem)

    sinais_modelo_incompativel = (
        "not supported",
        "unsupported",
        "does not support",
        "invalid mime",
        "invalid argument",
        "not found",
        "404",
    )

    if any(
        sinal in mensagem_lower
        for sinal in sinais_modelo_incompativel
    ):
        return ErroModeloIncompativel(mensagem)

    return ErroNaoRecuperavel(mensagem)


# ============================================================
# CHECKPOINT
# ============================================================

def carregar_checkpoint() -> dict[str, Any]:
    """Carrega o estado das execuções anteriores."""

    if not ARQUIVO_CHECKPOINT.exists():
        return {
            "videos": {},
            "modelos_esgotados": {},
        }

    try:
        with ARQUIVO_CHECKPOINT.open(
            "r",
            encoding="utf-8",
        ) as arquivo:
            dados = json.load(arquivo)

        dados.setdefault("videos", {})
        dados.setdefault("modelos_esgotados", {})

        return dados

    except (json.JSONDecodeError, OSError) as exc:
        print(
            "Aviso: não foi possível carregar o checkpoint: "
            f"{exc}"
        )

        return {
            "videos": {},
            "modelos_esgotados": {},
        }


def salvar_checkpoint(checkpoint: dict[str, Any]) -> None:
    """
    Salva o checkpoint de forma relativamente segura, usando
    arquivo temporário antes da substituição.
    """

    arquivo_temporario = ARQUIVO_CHECKPOINT.with_suffix(".tmp")

    with arquivo_temporario.open(
        "w",
        encoding="utf-8",
    ) as arquivo:
        json.dump(
            checkpoint,
            arquivo,
            ensure_ascii=False,
            indent=2,
        )

    arquivo_temporario.replace(ARQUIVO_CHECKPOINT)


def video_ja_concluido(
    url: str,
    checkpoint: dict[str, Any],
) -> bool:
    """Retorna True somente para vídeos concluídos com sucesso."""

    dados_video = checkpoint["videos"].get(url, {})

    return dados_video.get("status") == "concluido"


def registrar_status_video(
    checkpoint: dict[str, Any],
    url: str,
    status: str,
    modelo: str | None = None,
    erro: str | None = None,
) -> None:
    """Atualiza o status do vídeo no checkpoint."""

    checkpoint["videos"][url] = {
        "status": status,
        "modelo": modelo,
        "erro": erro,
        "atualizado_em": datetime.now().isoformat(
            timespec="seconds"
        ),
    }

    salvar_checkpoint(checkpoint)


# ============================================================
# GERAÇÃO DE CONTEÚDO
# ============================================================

def executar_analise(
    url: str,
    client: genai.Client,
    modelo: str,
) -> str:
    """
    Executa uma única chamada à API.

    A função não faz retry. O retry é controlado externamente
    de acordo com o tipo de erro.
    """

    try:
        response = client.models.generate_content(
            model=modelo,  contents=[
                types.Part.from_uri(
                    file_uri=url,
                    mime_type="video/*",
                ),
                (
                    "Analise completamente este vídeo seguindo "
                    "exatamente a estrutura definida nas "
                    "instruções do sistema."
                ),
            ],
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.2,
            ),
        )

        texto = getattr(response, "text", None)

        if not texto or not texto.strip():
            raise RuntimeError(
                "A API retornou uma resposta vazia."
            )

        return texto.strip()

    except Exception as exc:
        raise classificar_erro(exc) from exc


def analisar_com_modelo(
    url: str,
    client: genai.Client,
    modelo: str,
) -> str:
    """
    Analisa o vídeo com um modelo.

    Faz retry somente para 503, que representa indisponibilidade
    temporária. Erros 429 são devolvidos imediatamente.
    """

    for tentativa in range(1, MAX_TENTATIVAS_503 + 1):
        try:
            print(
                f"    [{modelo}] "
                f"Tentativa {tentativa}/{MAX_TENTATIVAS_503}"
            )

            return executar_analise(
                url=url,
                client=client,
                modelo=modelo,
            )

        except ErroTemporario503 as exc:
            print(
                f"    [{modelo}] 503: serviço com alta demanda."
            )

            if tentativa == MAX_TENTATIVAS_503:
                raise

            espera = min(
                ESPERA_MAXIMA_503,
                ESPERA_BASE_503 * (2 ** (tentativa - 1))
                + random.uniform(0, 10),
            )

            print(
                f"    [{modelo}] Nova tentativa em "
                f"{espera:.1f}s..."
            )

            time.sleep(espera)

        except (
            CotaModeloEsgotada,
            ErroModeloIncompativel,
            ErroNaoRecuperavel,
        ):
            raise

    raise ErroTemporario503(
        f"O modelo {modelo} permaneceu indisponível."
    )

def analisar_com_fallback(
    url: str,
    client: genai.Client,
    modelos: list[str],
    modelos_esgotados: set[str],
    modelos_incompativeis: set[str],
) -> tuple[str, str]:

    ultimo_erro: Exception | None = None

    for modelo in modelos:

        # --------------------------------------------
        # Modelo incompatível
        # --------------------------------------------

        if modelo in modelos_incompativeis:

            print(
                f"  -> {modelo} incompatível. Pulando..."
            )

            continue

        # --------------------------------------------
        # Modelo sem quota
        # --------------------------------------------

        if modelo in modelos_esgotados:

            print(
                f"  -> {modelo} sem quota. Pulando..."
            )

            continue

        print(f"  -> Tentando o modelo: {modelo}")

        try:

            resultado = analisar_com_modelo(
                url=url,
                client=client,
                modelo=modelo,
            )

            return resultado, modelo

        # ==================================================
        # 429
        # ==================================================

        except CotaModeloEsgotada as exc:

            ultimo_erro = exc

            modelos_esgotados.add(modelo)

            espera_sugerida = extrair_retry_delay(
                str(exc)
            )

            print(
                f"  -> Cota do modelo {modelo} esgotada."
            )

            if espera_sugerida is not None:

                horas = espera_sugerida / 3600

                print(
                    "     API sugeriu nova tentativa em "
                    f"aproximadamente {horas:.2f} horas."
                )

            print(
                "     Modelo removido desta execução."
            )

        # ==================================================
        # MODELO INCOMPATÍVEL
        # ==================================================

        except ErroModeloIncompativel as exc:

            ultimo_erro = exc

            modelos_incompativeis.add(modelo)

            print(
                f"  -> {modelo} não é compatível com "
                "análise de vídeo via URL."
            )

            print(
                "     Modelo removido permanentemente "
                "da lista desta execução."
            )

        # ==================================================
        # 503
        # ==================================================

        except ErroTemporario503 as exc:

            ultimo_erro = exc

            print(
                f"  -> {modelo} permaneceu indisponível "
                "após os retries."
            )

            print(
                "     Mantendo modelo na lista e tentando "
                "o próximo..."
            )

        # ==================================================
        # OUTROS
        # ==================================================

        except ErroNaoRecuperavel as exc:

            ultimo_erro = exc

            print(
                f"  -> Erro não recuperável em "
                f"{modelo}: {exc}"
            )

    if ultimo_erro:

        raise RuntimeError(
            "Nenhum modelo conseguiu analisar o vídeo. "
            f"Último erro: {ultimo_erro}"
        )

    raise RuntimeError(
        "Nenhum modelo disponível."
    )


# ============================================================
# PERSISTÊNCIA DOS RESULTADOS
# ============================================================

def inicializar_arquivo_saida() -> None:
    """Cria o Markdown caso ainda não exista."""

    if not ARQUIVO_SAIDA.exists():
        ARQUIVO_SAIDA.write_text(
            "# Análise de Vídeos do YouTube\n\n",
            encoding="utf-8",
        )


def gerar_slug(texto: str, tamanho_max: int = 60) -> str:
    """Converte o título do vídeo em slug seguro para nome de arquivo."""
    normalizado = unicodedata.normalize("NFKD", texto)
    sem_acentos = "".join(c for c in normalizado if not unicodedata.combining(c))
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", sem_acentos.lower()).strip("-")
    if len(slug) > tamanho_max:
        slug = slug[:tamanho_max].rstrip("-")
    return slug or "video-sem-titulo"


def salvar_resultado(
    indice: int,
    url: str,
    modelo: str,
    titulo: str,
    data_publicacao: str,
    resultado: str,
) -> None:

    with ARQUIVO_SAIDA.open(
        "a",
        encoding="utf-8",
    ) as arquivo:

        arquivo.write(
            f"## Vídeo {indice}: {titulo}\n\n"
            f"**URL:** {url}\n\n"
            f"**Título:** {titulo}\n\n"
            f"**Data de publicação:** "
            f"{data_publicacao}\n\n"
            f"**Modelo utilizado:** `{modelo}`\n\n"
            f"**Status:** concluído\n\n"
            f"{resultado}\n\n"
            "---\n\n"
        )

    # Salva também um arquivo individual seguindo o padrão XX-slug-do-video.md
    slug = gerar_slug(titulo)
    arquivo_individual = ARQUIVO_SAIDA.parent / f"{indice:02d}-{slug}.md"
    conteudo_individual = (
        f"# {titulo}\n\n"
        f"- **URL:** {url}\n"
        f"- **Data de publicação:** {data_publicacao}\n"
        f"- **Modelo utilizado:** `{modelo}`\n\n"
        f"{resultado}\n"
    )
    arquivo_individual.write_text(conteudo_individual, encoding="utf-8")

def salvar_erro(
    indice: int,
    url: str,
    erro: Exception,
) -> None:
    """Registra no Markdown que o vídeo ficou pendente."""

    with ARQUIVO_SAIDA.open(
        "a",
        encoding="utf-8",
    ) as arquivo:
        arquivo.write(
            f"## Vídeo {indice}\n\n"
            f"**URL:** {url}\n\n"
            f"**Status:** pendente por erro\n\n"
            f"**Erro:** {erro}\n\n"
            "---\n\n"
        )


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================

def carregar_api_key():
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        return api_key

    arquivo_env = Path(__file__).with_name(".env")
    if arquivo_env.exists():
        for linha in arquivo_env.read_text(encoding="utf-8").splitlines():
            linha = linha.strip()
            if not linha or linha.startswith("#") or "=" not in linha:
                continue
            nome, valor = linha.split("=", 1)
            if nome.strip() == "GEMINI_API_KEY":
                api_key = valor.strip().strip("\"").strip("'")
                if api_key:
                    return api_key

    return None


def main() -> None:
    api_key = carregar_api_key()

    if not api_key:
        raise RuntimeError(
            "Configure GEMINI_API_KEY no ambiente ou no arquivo local .env."
        )

    client = genai.Client(api_key=api_key)

    _, modelos_candidatos = descobrir_modelos(client)

    if SOMENTE_LISTAR_MODELOS:
        print(
            "SOMENTE_LISTAR_MODELOS=True. "
            "Encerrando após a descoberta."
        )
        return

    if not modelos_candidatos:
        raise RuntimeError(
            "Nenhum modelo com generateContent e perfil adequado "
            "para vídeo foi localizado para essa API key."
        )

    if not USAR_FALLBACK_AUTOMATICO:
        modelos_candidatos = modelos_candidatos[:1]

    checkpoint = carregar_checkpoint()
    inicializar_arquivo_saida()

    # A marcação de modelo esgotado vale somente para a execução
    # atual, pois a cota pode ter sido restaurada desde a última
    # execução do programa.
    modelos_esgotados: set[str] = set()
    modelos_incompativeis: set[str] = set()

    total = len(URLS_VIDEOS)
    concluidos = 0
    pendentes = 0

    print("\n" + "=" * 70)
    print(f"INICIANDO PROCESSAMENTO DE {total} VÍDEOS")
    print("=" * 70)

    for indice, url in enumerate(URLS_VIDEOS, start=1):
        print(f"\n[{indice}/{total}] {url}")

        status_existente = obter_status_video_no_markdown(url)

        if status_existente:

            print(
                f"  -> Link encontrado no arquivo. "
                f"Status: {status_existente}"
            )

            if status_existente.lower() == "concluído":
                print(
                    "  -> Vídeo já concluído. Pulando..."
                )

                concluidos += 1
                continue

            print(
                "  -> Vídeo existe, mas não está concluído. "
                "Tentando novamente..."
            )

        modelos_disponiveis = [
            modelo
            for modelo in modelos_candidatos
            if modelo not in modelos_esgotados
            and modelo not in modelos_incompativeis
        ]

        if not modelos_disponiveis:
            print(
                "\nTodos os modelos candidatos atingiram a cota "
                "ou foram desabilitados nesta execução."
            )
            print(
                "Os resultados já concluídos foram preservados."
            )
            print(
                "Execute novamente após a renovação das cotas "
                "ou habilite faturamento no projeto."
            )
            break

        registrar_status_video(
            checkpoint=checkpoint,
            url=url,
            status="processando",
        )

        try:
            resultado, modelo_utilizado = analisar_com_fallback(
                url=url,
                client=client,
                modelos=modelos_candidatos,
                modelos_esgotados=modelos_esgotados,
                modelos_incompativeis=modelos_incompativeis,
            )
            
            titulo, data_publicacao, analise = (
                extrair_metadados_resultado(resultado)
            )

            salvar_resultado(
                indice=indice,
                url=url,
                modelo=modelo_utilizado,
                titulo=titulo,
                data_publicacao=data_publicacao,
                resultado=analise,
            )

            registrar_status_video(
                checkpoint=checkpoint,
                url=url,
                status="concluido",
                modelo=modelo_utilizado,
            )

            concluidos += 1

            print(
                f"  -> Concluído com sucesso usando "
                f"{modelo_utilizado}."
            )

        except Exception as exc:
            pendentes += 1

            print(f"  -> Falha para todos os modelos: {exc}")

            salvar_erro(
                indice=indice,
                url=url,
                erro=exc,
            )

            registrar_status_video(
                checkpoint=checkpoint,
                url=url,
                status="pendente",
                erro=str(exc),
            )

        if indice < total:
            espera = random.uniform(*ESPERA_ENTRE_VIDEOS)

            print(
                f"  -> Aguardando {espera:.1f}s antes do "
                "próximo vídeo..."
            )

            time.sleep(espera)

    print("\n" + "=" * 70)
    print("PROCESSAMENTO FINALIZADO")
    print("=" * 70)
    print(f"Concluídos ou já existentes: {concluidos}")
    print(f"Pendentes nesta execução: {pendentes}")
    print(f"Modelos esgotados: {len(modelos_esgotados)}")

    if modelos_esgotados:
        for modelo in sorted(modelos_esgotados):
            print(f"  - {modelo}")

    print(f"Resultado: {ARQUIVO_SAIDA.resolve()}")
    print(f"Checkpoint: {ARQUIVO_CHECKPOINT.resolve()}")


if __name__ == "__main__":
    main()

