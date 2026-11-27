/**
 * Cruza dados de Raw_Maps e Raw_Instagram, aplica a régua de corte
 * e popula a aba Leads_Qualificados com link direto de WhatsApp.
 */
function processarLeadsSaloes() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheetMaps = ss.getSheetByName("Raw_Maps");
  const sheetIg = ss.getSheetByName("Raw_Instagram");
  const sheetOut = ss.getSheetByName("Leads_Qualificados");

  if (!sheetMaps || !sheetIg || !sheetOut) {
    SpreadsheetApp.getUi().alert("Certifique-se de que as abas 'Raw_Maps', 'Raw_Instagram' e 'Leads_Qualificados' existem.");
    return;
  }

  // Lê dados (Assume linha 1 como cabeçalho)
  const dadosMaps = sheetMaps.getDataRange().getValues();
  const dadosIg = sheetIg.getDataRange().getValues();

  // Mapeia perfis do Instagram pelo username limpo (chave em minúsculo sem @)
  // Ajuste os índices das colunas conforme o CSV exportado pelo Apify:
  // Ex: [0]: username, [1]: followersCount, [2]: latestPosts (datas separadas por vírgula ou JSON), [3]: externalUrl
  const mapaIg = {};
  for (let i = 1; i < dadosIg.length; i++) {
    const row = dadosIg[i];
    const username = limparUsername(row[0]);
    if (!username) continue;

    const seguidores = Number(row[1]) || 0;
    const datasPosts = extrairDatasPosts(row[2]); // Array de objetos Date
    const analiseFreq = validarFrequenciaPosts(datasPosts);

    mapaIg[username] = {
      seguidores: seguidores,
      diasUltimoPost: analiseFreq.diasUltimoPost,
      postsUltimos30Dias: analiseFreq.posts30d,
      aprovadoFrequencia: analiseFreq.aprovado,
      bioLink: row[3] || ""
    };
  }

  // Prepara cabeçalho da aba final
  const cabecalho = [
    "Score", "Nome do Salão", "Cidade", "Telefone Limpo", 
    "Instagram (@)", "Seguidores", "Último Post (dias)", "Posts (30d)", 
    "Avaliações Google", "Nota Google", "Status Prospecção", "Link WhatsApp Pronto"
  ];
  
  const resultados = [cabecalho];
  const jaProcessados = new Set();

  // Ajuste os índices conforme o CSV do Omkar Cloud:
  // Ex: [0]: name, [1]: phone, [2]: address/city, [3]: reviews, [4]: rating, [5]: instagram_url, [6]: facebook_url
  for (let j = 1; j < dadosMaps.length; j++) {
    const m = dadosMaps[j];
    const nomeSalao = (m[0] || "").toString().trim();
    const telefoneRaw = (m[1] || "").toString();
    const endereco = (m[2] || "").toString();
    const avaliacoes = Number(m[3]) || 0;
    const nota = Number(m[4]) || 0;
    const igUrl = (m[5] || "").toString();

    const username = extrairUserDeUrl(igUrl);
    if (!username || jaProcessados.has(username)) continue;
    jaProcessados.add(username);

    const igInfo = mapaIg[username];
    if (!igInfo) continue; // Não auditado no Apify ainda

    // RÉGUA DE CORTE DEFINIDA:
    // 1. Mais de 2.000 seguidores
    // 2. Último post < 15 dias OU >= 4 posts nos últimos 30 dias
    const passaSeguidores = igInfo.seguidores > 2000;
    const passaFrequencia = igInfo.aprovadoFrequencia;

    if (!passaSeguidores || !passaFrequencia) continue;

    const telefoneLimpo = formatarTelefoneBR(telefoneRaw);
    const cidade = extrairCidade(endereco);
    const score = calcularLeadScore(igInfo.seguidores, avaliacoes, igInfo.posts30d);
    const linkWhats = telefoneLimpo ? gerarLinkWhatsApp(telefoneLimpo, nomeSalao, cidade) : "Sem Telefone";

    resultados.push([
      score,
      nomeSalao,
      cidade,
      telefoneLimpo,
      "@" + username,
      igInfo.seguidores,
      igInfo.diasUltimoPost,
      igInfo.postsUltimos30Dias,
      avaliacoes,
      nota,
      "Não Contatado",
      linkWhats
    ]);
  }

  // Ordena pelo maior Score (mantendo cabeçalho no topo)
  const corpoOrdenado = resultados.slice(1).sort((a, b) => b[0] - a[0]);
  const tabelaFinal = [cabecalho, ...corpoOrdenado];

  sheetOut.clearContents();
  sheetOut.getRange(1, 1, tabelaFinal.length, cabecalho.length).setValues(tabelaFinal);
  SpreadsheetApp.getUi().alert(`Processamento concluído! ${corpoOrdenado.length} salões qualificados.`);
}

// --- FUNÇÕES AUXILIARES ---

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
  
  const aprovado = (diasUltimoPost < 15) || (posts30d >= 4);
  return { diasUltimoPost, posts30d, aprovado };
}

function extrairDatasPosts(campoDatas) {
  if (!campoDatas) return [];
  // Suporta lista separada por vírgula ou ponto-e-vírgula exportada do Apify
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

function extrairCidade(endereco) {
  const cidadesAlvo = ["Jundiaí", "Itupeva", "Louveira", "Várzea Paulista", "Campo Limpo Paulista", "Itatiba"];
  for (const c of cidadesAlvo) {
    if (endereco.toLowerCase().includes(c.toLowerCase())) return c;
  }
  return "Região de Jundiaí";
}

function calcularLeadScore(seguidores, avaliacoes, posts30d) {
  let pts = 0;
  if (seguidores >= 10000) pts += 40;
  else if (seguidores >= 5000) pts += 25;
  else pts += 15;

  if (avaliacoes >= 150) pts += 40;
  else if (avaliacoes >= 50) pts += 25;
  else pts += 10;

  if (posts30d >= 8) pts += 20;
  else if (posts30d >= 4) pts += 10;

  return pts;
}

function gerarLinkWhatsApp(telefone, nomeSalao, cidade) {
  const msg = `Olá, pessoal da ${nomeSalao}, tudo bem? Meu nome é Lucas.\n\n` +
    `Acompanho o trabalho de vocês aqui em ${cidade} e gosto muito da estrutura do espaço.\n\n` +
    `Eu sou gestor de tráfego especializado exclusivamente em salões de festas e buffets infantis. Atendo um cliente nesse exato formato desde 2019, gerando pedidos de orçamento diários pelo WhatsApp através de campanhas no Instagram e Facebook.\n\n` +
    `Posso gravar um vídeo rápido de 3 minutos mostrando a lógica exata que aplicamos para lotar a agenda de festas, sem compromisso nenhum?`;
  
  return `https://api.whatsapp.com/send?phone=${telefone}&text=${encodeURIComponent(msg)}`;
}