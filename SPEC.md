# Legítima Defesa Conjugal — Especificação completa

**Autor do conceito:** Lunay Costa, especialista em Direito, autor dos livros *Onde Mulheres de Sucesso Caem* e *Onde Homens de Sucesso Caem*.
**Versão desta especificação:** 1.0 (novembro de 2026), igual ao `index.html` deste repositório.

---

## 1. O que é

Um aplicativo web (PWA) para celular que ajuda pais e mães em separação, guarda compartilhada ou guarda unilateral a **registrar fatos** e a **adotar cuidados** em relações conflituosas. Serve igualmente a homens e mulheres. O app organiza, registra e gera PDFs para levar a um(a) advogado(a) ou à Defensoria Pública. **Não dá parecer jurídico, não calcula partilha e não diagnostica pessoas.**

### Princípios (não negociáveis)

1. **Privacidade total.** Os dados ficam só no aparelho (localStorage). Nada é enviado a servidor, nuvem ou terceiros. Não há backend, conta, login, analytics nem rastreamento.
2. **Fatos, não rótulos.** O app descreve comportamentos ("verifica meu celular"), nunca pessoas ("narcisista", "abusador"). Vale para homens e mulheres.
3. **Sem cálculo jurídico.** No patrimônio, o app só coleta fatos. Na pensão, compara o que foi fixado com o que foi pago, sem correção, juros ou multa. Não existe "nota de risco".
4. **Registro confiável.** Cada registro guarda data e hora de criação e de edição (`createdAt`, `updatedAt`), e isso aparece nos PDFs.
5. **Neutralidade legal.** O app não depende da Lei 12.318/2010 (alienação parental), que está em processo de revogação. Usa linguagem factual: "não compareceu", "sem aviso prévio", "convívio impedido".
6. **Segurança de quem usa.** PIN com criptografia, saída rápida, modo discreto e números de emergência sempre à mão.

---

## 2. Arquitetura

| Item | Decisão |
|---|---|
| Formato | Um único `index.html` com CSS e JS embutidos, sem build e sem dependências |
| Fontes | Google Fonts (Outfit e Inter), com fallback para fontes do sistema |
| Armazenamento | `localStorage`, uma chave por módulo, ou um cofre criptografado único quando há PIN |
| PDF | Gerador próprio em JS (PDF 1.4, Helvetica/WinAnsiEncoding), sem bibliotecas |
| Criptografia | WebCrypto: PBKDF2-SHA256 (250.000 iterações) → AES-GCM 256 |
| Instalação | PWA: `manifest.webmanifest` + `sw.js` (offline, cache só dos arquivos do app). A página vem sempre da rede com `cache: no-cache` (cache só sem internet). O app chama `registration.update()` ao voltar para a tela (`visibilitychange`, `pageshow`, `focus`) e, quando um service worker novo assume, mostra a barra "Há uma versão nova do app. Atualizar" (`#updBar`), escondida enquanto as Notas estão na tela |
| Downloads | `claude.use('downloads')` quando roda dentro do Claude; fora dele, Blob + `<a download>` |
| Idioma | Português do Brasil, datas `dd/mm/aaaa`, moeda `R$` (Intl pt-BR) |

### Estrutura do código (dentro do `<script>`, um bloco `{ ... }`)

1. Utilitários: `$`, `h` (escape de HTML), `fmt` (moeda), `parse` (aceita `1.234,56` e `1234.56`), `uid`, `dBR`, `age`
2. Módulo Despesas: estado `S`, `render()`, formulário de despesa, filhos, divisão/pensão, `makePDF()`
3. Downloads: `offer(filename, data, msgId)`
4. Gerador de PDF de baixo nível: `enc` (cp1252), `tw` (largura aproximada da Helvetica), `fit`, `wrapT`
5. Módulo Convívio: estado `C`, `planned()`, `cstats()`, `cRender()`, `makeConvPDF()`
6. Utilitários comuns: `wireTabs()`, `PDFDoc(label)` (construtor de PDF de alto nível)
7. Pensão recebida: `payMonths()`, `payTotals()`, `renderPay()`
8. Sinais de perigo: estado `RL`, `rRender()`, `makeRelPDF()`
9. Patrimônio: estado `P`, `pRender()`, `makePatPDF()`
10. Dossiê: `timeline()`, `dRender()`, `makeDossie()`
11. Segurança: cofre, PIN, bloqueio, saída rápida, backup, apagar tudo
12. Salvar no celular: instruções, `beforeinstallprompt`, instalação no desktop do Claude
13. Troca de módulo: `setMod()` e inicialização

---

## 3. Navegação e layout

