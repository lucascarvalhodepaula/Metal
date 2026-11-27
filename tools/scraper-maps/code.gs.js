/**
 * Esteira de Qualificação de Leads — Salões de Festas Infantis
 * 
 * Fluxo:
 *   Raw_Maps       ← raw_maps_limpo.csv (gerado pelo script PowerShell local)
 *   Raw_Instagram  ← CSV exportado pelo Apify Instagram Profile Scraper
 *   Leads_Qualificados ← gerado por este script (duas camadas)
 * 
 * CAMADA 1 (Lead Verificado): Cruzou Maps + Instagram, passou régua completa
 * CAMADA 2 (Verificar Instagram): Sem Instagram no Maps, mas tem boas avaliações
 * 
 * Colunas esperadas em Raw_Maps (raw_maps_limpo.csv):
 *   [0] nome | [1] telefone | [2] cidade | [3] avaliacoes | [4] nota | [5] website | [6] instagram_url
 * 
 * Colunas esperadas em Raw_Instagram (Apify export):
 *   [0] username | [1] followersCount | [2] latestPosts | [3] externalUrl
 *   ATENÇÃO: se a ordem do Apify for diferente, ajuste os índices IGC_* abaixo.
 */

// --- ÍNDICES DE COLUNAS DO APIFY INSTAGRAM (ajuste se necessário) ---
const IGC_USERNAME     = 0;
const IGC_SEGUIDORES   = 1;
const IGC_LATEST_POSTS = 2;
const IGC_EXTERNAL_URL = 3;

// --- RÉGUA DE CORTE ---
const CORTE_SEGUIDORES  = 2000;  // mínimo de seguidores
const CORTE_DIAS_POST   = 15;    // último post há menos de X dias
const CORTE_POSTS_30D   = 4;     // OU X posts nos últimos 30 dias
const CORTE_AVALIACOES  = 50;    // mínimo de avaliações Google para Camada 2

function processarLeadsSaloes() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheetMaps = ss.getSheetByName("Raw_Maps");
  const sheetIg   = ss.getSheetByName("Raw_Instagram");
  const sheetOut  = ss.getSheetByName("Leads_Qualificados");

  if (!sheetMaps || !sheetOut) {
    SpreadsheetApp.getUi().alert("Certifique-se de que as abas 'Raw_Maps' e 'Leads_Qualificados' existem.");
    return;
  }

  const dadosMaps = sheetMaps.getDataRange().getValues();

  // Mapa do Instagram (pode estar vazio se aba não existir ainda)
  const mapaIg = {};
  if (sheetIg) {
    const dadosIg = sheetIg.getDataRange().getValues();
    for (let i = 1; i < dadosIg.length; i++) {
      const row = dadosIg[i];
      const username = limparUsername(row[IGC_USERNAME]);
      if (!username) continue;

      const seguidores  = Number(row[IGC_SEGUIDORES]) || 0;
      const datasPosts  = extrairDatasPosts(row[IGC_LATEST_POSTS]);
      const analiseFreq = validarFrequenciaPosts(datasPosts);

      mapaIg[username] = {
        seguidores:       seguidores,
        diasUltimoPost:   analiseFreq.diasUltimoPost,
        posts30d:         analiseFreq.posts30d,
        aprovadoFrequencia: analiseFreq.aprovado,
        bioLink:          row[IGC_EXTERNAL_URL] || ""
      };
    }
  }

  // --- Cabeçalho da aba de saída ---
  const cabecalho = [
    "Score", "Tipo", "Nome do Salão", "Cidade", "Telefone Limpo",
    "Instagram (@)", "Seguidores", "Último Post (dias)", "Posts (30d)",
    "Avaliações Google", "Nota Google", "Status Prospecção", "Link WhatsApp Pronto"
  ];

  const leadsVerificados = [];
  const leadsParaVerificar = [];
  const jaProcessados = new Set();

  for (let j = 1; j < dadosMaps.length; j++) {
    const m = dadosMaps[j];
    const nomeSalao    = (m[0] || "").toString().trim();
    const telefoneRaw  = (m[1] || "").toString();
    const cidade       = (m[2] || "").toString().trim() || "Região de Jundiaí";
    const avaliacoes   = Number(m[3]) || 0;
    const nota         = Number(m[4]) || 0;
    const igUrlRaw     = (m[6] || "").toString(); // coluna instagram_url

    if (!nomeSalao) continue;

    const telefoneLimpo = formatarTelefoneBR(telefoneRaw);
    const username      = extrairUserDeUrl(igUrlRaw);

    // --- CAMADA 1: tem Instagram e passou no cruzamento ---
    if (username && !jaProcessados.has(username)) {
      jaProcessados.add(username);
      const igInfo = mapaIg[username];

      if (igInfo) {
        const passaSeguidores  = igInfo.seguidores > CORTE_SEGUIDORES;
        const passaFrequencia  = igInfo.aprovadoFrequencia;

        if (passaSeguidores && passaFrequencia) {
          const score     = calcularLeadScore(igInfo.seguidores, avaliacoes, igInfo.posts30d);
          const linkWhats = telefoneLimpo ? gerarLinkWhatsApp(telefoneLimpo, nomeSalao, cidade) : "Sem Telefone";

          leadsVerificados.push([
            score, "✅ Lead Verificado", nomeSalao, cidade, telefoneLimpo,
            "@" + username, igInfo.seguidores, igInfo.diasUltimoPost, igInfo.posts30d,
            avaliacoes, nota, "Não Contatado", linkWhats
          ]);
          continue; // não entra na Camada 2
        }
      }
    }

    // --- CAMADA 2: sem Instagram confirmado, mas boas avaliações ---
    if (avaliacoes >= CORTE_AVALIACOES && telefoneLimpo) {
      const scoreBase = calcularLeadScore(0, avaliacoes, 0);
      const linkWhats = gerarLinkWhatsApp(telefoneLimpo, nomeSalao, cidade);
      const igDisplay = username ? "@" + username : "(verificar)";

      leadsParaVerificar.push([
        scoreBase, "🔍 Verificar Instagram", nomeSalao, cidade, telefoneLimpo,
        igDisplay, "(?)","(?)", "(?)",
        avaliacoes, nota, "Não Contatado", linkWhats
      ]);
    }
  }

  // Ordena cada camada pelo Score
  leadsVerificados.sort((a, b) => b[0] - a[0]);
  leadsParaVerificar.sort((a, b) => b[0] - a[0]);

  const tabelaFinal = [cabecalho, ...leadsVerificados, ...leadsParaVerificar];

  sheetOut.clearContents();
  sheetOut.getRange(1, 1, tabelaFinal.length, cabecalho.length).setValues(tabelaFinal);

  // Cor de fundo para diferenciar as camadas visualmente
  if (leadsVerificados.length > 0) {
    sheetOut.getRange(2, 1, leadsVerificados.length, cabecalho.length)
      .setBackground("#d9ead3"); // verde claro
  }
  if (leadsParaVerificar.length > 0) {
    const startRow = 2 + leadsVerificados.length;
    sheetOut.getRange(startRow, 1, leadsParaVerificar.length, cabecalho.length)
      .setBackground("#fff2cc"); // amarelo claro
  }

  SpreadsheetApp.getUi().alert(
    `Processamento concluído!\n\n` +
    `✅ Leads Verificados (filtro completo): ${leadsVerificados.length}\n` +
    `🔍 Para Verificar Instagram: ${leadsParaVerificar.length}`
  );
}

