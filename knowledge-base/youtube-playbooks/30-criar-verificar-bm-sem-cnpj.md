# Elegibilidade e Verificação White-Hat de Business Manager (Sem Atalhos de Risco)

- **Fonte / Canal:** Tutorial YouTube — How to Create and Verify Meta Business Manager Without Business Documents (`https://www.youtube.com/watch?v=IGEOiCgFnZY`)
- **Pilar:** Infraestrutura Meta Ads / Business Manager (White-Hat)
- **Aplicabilidade Direta:** Entender por que o botão de verificação do Business Manager aparece bloqueado e qual é o único caminho seguro (100% white-hat) para liberar e verificar contas reais de salões de festas ou da própria agência quando necessário.

## 1. Resumo Executivo
- O botão "Iniciar verificação" no Centro de Segurança do Meta Business Manager costuma aparecer indisponível ("não elegível") até que o portfólio possua uma exigência técnica vinculada, como um aplicativo criado no Meta for Developers (`developers.facebook.com`).
- O sistema de análise da Meta valida a correspondência exata entre os dados digitados no formulário (razão social, número de registro/CNPJ, endereço e telefone) e os documentos enviados em PDF (como contrato social/cartão CNPJ e fatura de utilidade).
- **Alerta crítico de infraestrutura (White-Hat):** O vídeo original demonstra práticas *black-hat* (usar dados públicos de empresas britânicas no *Companies House*, editar documentos no Word/iLovePDF e validar códigos com `yopmail.com` e `temp-number.com`). Na Agência Metal, isso é estritamente proibido por gerar risco imediato de banimento em cascata.
- Para tráfego local de salões de festas (verba R$ 700–R$ 1.000/mês com foco em WhatsApp/Instagram), a verificação completa de BM só deve ser feita quando exigida por recurso específico e sempre com documentos reais do salão qualificado (regra: perfil não-MEI ou empresa regularizada e faturamento > R$ 15k/mês).

## 2. Regras de Decisão ("Se acontecer X → Faça Y")
| Cenário / Sintoma | Ação Recomendada | Limite / Métrica de Referência |
| :--- | :--- | :--- |
| Botão "Iniciar verificação" desabilitado no Centro de Segurança | Checar se a verificação é mesmo necessária para campanhas locais de WhatsApp; se for obrigatória, vincular app legítimo no `developers.facebook.com` | Prazo de análise da Meta: 1h a 2 dias úteis |
| Verificação reprovada por divergência cadastral | Comparar letra por letra a razão social, CNPJ/registro e endereço do formulário com o PDF oficial enviado | 100% de correspondência literal entre formulário e PDF |
| Salão sugere verificar BM com dados de terceiros, documentos editados ou e-mail/número temporário | Recusar imediatamente e exigir documentação real do próprio estabelecimento antes de prosseguir | 0% de tolerância a documentos falsos ou descartáveis |

## 3. Checklists e Scripts Extraídos
- [ ] Confirmar antes de iniciar se a operação do salão realmente exige BM verificada (campanhas locais padrão para WhatsApp/Instagram normalmente operam sem necessidade imediata de verificação empresarial).
- [ ] Se a verificação for necessária, reunir documentação **real e oficial** em formato PDF: Cartão CNPJ / Contrato Social e comprovante de endereço/conta de utilidade (energia, água ou telefone fixo) no nome da empresa.
- [ ] Caso o botão "Start verification" esteja bloqueado, usar uma conta pessoal real do titular no `developers.facebook.com`, criar um app legítimo e vinculá-lo ao portfólio empresarial real para habilitar a elegibilidade.
- [ ] Preencher e-mail corporativo de domínio próprio e telefone comercial permanente (WhatsApp/linha fixa real do salão) para receber os códigos OTP de confirmação.

## 4. Pontos de atenção e O que IGNORAR deste vídeo (Filtro de Escopo)
- **IGNORAR COMPLETAMENTE** a consulta ao registro britânico (*Companies House*), a edição de Certificado de Incorporação ou *Utility Bill* no Microsoft Word/iLovePDF e o uso de serviços descartáveis (`temp-number.com`, `yopmail.com`). Além de violar os termos da Meta, compromete a estabilidade de todos os clientes da agência.
- Ignorar a lógica de "criar BMs descartáveis sem empresa": nossa operação de 10h/semana depende de contas longevas e sem rotina constante de contingência/substituição de contas bloqueadas.

## 5. Observação Importante
- O vídeo original foca em contorno técnico sem documentação real (*grey/black-hat*). Este playbook retém exclusivamente o diagnóstico de funcionamento da trava de elegibilidade da Meta (vínculo com *Meta for Developers* e validação PDF x formulário) e adapta todas as regras para uma operação 100% white-hat em negócios locais reais.