- **Cabeçalho (faixa verde):** nome do app + "por Lunay Costa, especialista em Direito"; botões **Salvar no celular**, **Compartilhar** e **Dados só neste aparelho** (leva a Segurança).
- **Compartilhar:** janela com a mensagem pronta e o link fixo `APP_URL`; botões "Enviar pelo WhatsApp" (`wa.me/?text=`), "Outros apps" (Web Share, quando existe) e "Copiar mensagem". Tem a classe `.credit`, então some no modo discreto. Avisa para pensar se o celular de quem recebe é visto por outra pessoa.
- **Versão:** abaixo do rodapé, "Versão X · O que mudou" abre o histórico (`APP_VERSION` e `CHANGELOG` no JS). Fica visível também no modo discreto, por isso os textos do histórico não citam o nome do app nem do autor.
- **Grade de módulos com ícones:** 3 colunas no celular, 6 no desktop. Todos sempre visíveis, sem rolagem lateral.
  - Gastos dos filhos (carteira; antes "Despesas e pensão") · Agenda de Convivência (calendário; antes "Convívio") · **Sinais de perigo** (mão aberta, "basta"; antes "Relações de risco") · Patrimônio (casa) · Dossiê (documento) · **Configurações** (engrenagem; é o módulo de segurança e privacidade)
  - Abaixo dos módulos, um botão em largura total **Livros de Lunay Costa na Amazon** (ícone de livro aberto) abre a coleção na Amazon em nova aba. Tem a classe `.credit`, então some no modo discreto.
  - Só Sinais de perigo fica em **alerta**: borda e fundo coral e um ponto coral que pulsa (sem pulsar quando o sistema pede menos movimento). Quando abertos, coral sólido.
- Botões de ação (adicionar, gerar PDF, Salvar) ficam **à direita**, com ícone (+ para adicionar, documento com seta para relatório). Filtros ficam à esquerda. Nas janelas de cadastro: Excluir à esquerda, Cancelar e Salvar à direita.
- Abaixo da grade, o resumo do módulo: título, número principal e caixas de resumo.
- Quadro "Seus dados não saem deste celular" (`#priv`): fica **escondido**; só aparece, aberto, quando o navegador não consegue salvar (`canStore` falso), para mostrar o alerta `#storeWarn`. Removido da tela normal na 1.14, a pedido do autor.
- **LGPD:** botão pequeno "LGPD" (escudo com check) no cabeçalho e linha "Privacidade (LGPD)… Saiba mais" acima da versão, no fim da página (visível também no modo discreto). Ambos abrem a janela "Privacidade e LGPD": o que fica no aparelho (inclusive PDFs e backup), o que o app não faz, transparência (GitHub e Google Fonts veem só o endereço de internet; Amazon e WhatsApp têm regras próprias) e direitos na prática (Apagar tudo, Salvar backup).
- **Aviso de LGPD:** não há aviso automático na primeira abertura (o cartão foi removido na 1.13, a pedido do autor). O aviso completo fica no botão **LGPD** do topo e no link "Saiba mais" do fim da página; tocar em Entendi grava a data em `ldc.sec.lgpdOk`, mostrada depois na janela.
- Rodapé do autor: informa que os livros estão à venda na Amazon (com link) e aponta o botão da tela principal.
- Abas internas por módulo, fixas no topo ao rolar.
- Botão vermelho fixo **Esconder** (saída rápida, ícone de olho riscado), no canto inferior esquerdo. Não se chama "Sair" porque não fecha o app: só o esconde.
- Rodapé com o crédito do autor e o aviso de que o app não substitui orientação jurídica.
- Em **modo discreto**, todo crédito ao autor some e o nome vira "Organizador familiar".

### Visual M3 (desde a 1.26)

Grafite com um único destaque verde-água no escuro, e a versão clara correspondente. **Configurações → Aparência:** Automático (segue o celular), Escuro ou Claro (`ldc.sec.theme`, aplicado no `<head>` por `thApply`, que também ajusta o `theme-color`). Tokens: `--bg` #0F1413 / #F5F8F7, `--card` #18201F / #fff, `--ink` #F1F6F4 / #0F1614, `--muted` #A9BAB6 / #4B5B58, `--line` #2A3432 / #CBD6D3, destaque `--acc2` #6FD3BF / #0B6B5C, alerta `--al` #FF8A7A / #B42318. O topo deixa de ser a faixa verde: fundo do tema, nome do app, botão **⋯** (menu com Salvar no celular, Compartilhar o app, Dados só neste aparelho e Privacidade (LGPD)) e **AA**. Módulos com ícones de linha numa cor só; o aberto fica preenchido com o destaque (Sinais de perigo usa o coral). Abaixo dos módulos, o cartão discreto **Conheça seus direitos · Livros de Lunay Costa, especialista em Direito ›** (classe `.credit`). O resumo de cada módulo (título, número grande e quadros) fica **centralizado**; em Sinais de perigo o número é coral. A parte de baixo (abas e conteúdo) não mudou.

