import argparse
from src import Gmaps

# --- Configuração das buscas ---
cidades = [
    "Jundiaí SP",
    "Itupeva SP",
    "Louveira SP",
    "Várzea Paulista SP",
    "Campo Limpo Paulista SP",
    "Itatiba SP",
]

termos_base = [
    "Buffet infantil",
    "Salão de festas",
    "Espaço para festas e eventos",
]

# Gera todas as combinações de busca (18 queries no total)
queries = [f"{termo} em {cidade}" for cidade in cidades for termo in termos_base]

# --- Modo de execução ---
# Use --teste para validar com apenas 3 queries antes de rodar tudo
parser = argparse.ArgumentParser(description="Extração de salões no Google Maps")
parser.add_argument(
    "--teste",
    action="store_true",
    help="Roda apenas 3 queries para validar o ambiente antes da extração completa",
)
args = parser.parse_args()

if args.teste:
    queries = queries[:3]
    print(f"⚠️  MODO TESTE: apenas {len(queries)} queries serão executadas.")

if __name__ == "__main__":
    print(f"Iniciando extração de {len(queries)} buscas regionais...")

    # Referência: https://github.com/omkarcloud/google-maps-scraper
    # Este script deve ser executado de DENTRO da pasta do repositório clonado.
    # Exemplo de uso no Codespaces:
    #   git clone https://github.com/omkarcloud/google-maps-scraper
    #   cd google-maps-scraper
    #   python -m pip install -r requirements.txt
    #   cp <este_arquivo> main.py
    #   python main.py --teste          # valida com 3 queries
    #   python main.py                  # extração completa (18 queries, ~30-60 min)
    #
    # O resultado é salvo automaticamente em output/all_places.csv
    Gmaps.places(
        queries,
        scrape_social_media_links=True,  # Entra no site/Linktree para puxar Instagram e Facebook
        lang="pt",
        max=100,                          # Limite por busca (cobre 100% de cada cidade)
    )

    print("Extração concluída! Verifique a pasta 'output/' para baixar o CSV.")