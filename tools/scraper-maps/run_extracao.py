from google_maps_scraper import scrape_places

cidades = [
    "Jundiaí SP",
    "Itupeva SP",
    "Louveira SP",
    "Várzea Paulista SP",
    "Campo Limpo Paulista SP",
    "Itatiba SP"
]

termos_base = [
    "Buffet infantil",
    "Salão de festas",
    "Espaço para festas e eventos"
]

# Gera todas as combinações de busca (18 queries no total)
queries = [f"{termo} em {cidade}" for cidade in cidades for termo in termos_base]

if __name__ == "__main__":
    print(f"Iniciando extração de {len(queries)} buscas regionais...")
    
    scrape_places(
        queries=queries,
        scrape_social_media_links=True,  # Entra no site/Linktree para puxar Instagram e Facebook
        lang="pt",
        max_results=100                  # Limite por busca (cobre 100% de cada cidade)
    )
    print("Extração concluída! Verifique a pasta 'output' para baixar o CSV.")