// ============================================================
// FUNÇÕES AUXILIARES
// ============================================================

function validarFrequenciaPosts(datas) {
  if (!datas || datas.length === 0) {
    return { diasUltimoPost: 999, posts30d: 0, aprovado: false };
  }
  const hoje = new Date();
  const msPorDia = 1000 * 60 * 60 * 24;

  // Ordena da mais recente para a mais antiga
  datas.sort((a, b) => b - a);

  const diasUltimoPost = Math.floor((hoje - datas[0]) / msPorDia);
  const posts30d = datas.filter(d => ((hoje - d) / msPorDia) <= 30).length;

  const aprovado = (diasUltimoPost < CORTE_DIAS_POST) || (posts30d >= CORTE_POSTS_30D);
  return { diasUltimoPost, posts30d, aprovado };
}

function extrairDatasPosts(campoDatas) {
  if (!campoDatas) return [];
  // Suporta lista separada por vírgula ou ponto-e-vírgula exportada pelo Apify
  return campoDatas.toString().split(/[,;]+/)
    .map(s => new Date(s.trim()))
    .filter(d => !isNaN(d.getTime()));
}

function limparUsername(val) {
  if (!val) return "";
  return val.toString().toLowerCase().replace(/^@/, "").trim();
}

function extrairUserDeUrl(url) {
  if (!url) return "";
  const match = url.match(/instagram\.com\/([a-zA-Z0-9._]+)/i);
  if (match && match[1] && !["p", "reel", "explore", "stories"].includes(match[1].toLowerCase())) {
    return match[1].toLowerCase();
  }
  return limparUsername(url);
}

function formatarTelefoneBR(tel) {
  let nums = tel.replace(/\D/g, "");
  if (!nums) return "";
  if (nums.startsWith("55") && (nums.length === 12 || nums.length === 13)) return nums;
  if (nums.length === 10 || nums.length === 11) return "55" + nums;
  return nums;
}

function calcularLeadScore(seguidores, avaliacoes, posts30d) {
  let pts = 0;

  // Seguidores
  if (seguidores >= 10000) pts += 40;
  else if (seguidores >= 5000) pts += 25;
  else if (seguidores > 0)    pts += 15;

  // Avaliações Google
  if (avaliacoes >= 150) pts += 40;
  else if (avaliacoes >= 50) pts += 25;
  else pts += 10;

  // Frequência de posts
  if (posts30d >= 8)      pts += 20;
  else if (posts30d >= 4) pts += 10;

  return pts;
}

function gerarLinkWhatsApp(telefone, nomeSalao, cidade) {
  const msg =
    `Olá, pessoal da ${nomeSalao}, tudo bem? Meu nome é Lucas.\n\n` +
    `Acompanho o trabalho de vocês aqui em ${cidade} e gosto muito da estrutura do espaço.\n\n` +
    `Eu sou gestor de tráfego especializado exclusivamente em salões de festas e buffets infantis. ` +
    `Atendo um cliente nesse exato formato desde 2019, gerando pedidos de orçamento diários pelo WhatsApp ` +
    `através de campanhas no Instagram e Facebook.\n\n` +
    `Posso gravar um vídeo rápido de 3 minutos mostrando a lógica exata que aplicamos para lotar a agenda de festas, sem compromisso nenhum?`;

  return `https://api.whatsapp.com/send?phone=${telefone}&text=${encodeURIComponent(msg)}`;
}
