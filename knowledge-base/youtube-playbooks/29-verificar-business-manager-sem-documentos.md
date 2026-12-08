# Verificação de Business Manager na Meta: Mecânica da Central de Segurança e Postura White-Hat

- **Fonte / Canal:** YouTube — How To Verify Meta Business Manager Without Documents ([Assistir](https://www.youtube.com/watch?v=bMCSwql04Ug))
- **Pilar:** Infraestrutura Meta / Compliance White-Hat
- **Aplicabilidade Direta:** Entendimento técnico de como funciona a etapa de verificação de empresa na Central de Segurança (*Security Centre*) do Meta Business Manager — e definição de protocolo **100% white-hat** usando documentos reais do salão de festas (CNPJ ativo), rejeitando integralmente os atalhos black-hat mostrados no vídeo.

## 1. Resumo Executivo
- **O que o fluxo de verificação da Meta realmente exige:** Na Central de Segurança do Business Manager, a Meta valida a existência jurídica da empresa cruzando dados cadastrados no painel com dois comprovantes oficiais (registro empresarial + conta de consumo/endereço) e confirmação via código OTP por e-mail e telefone/SMS.
- **Critério técnico determinante (consistência exata):** A maioria das reprovações ocorre quando razão social, endereço completo ou telefone digitados nas "Informações da empresa" divergem (mesmo por abreviações ou pontuação) dos documentos enviados em PDF.
- **Postura White-Hat obrigatória para a agência:** Como nossa prospecção filtra apenas salões formalizados (não-MEI, faturamento > R$ 15 mil/mês), **todo cliente elegível já possui CNPJ e comprovantes reais**, dispensando qualquer gambiarra que arrisque o patrimônio digital do negócio.

## 2. Regras de Decisão ("Se acontecer X → Faça Y")
| Cenário / Sintoma | Ação Recomendada | Limite / Métrica de Referência |
| :--- | :--- | :--- |
| BM do salão exige verificação na Central de Segurança (ex.: para API oficial do WhatsApp ou aumento de limites) | Solicitar ao dono do salão o **Cartão CNPJ** + **conta de água/luz/telefone ou extrato bancário PJ** em PDF e preencher o formulário idêntico ao documento | 100% dados reais do CNPJ do salão |
| Verificação do BM foi reprovada pela Meta | Conferir letra por letra se Razão Social, CEP, número e complemento no BM estão idênticos ao Cartão CNPJ e ao comprovante de endereço em PDF | Divergência zero de grafia |
| Cliente sugere ou pergunta sobre verificar BM com documentos editados ou dados de terceiros | **Recusar imediatamente:** explicar que fraude documental gera banimento definitivo do BM, perda do histórico de anúncios e bloqueio do CNPJ/WhatsApp na Meta | Tolerância zero para black-hat |
| Salão ainda não precisa de verificação formal para rodar anúncios locais | Manter Portfólio configurado com 2FA, e-mail comercial verificado e pagamento em dia; só acionar verificação documental se a Meta solicitar | Evitar burocracia desnecessária |

## 3. Checklists e Scripts Extraídos
- [ ] **Checklist White-Hat de Pré-Verificação (apenas quando solicitado pela Meta):** Confirmar que o campo "Nome jurídico" e "Endereço" nas Configurações do Negócio estão exatamente iguais aos do **Cartão CNPJ** da Receita Federal.
- [ ] **Documentação legítima em PDF:** Coletar com o cliente (1) Cartão CNPJ ou Contrato Social/Requerimento de Empresário e (2) conta de consumo recente (energia, água, internet fixa ou telefone comercial) no mesmo endereço e CNPJ.
- [ ] **Canais reais para OTP:** Garantir acesso ao e-mail corporativo (ou domínio próprio do salão) e ao telefone/WhatsApp Business cadastrado no CNPJ para receber os códigos de confirmação (OTP) por e-mail ou chamada/SMS.
- [ ] **Acompanhamento:** Submeter os PDFs originais sem adulteração e acompanhar o status na Central de Segurança ("Em análise" → "Verificado").

## 4. Pontos de atenção e O que IGNORAR deste vídeo (Filtro de Escopo)
- **IGNORAR E PROIBIR INTEGRALMENTE (Risco Crítico / Black-Hat):**
  - *Nunca consultar registros estrangeiros (como Companies House do Reino Unido) para usar dados de empresas de terceiros.*
  - *Nunca utilizar e-mails temporários (`TempMailo`), números descartáveis (`Quackr`) ou edição/falsificação de documentos no Word/iLovePDF (Certificado de Incorporação ou Utility Bill falso).*
  - *Essas práticas violam os Termos de Serviço da Meta, configuram falsidade ideológica/fraude de plataforma e resultam em banimento permanente de Business Manager, contas de anúncios e páginas do cliente.*
- *Para nossa operação enxuta (10h/semana) com salões locais formalizados, a infraestrutura white-hat (dados reais do salão + 2FA + cartão do cliente) é mais rápida, segura e duradoura.*

## 5. Observação Importante
- Este vídeo foi catalogado exclusivamente para **documentar o funcionamento da interface da Central de Segurança da Meta e estabelecer a barreira de compliance white-hat da agência**, servindo como referência de alerta do que **não** fazer e de como diagnosticar divergências cadastrais em verificações legítimas.