### Identidade visual (anterior)

| Token | Claro | Escuro |
|---|---|---|
| Fundo | `#f4f6f5` | `#0b1312` |
| Cartão | `#ffffff` | `#131d1b` |
| Texto | `#13201d` | `#e6eeec` |
| Texto secundário | `#566763` | `#9aaeaa` |
| Marca (verde-petróleo) | `#10544b` | `#10544b` |
| Alerta (coral) | `#d9482a` | `#ff7d5c` |
| Âmbar (atraso) | `#d39a1c` | — |
| Azul (troca) | `#3b6fd8` | — |

**Tamanho do texto:** botão **AA** ao lado do nome do app e cartão no topo de Configurações abrem a janela com Automático, Normal (1, **padrão**), Grande (1,15) e Muito grande (1,3). O app sempre começa em Normal; logo na primeira abertura, uma faixa branca no **topo da tela**, acima do nome do app (`#fsHi`), pergunta uma vez "Quer a letra maior?" com "Aumentar" (abre a janela) e "Não, obrigado" (`ldc.sec.fsAsk2`; a chave mudou na 1.12 para a pergunta aparecer de novo no lugar novo). Aplica `zoom` no `<html>` por um script pequeno no `<head>` (`fsZoom`), antes de desenhar a tela. Automático mede a fonte `-apple-system-body` (Dynamic Type do iPhone; 17 px = normal) e usa a proporção entre 1 e 1,3. Preferência em `ldc.sec.fs`. Em Grande/Muito grande (`html[data-fsz]`), os botões do topo e a grade de módulos encolhem um pouco para não empilhar. O zoom com dois dedos continua liberado.

Tipografia: títulos em Outfit 600/700; texto em Inter 16 px. Alvos de toque de no mínimo 44 px. Inputs com 16 px (evita zoom no iOS). Suporte a tema claro e escuro (`light-dark()` e `data-theme`).

---

## 4. Módulos

### 4.1 Gastos dos filhos (antes "Despesas e pensão")

**Abas:** Fixos · Do mês · Filhos · Pensão · Relatório (5 colunas; em texto Grande/Muito grande ou tela ≤ 340 px, 3 + 2)

**Despesa:** descrição, categoria, valor, frequência, filho (ou todos), quem paga hoje, data, "despesa da casa (rateio por morador)", "tenho comprovante", observação.

- Categorias: Alimentação, Moradia, Educação, Saúde, Vestuário, Transporte, Lazer e cultura, Higiene e cuidados, Atividades extras, Babá / cuidador(a), Outros.
- Frequência e fator mensal: mensal 1; semanal 52/12; bimestral 1/2; trimestral 1/3; semestral 1/6; anual 1/12; **única = 0** (fica fora da média e é listada à parte).
- Quem paga: `eu` · `outro` (in natura) · `ambos` (conta metade para cada um).
- Ao escolher Moradia, "despesa da casa" vem marcada.

**Cálculos (aritmética simples, sem conteúdo jurídico):**
- `mensal = valor × fator`
- Rateio da casa: `mensal × nFilhosDaDespesa / max(moradores, nFilhosDaDespesa)`
- "Todos os filhos" divide igualmente entre os filhos.
- Contribuição do outro = pensão em dinheiro por mês + despesas pagas por ele (in natura) + metade das divididas.
- Fica com quem registra = custo total − contribuição do outro.
- Divisão por renda (opcional, só com as duas rendas): parte de cada um proporcional à renda líquida. Só com a própria renda: mostra a porcentagem dela que vai para os filhos.

**Do mês (gastos reais):** navegação ‹ mês › (até o mês atual). Total do mês = **fixos** (valor mensal estimado de cada despesa não "única", contado em todo mês a partir da data dela, ou sempre se não tiver data) + **ocasionais** (`S.gastos` com data no mês + despesas "única" com data no mês). Mostra também quanto o outro genitor pagou direto (fixos e ocasionais com "outro" inteiro e "dividido" pela metade) e a pensão recebida com aquele mês de referência. Lista dos ocasionais (tocar edita), lista recolhida dos fixos, gráfico de barras dos últimos 12 meses (fixos em verde, ocasionais em âmbar; tocar numa barra abre o mês) e **média mensal** dos meses desde o primeiro gasto ocasional lançado (ou só o mês atual, se não houver). Lançamento: valor, data (hoje por padrão), o que foi, categoria, filho, quem pagou, comprovante, observação, `createdAt`/`updatedAt`. Categorias novas: Mesada, Celular e internet, Festas e passeios.

