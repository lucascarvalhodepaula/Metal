# Configuração Completa de Business Portfolio, Conta de Anúncios e Meta Pixel

- **Fonte / Canal:** YouTube — Como configurar o Meta Pixel, Business Portfolio e Gerenciador de Anúncios ([Assistir](https://www.youtube.com/watch?v=RQMFK1kpviU))
- **Pilar:** Infraestrutura Meta / Rastreamento
- **Aplicabilidade Direta:** Guia técnico de hierarquia de ativos no Meta (Portfolio → Conta de Anúncios → Pixel/Eventos) para salões de festas que já possuam site ou página de orçamento, mantendo separação limpa de ativos e rastreamento validado.

## 1. Resumo Executivo
- **Hierarquia obrigatória em 4 camadas (White-Hat):** Perfil Pessoal (apenas acesso) → Página Comercial → Business Portfolio (propriedade dos ativos) → Conta de Anúncios (execução e pagamento).
- **Organização por Grupo de Ativos (Business Asset Group):** Agrupar Página, Instagram, Conta de Anúncios e Pixel facilita conceder permissões padronizadas sem esquecer nenhum ativo desconectado.
- **Rastreamento via Events Manager e Conversões Personalizadas:** Quando houver página web/formulário de orçamento, o Pixel instalado no cabeçalho (`<head>`) associado a URLs de página de obrigado permite otimizar campanhas para eventos reais (`Lead`) em vez de cliques vazios.
- **Validação prática antes de investir verba:** Usar extensões de diagnóstico (como Meta Pixel Helper) evita gastar orçamento em páginas cujo evento de conversão não está disparando.

## 2. Regras de Decisão ("Se acontecer X → Faça Y")
| Cenário / Sintoma | Ação Recomendada | Limite / Métrica de Referência |
| :--- | :--- | :--- |
| Salão não possui site nem landing page | Rodar campanha direta para WhatsApp Business e **não** perder tempo construindo funil web | Regra enxuta: foco em WhatsApp |
| Salão já tem site próprio ou página de orçamento com formulário | Instalar o código base do Meta Pixel no `<head>` e criar Conversão Personalizada na URL da página de obrigado | Evento `PageView` + `Lead` ativos |
| Pixel criado, mas não aparece disponível na campanha | Vincular o Pixel à Conta de Anúncios dentro das Configurações do Negócio (Ativos Conectados) | 100% dos ativos conectados |
| Dúvida se o evento de conversão está registrando certo | Testar fluxo completo com a extensão Meta Pixel Helper e na aba "Testar eventos" do Events Manager | Disparo único (sem duplicidade) |

## 3. Checklists e Scripts Extraídos
- [ ] Estruturar o Business Portfolio do salão com dados reais, e-mail verificado, 2FA ativo e ativos organizados (Página + Instagram + Conta de Anúncios).
- [ ] Criar a Conta de Anúncios conferindo **Fuso Horário (`America/Sao_Paulo`)** e **Moeda (`BRL`)** antes da primeira campanha (esses campos não podem ser alterados depois).
- [ ] *Apenas se o salão usar site/landing page:* Gerar o Meta Pixel no Events Manager, colar o código base no cabeçalho (`<head>`) de todas as páginas e associar o Pixel à Conta de Anúncios.
- [ ] *Apenas se houver página de confirmação:* Configurar Conversão Personalizada apontando para a URL exata da página de obrigado (evento `Lead`) e validar o disparo via Meta Pixel Helper.

## 4. Pontos de atenção e O que IGNORAR deste vídeo (Filtro de Escopo)
- *Ignorar a montagem de funis completos no `systeme.io` e o foco em moeda Rupia Indiana (`INR`) mostrados no vídeo. Nossa operação enxuta (10h/semana) não cria nem mantém funis web complexos para salões com verba de R$ 700–1.000/mês — WhatsApp direto converte mais rápido.*
- *Ignorar eventos de e-commerce (`Purchase` com checkout online) se o fechamento do salão de festas acontece presencialmente (visita ao espaço) ou por contrato no WhatsApp.*

## 5. Observação Importante
- O vídeo cobre um tutorial longo (53 min) voltado para infoprodutos/funis web; na agência, aproveitamos rigorosamente a arquitetura white-hat de Business Portfolio + Conta de Anúncios + validação técnica de Pixel quando aplicável ao cliente local.
