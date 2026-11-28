# CLAUDE.md — Legítima Defesa Conjugal

Leia `SPEC.md` antes de mudar qualquer coisa. Ele é a fonte da verdade sobre módulos, modelo de dados e regras.

## Regras invioláveis

1. **Nenhum dado do usuário sai do aparelho.** Não adicione backend, analytics, logs remotos, CDN de scripts, formulários com envio, `fetch` para terceiros nem SDKs. A única coisa externa permitida é o Google Fonts, que é opcional (há fallback).
2. **Com PIN ativo, nada sensível fica em texto claro.** Toda gravação passa por `persist()`. Novos módulos entram em `snap()`, `applyState()`, `writePlain()`, `PLAIN`, no backup e em `wipeAll()`.
3. **Fatos, não rótulos nem cálculos jurídicos.** Não crie pontuação de risco, diagnóstico, classificação de bens ou cálculo de partilha. Não cite a Lei 12.318/2010.
4. **Neutro quanto ao gênero**, exceto onde a lei de fato difere (Lei Maria da Penha), explicando com honestidade.
5. **Todo registro de fato** tem `createdAt` e `updatedAt` e aparece nos PDFs como "Registrado em…".
6. **Modo discreto** esconde todo elemento com a classe `.credit` e troca o nome por `appName()` e `pdfName()`. Novos textos com o nome do app ou do autor devem respeitar isso.
7. **Textos em português do Brasil**, claros, frases curtas, tom calmo. Datas `dd/mm/aaaa`, moeda `R$`.

## Arquitetura

- Um único `index.html`, sem build. Mantenha assim, a menos que o autor peça outra coisa.
- Todo o JS fica dentro de um bloco `{ ... }` no fim do `<body>`. Exceção: o script curto do tamanho do texto (`fsZoom`) no `<head>`, que precisa rodar antes de desenhar a tela. Use `$()` para `getElementById`, `h()` para escapar **todo** texto do usuário antes de montar HTML, `fmt()` para moeda e `parse()` para ler valores.
- PDFs: use `PDFDoc(label)` (cover, head, para, rows, entry, finish). Não adicione bibliotecas de PDF.
- Abas internas: `wireTabs(navId, moduleId, prefix)`. Módulos: `setMod()` e a lista `MODS`.
- Downloads: `offer(filename, data, msgId)` usa a API do Claude quando existe e cai para Blob + `<a download>`.

## Como adicionar um módulo

1. HTML: botão na grade `.mods` (com ícone SVG de 24 px), cabeçalho `#h-<id>` e conteúdo `#m-<id>` com `nav.tabs` e `section.panel`.
2. JS: chave `ldc.<nome>.v1`, `xBlank()`, `xLoad()`, estado `let X`, `xRender()`; registre em `MODS`, no mapa de render de `setMod()`, em `snap()`, `applyState()`, `writePlain()`, `PLAIN`, `wipeAll()`.
3. Linha do tempo do Dossiê: adicione os fatos em `timeline()` e o resumo em `makeDossie()`.
4. Atualize `SPEC.md` e `tests/smoke_test.py`.

## Qualidade

- Rode `python tests/smoke_test.py` depois de cada mudança. Ele precisa terminar em "Tudo certo.".
- Sem rolagem lateral em 320 px, também com o texto em Muito grande (`fsZoom('1.3')`). Alvos de toque de 44 px. Inputs de 16 px.
- Ao mudar `sw.js` ou os arquivos do app, aumente `VERSION` em `sw.js` para os celulares atualizarem.
- A cada mudança publicada, suba `APP_VERSION` no `index.html` e acrescente no topo de `CHANGELOG` o que mudou, em linguagem simples e sem citar o nome do app ou do autor (aparece no modo discreto).