**PDF mês a mês** (aba Relatório): últimos 6, 12 ou 24 meses; resumo (média, ocasionais, pago pelo outro, pensão recebida), tabela mês a mês (fixos, ocasionais, total, pago pelo outro, pensão), ocasionais por categoria e a lista dos ocasionais com "Registrado em…". Só somas simples.

**Filhos:** nome e data de nascimento, com **edição** e remoção (remover apaga as despesas só daquele filho). Moradores da casa servem para o rateio.

**Pensão recebida:** valor fixado por mês, dia de vencimento, mês de início; pagamentos com data, valor, mês de referência, forma (PIX, depósito, transferência, dinheiro, outro) e comprovante.

Situação de cada mês, de `payStart` até o mês atual:
- pago ≥ fixado: "Em dia" se o último pagamento foi até o vencimento; senão "Pago com N dias de atraso"
- 0 < pago < fixado: "Pago em parte" (ou "Parcial, a vencer")
- nada pago e vencimento passado: "Não pago"; senão "A vencer"
- Em aberto = soma de `max(0, fixado − pago)` dos meses vencidos. Sempre com o aviso "sem correção monetária, juros ou multa".

**PDF de despesas:** filhos, total por categoria, gastos únicos, contribuição do outro (dinheiro, in natura item a item, porcentagem), renda (se houver), pensão recebida mês a mês (últimos 24 meses), lista de despesas e aviso final.

### 4.2 Agenda de Convivência (antes "Convívio")

**Abas:** **Convívio** · **Diário** · Relatório · **Cuidados** (aba em destaque coral). A aba **Convívio** tem só o cartão **Regras da convivência** (regime + chamadas de vídeo ou telefone + outras regras), sempre aberto, e o botão "Ir para o Diário". Ao entrar no módulo, se o regime já foi escolhido, abre direto a aba Diário (uma vez por sessão). A aba **Diário** reúne, de cima para baixo: o cartão **Para confirmar**, o **calendário** (tocar num dia abre a janela "O que aconteceu em …?" com: ✓ a convivência aconteceu normalmente — só em dia previsto e ainda sem registro —, ⚠ teve problema na convivência, 📞 problema na chamada de vídeo ou telefone, 🤝 combinado ou troca de data, 🚨 ocorrência; a janela também lista o que já foi registrado no dia), o botão único **Registrar algo de hoje**, o atalho para Cuidados e o **Histórico de registros** recolhido (aberto quando ainda não há registros).

**Chamadas de vídeo ou telefone** (nas Regras): não informado, livres, em dias e horários combinados (`callDays`, `callTime`) ou um mínimo por semana (`callMin`). Registra-se só o que deu errado. No app, o tipo de registro "contato" aparece como "Chamada".

**Tipos de registro:**
1. **Convívio:** situação (realizado no horário, com atraso, não realizado, trocado em comum acordo), busca e entrega previstas e reais, minutos de atraso (calculados quando possível) e quem atrasou; motivo do não realizado (outro genitor não compareceu, cancelado pelo outro, convívio impedido/criança não entregue, cancelado por mim, criança doente, desmarcado em comum acordo, outro), aviso prévio e com quantas horas; mala de convívio (completa, faltaram itens, voltou faltando).
2. **Contato:** horário, duração, resultado (realizado, não atendido, negado/impedido, interrompido), quem ligou, meio.
3. **Combinado:** assunto, horário, canal, "confirmado por escrito".
4. **Ocorrência:** tipo (ofensas, ameaça, agressão física, mensagens insistentes/perseguição, ciúmes ou perguntas sobre vida pessoal, acusação falsa, discussão na frente dos filhos, descontrole emocional, sinais ou mudanças nos filhos, outra), horário, local, testemunhas, onde estão as provas (o app não guarda arquivos), boletim de ocorrência e número. Tipos graves mostram "ligue 190 / 180".

Todos têm data, filho(s), observação (só fatos), `createdAt` e `updatedAt`.

**Regime combinado (primeiro passo, no topo da aba Registros):** cartão recolhível `#rgCard`; enquanto não há regime, aparece aberto e destacado como "Primeiro passo: como é o regime de convivência?"; depois mostra só o resumo ("Regime: … busca sexta 18:00…"). Logo abaixo vem o cartão "Para confirmar". A aba Agenda tem o botão "Ver ou alterar o regime". Campos: com quem são os períodos e o **modelo** (`C.regime.modelo`): Fins de semana alternados, Todo fim de semana, Alternados + dia(s) na semana, Semanas alternadas (7 dias com cada um), **Sem data certa** (`livre`), **Ainda não há decisão judicial nem acordo** (`sem_dec`) ou Personalizado. Nos dois sem data fixa, o app não monta calendário e explica que cada convivência é registrada pelo + Convívio. Campos: data de um período (dia da busca), hora da busca, dia e hora da entrega, dias fixos na semana com horários e outras regras em texto. Regimes antigos sem `modelo` são lidos como antes (`rModel`). Feriados e férias automáticos ficam para uma etapa futura.

`planned(from, to)` devolve períodos com início (`date`, dia da busca) e fim (`end`, dia da entrega): a cada 14 dias (alternados e semanas alternadas) ou 7 (todo fim de semana) a partir da data informada, mais os dias fixos. O calendário pinta o **período inteiro** (ex.: sexta a domingo).

**Confirmar com um toque (aba Registros):** o cartão "Para confirmar" lista os períodos que já começaram nos últimos 60 dias e não têm registro, com **✓ Normal** (cria um registro "realizado" no horário previsto, marcado `quick: 1` e mostrado como "confirmado com um toque") e **Teve problema** (abre o formulário já preenchido, com "com atraso" selecionado). Com dois ou mais, aparece **✓ Todos aconteceram normalmente**. Há desfazer no aviso. O app nunca presume sozinho que o período aconteceu. O botão do módulo mostra um selo âmbar com o número de períodos para confirmar.

**Calendário mensal:** a **cor do dia** é a convivência presencial (verde realizada, âmbar com atraso, coral não realizada, **roxo trocada**, **azul prevista**, azul tracejado aguardando confirmação). Um **telefone no canto** é a chamada de vídeo ou telefone (verde realizada, âmbar interrompida, coral não atendida ou impedida, azul prevista pelos dias combinados, azul tracejado prevista sem registro). Um ponto indica combinado ou ocorrência. **Janela "O que aconteceu?"** (uma tela só; a data vem do toque no calendário): mostra o que estava previsto e o que já foi registrado; depois, ícones agrupados conforme o previsto — Convivência presencial (em dia passado: **❌ Não ocorreu (sem aviso)** e **🚫 Cancelado (com aviso: motivo, horas de antecedência, como avisou)**, em cor de alerta, depois ✅ aconteceu normalmente, ⏰ com atraso, 🔄 foi trocada; em dia futuro: 🚫 cancelado e 🔄 trocada; se o período já tem registro, as opções continuam e **corrigem** o registro existente, mantendo `createdAt` e gravando `updatedAt`; sem previsão, 🏠 convivência fora do regime), Chamada de vídeo ou telefone (**❌ Não ocorreu primeiro, em alerta**, com o motivo "não atendeu" ou "foi impedida" nos detalhes; 📞 feita; ✂️ interrompida — só nos dias combinados, ou em qualquer dia se as chamadas forem livres ou por mínimo semanal) e Outros (🤝 combinado, 🚨 ocorrência). Ao tocar num ícone, aparecem logo abaixo só os campos daquele caso (horários, motivo, aviso, quem ligou, tipo de ocorrência, local, testemunhas, provas, BO) e uma nota; "Salvar" grava com `createdAt`. Editar um registro já feito abre o formulário completo. Cada item de "Já registrado" tem **🗑 Apagar este registro** (com confirmação e desfazer; depois de apagar, a janela fecha e volta ao Diário). No fim do Histórico, **Limpar registros**: apagar os anteriores a uma data ou todos os registros de convivência (confirmação com a contagem e desfazer); as regras e os outros módulos ficam. Telefone previsto no calendário: selo branco. No relatório e na lista, os tipos aparecem como "Presencial" e "Chamada", e o relatório separa as seções Convivência presencial, Chamadas e Combinados e ocorrências.

**Relatório:** período escolhido; previstos até hoje, realizados, com atraso (minutos de cada lado), não realizados por motivo e sem aviso, trocas, datas previstas sem registro, extras, problemas com a mala, contatos, combinados e ocorrências. O PDF traz o regime, o resumo e todos os registros em ordem de data, cada um com "Registrado em…".

**Cuidados:**
- Bloco "Em perigo agora?": 190, 180, Disque 100, SAMU 192, Conselho Tutelar, Defensoria.
- Situações de conflito (acordeões, cada um com "Registrar ocorrência"):
  1. Ciúmes ou perguntas sobre sua vida pessoal
  2. A conversa começou a esquentar
  3. Aparência de descontrole emocional (raiva, ira, surto): não argumente, não procure lógica, afaste-se, busque segurança
  4. O que nunca escrever ou falar
  5. Violência doméstica contra a mulher
  6. Violência contra qualquer pessoa, homem ou mulher
  7. Acusação ou alegação falsa, contra homem ou mulher
  8. Quando os filhos voltam do convívio
- Boas práticas de coparentalidade (checklist com data): pasta compartilhada só leitura (o app **sugere**, não cria), documentos, histórico de saúde, informativo de restrições médicas e alimentares, eventos escolares, mala mínima, combinados por escrito, não usar filhos como mensageiros, não falar mal do outro, avisar mudanças, pontualidade, facilitar contato.
- Mala mínima de convívio (texto).
- Cinco mensagens prontas, breves e neutras, com botão Copiar.

### 4.3 Sinais de perigo

**Abas:** Sinais · Episódios · **Proteção** (coral) · Relatório

**Sinais:** cerca de 40 comportamentos em 8 áreas (controle da liberdade, controle digital, violência psicológica e afetiva, moral, patrimonial, sexual, física, uso dos filhos para atingir o outro). Cada um marcado tem frequência (uma vez, às vezes, com frequência) e "desde" (mês). **Não existe pontuação.**

Sinais graves (`l6`, `p2`, `v3`, `v4`, `c3`: impedir de sair, ameaça de morte, apertar o pescoço, faca ou arma, maltratar os filhos para atingir) disparam um alerta vermelho com os números de ajuda e a orientação de pedir o **Formulário Nacional de Avaliação de Risco** (Lei 14.149/2021).

**Episódios:** data, hora, tipo, gravidade (leve, moderada, grave), descrição factual, filhos presentes, testemunhas, provas, BO. Gráfico de 12 meses empilhado por gravidade, para mostrar escalada.

**Proteção:**
- Telefones: 190, 180, 100, 192, 188 (CVV) e o programa Sinal Vermelho.
- Plano de segurança (7 itens com data) e palavra ou sinal de alerta combinado.
- Pessoas de confiança (nome, telefone, quem é), que **nunca entram nos PDFs**.
- Dicas de segurança digital e de proteção do patrimônio.
- "O que a lei prevê": a diferença de proteção para vítima mulher (Lei Maria da Penha, art. 7º; medidas protetivas; violência psicológica, CP art. 147-B) e para qualquer vítima (CP arts. 147, 147-A, 138–140, 129 §9º, 163; Vara de Família).

**PDF:** comportamentos marcados (graves em coral), evolução mensal, episódios e, opcionalmente, o plano (sem contatos nem palavra combinada).

### 4.4 Patrimônio (só fatos)

**Abas:** Bens · Dívidas · Fatos · Relatório. **Sem classificação comum/particular, sem totais, sem partilha.**

- **Compra de bem:** descrição, tipo, data, valor da compra, em nome de quem, como foi paga (à vista, financiada, consórcio, herança ou doação, outra); se financiada: instituição, valor financiado, parcelas e quem paga hoje. **De onde veio o dinheiro** (várias origens): tipo (salário ou renda, dinheiro em conta ou aplicação, FGTS, venda de outro bem, herança ou doação, empréstimo, outra), de quem, valor, detalhe e "esse dinheiro já existia antes da união". Situação hoje (continua com o casal, vendido, transferido) com data e valor; quem usa ou mora; onde estão os documentos.
- **Dívida:** tipo, credor, data, em nome de quem, valor contratado, saldo devedor e data do saldo, **com quem ficou** (comigo, com o outro, os dois, ninguém paga, quitada), para que foi usada, documentos.
- **Outros fatos:** venda de bem, retirada da conta conjunta, transferência ou saque, saque do FGTS, herança recebida, bloqueio de conta ou cartão. Com data, valor, quem fez, descrição e comprovantes.
- **Relatório:** dados da união (tipo, regime que consta na certidão com opção "não sei", início, separação de fato); checklist de 10 documentos para levar ao profissional; PDF "Informações patrimoniais, para avaliação de profissional do direito".

### 4.5 Dossiê

Período, mais o que incluir (despesas, pensão, convívio, convívios normais, ocorrências, relações, patrimônio). O PDF traz:
- resumo por módulo;
- comportamentos de risco observados;
- **linha do tempo única** em ordem de data: convívios com problema, contatos negados, combinados, ocorrências, episódios, pagamentos, meses de pensão em aberto, compras, vendas, dívidas e fatos patrimoniais. Cada item mostra "Registrado em…" quando houver.

Uma prévia dos últimos 12 itens aparece na tela.

### 4.6 Segurança e privacidade

- **PIN de 4 a 8 dígitos.** Ao ativar: gera salt de 16 bytes, deriva a chave, grava o cofre `ldc.vault` e **apaga as chaves em texto claro**.
  - Bloqueio automático ao sair do app: imediato, 1 min ou 5 min (padrão 1 min).
  - Tela de PIN: 5 erros → espera de 30 s.
  - "Esqueci o PIN": não há recuperação; só restaurar backup ou apagar tudo.
  - Trocar PIN (novo salt) e desativar PIN (pede o PIN atual e confirmação).
- **Saída rápida (botão Esconder):** botão Esconder ou Esc duas vezes troca a tela por um **disfarce** escolhido em Configurações (`ldc.sec.disg`): **Calculadora** (padrão, faz contas de verdade; título da aba "Calculadora") ou **Notas** (texto próprio guardado à parte). Voltar da calculadora: **segurar o "=" por 2 segundos** ou digitar o **código opcional** (`ldc.sec.qcode`, 4 a 8 números) e tocar em "="; das Notas: "voltar" ou duplo toque no título. A dica de como voltar aparece nas 3 primeiras vezes por 10 s (`SECS.qxn`) ou sempre, se "Mostrar sempre a dica" estiver ligado (`SECS.qhint`). Botão "Testar agora" em Configurações. Com PIN, o app volta bloqueado.
- **Modo discreto:** nome "Organizador familiar", sem créditos, título da aba "Organizador". Mostra um aviso honesto de que o histórico do navegador ainda revela o uso.
- **Backup:** arquivo JSON com todos os módulos; criptografado quando há PIN. Ao restaurar um backup criptografado num aparelho sem PIN, o PIN do backup passa a valer.
- **Apagar tudo:** remove todas as chaves, inclusive o cofre e as notas.

### 4.7 Salvar no celular

Botão no topo com instruções para iPhone (Safari → Compartilhar → Adicionar à Tela de Início) e Android (Chrome → ⋮ → Adicionar à tela inicial/Instalar app), botão "Copiar o link" (endereço atual) e "Instalar agora" quando o navegador dispara `beforeinstallprompt`. Avisa que os dados ficam no navegador em que o app é usado, por isso é preciso fazer backup ao trocar.

---

## 5. Modelo de dados

### Chaves no localStorage

| Chave | Conteúdo |
|---|---|
| `ldc.despesasFilhos.v1` | `S` (despesas, filhos, pensão) |
| `ldc.convivio.v1` | `C` (convívio) |
| `ldc.relacoes.v1` | `RL` (relações de risco) |
| `ldc.patrimonio.v1` | `P` (patrimônio) |
| `ldc.vault` | cofre criptografado (quando há PIN; aí as quatro chaves acima não existem) |
| `ldc.sec` | preferências não sensíveis: `{discreto, auto, qx}` |
| `ldc.mod` | último módulo aberto |
| `ldc.notas` | texto da tela de disfarce "Notas" |

### Estruturas

```js
S = {
  children: [{ id, name, birth /*YYYY-MM-DD*/ }],
  expenses: [{ id, desc, cat, amount, freq, childId /*'all'|id*/, paid /*eu|outro|ambos*/, date, house, proof, note }],
  gastos: [{ id, date, desc, cat, amount, childId, paid, proof, note, createdAt, updatedAt }],   // gastos do mês (ocasionais)
  pay: [{ id, date, amount, ref /*YYYY-MM*/, forma, proof, note }],
  settings: { residents, nMe, nOther, iMe, iOther, cash, cashNote, period, fixed, dueDay, payStart /*YYYY-MM*/ }
}
C = {
  recs: [ /* comum */ { id, type /*conv|contato|comb|ocor*/, date, child, note, createdAt, updatedAt,
    /* conv */ status, planFrom, planTo, realFrom, realTo, lateMin, lateWho, motivo, aviso, avisoH, itens,
    /* contato */ cTime, cDur, cStatus, cBy, cCanal,
    /* comb */ mAssunto, mTime, mCanal, mConf,
    /* ocor */ oCat, oTime, oLocal, oTest, oProva, oBO, oBONum } ],
  regime: { with, alt, altStart, altFrom, altToDow, altTo, days /*[0-6]*/, dayFrom, dayTo, other },
  prat: { [chave]: 'YYYY-MM-DD' }, mala: ''
}
RL = {
  marks: { [chaveComportamento]: { freq /*uma|asvezes|freq*/, since /*YYYY-MM*/, at } },
  eps: [{ id, date, time, cat, grav /*leve|moderado|grave*/, desc, kids, test, prova, bo, boNum, createdAt, updatedAt }],
  plan: { [chave]: 'YYYY-MM-DD' }, contacts: [{ id, name, phone, rel }], word: ''
}
P = {
  uniao: { tipo /*''|casamento|uniao*/, regime /*nao_sei|parcial|universal|separacao|aquestos|sem_contrato*/, inicio, sep },
  bens: [{ id, desc, tipo, data, valor, nome, forma, finInst, finVal, finParc, finPaga,
           src: [{ tipo, quem, valor, obs, antes }], sit, posse, sitData, sitValor, doc, note }],
  divs: [{ id, tipo, cred, data, nome, valor, saldo, saldoData, paga, uso, doc, note }],
  fatos: [{ id, date, tipo, valor, quem, desc, doc, createdAt, updatedAt }],
  docs: { [chave]: 'YYYY-MM-DD' }
}
```

### Cofre (`ldc.vault`) e backup

```js
vault  = { v: 1, salt: base64(16 bytes), iv: base64(12 bytes), ct: base64(AES-GCM(JSON({desp:S, conv:C, rel:RL, pat:P}))) }
backup = { app: 'ldc', v: 3, data: {desp, conv, rel, pat} }   // sem PIN
backup = { app: 'ldc', v: 3, vault: {...} }                    // com PIN
// Compatível com backups antigos: v1/v2 = { data: S, conv?: C } ou o próprio S.
```

Gravação com PIN: `persist()` agenda `flushNow()` (200 ms) e cifra tudo de novo. `flushNow()` também roda ao ocultar a página e ao bloquear.

---

## 6. Gerador de PDF

- A4 (595×842 pt), margens de 40 pt, Helvetica e Helvetica-Bold com WinAnsiEncoding.
- `enc()` converte para cp1252 (acentos do português, travessões, aspas curvas, ª º) e escapa `\ ( )`.
- `tw()` estima a largura do texto para alinhar à direita e cortar com "...".
- `PDFDoc(label)` oferece `cover`, `head`, `para`, `rows`, `entry`, `need` (quebra de página) e `finish()` (numeração "Página X de Y", xref, trailer).
- Cabeçalho de cada página: "Legítima Defesa Conjugal · Lunay Costa · <módulo>" (ou "Organizador familiar" no modo discreto).
- Todo PDF termina com aviso: registros feitos pelo(a) usuário(a), gerado apenas no aparelho, não substitui orientação jurídica.

---

## 7. Base legal citada no app (revisar antes de publicar)

- Código Civil: arts. 1.583 (§5º), 1.584, 1.589, 1.694 (§1º), 1.703, 1.725
- LDB, art. 12, VII (a escola informa os dois pais)
- ECA, art. 19; Constituição, art. 227 (convivência familiar)
- Lei 11.340/2006 (Maria da Penha), art. 7º; medidas protetivas (ampliadas em 2026)
- Código Penal: arts. 129 §9º, 138–140, 147, 147-A, 147-B, 163
- Lei 14.149/2021 (Formulário Nacional de Avaliação de Risco)
- STF, Tema 237 (gravação feita por um dos interlocutores)
- Telefones: 190, 180, 100, 192, 188

> A Lei 12.318/2010 (alienação parental) **não é citada** de propósito: em 16/11/2026 a Câmara enviou ao Senado o projeto que a revoga.

---

## 8. Restrições conhecidas e backlog

**Limitações atuais:**
- Férias e feriados ainda ficam em texto ("Outras regras") ou como convívio extra.
- O app não guarda fotos nem arquivos; só anota onde estão.
- localStorage pode ser apagado pelo usuário ou pelo sistema (iOS apaga dados de sites não usados por 7 dias quando o app não está instalado). Por isso: backup e instalação na tela inicial.
- Em modo discreto, os nomes dos módulos continuam visíveis.

**Ideias registradas:**
- Módulo **Processo e prazos** (audiências, prazos, contatos do advogado), removido por ora a pedido do autor.
- Férias e datas especiais automáticas no calendário; fim de semana marcando todos os dias.
- Anexos opcionais criptografados (IndexedDB).
- Lembretes (notificações locais) de convívio e vencimento da pensão.
- Exportação do dossiê em .docx.
- Traduções e textos revisados pelo autor.

---

## 9. Testes

`tests/smoke_test.py` (Playwright) sobe um servidor local e:
1. carrega exemplos e gera os 5 PDFs (confere `%PDF-`);
2. confere o alerta de risco grave;
3. ativa o PIN, verifica que só existe `ldc.vault`, recusa PIN errado e aceita o certo;
4. percorre os 6 módulos em 320, 360, 412 e 1024 px sem rolagem lateral;
5. falha se houver erro de JavaScript.

**Checklist manual antes de publicar:** iPhone com Safari e tela inicial; Android com Chrome e instalação; tema escuro; leitor de tela nos botões da grade; abrir os PDFs no celular; restaurar um backup criptografado em outro aparelho.
