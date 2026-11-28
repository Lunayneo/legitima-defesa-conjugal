# Legítima Defesa Conjugal

Aplicativo de **Lunay Costa**, especialista em Direito, autor dos livros *Onde Mulheres de Sucesso Caem* e *Onde Homens de Sucesso Caem*.

O app ajuda pais e mães em separação ou guarda compartilhada a registrar fatos e adotar cuidados em relações conflituosas: despesas dos filhos e pensão, convívio, relações de risco, patrimônio e um dossiê em PDF para levar a um(a) advogado(a). Serve para homens e mulheres.

**Os dados ficam só no aparelho de quem usa.** Não há servidor, conta nem envio de dados. O app pode ser protegido por PIN com criptografia.

## Arquivos

| Arquivo | Para quê |
|---|---|
| `index.html` | O app inteiro: HTML, CSS e JavaScript, sem dependências |
| `manifest.webmanifest` | Permite instalar como aplicativo (PWA) |
| `sw.js` | Faz o app funcionar sem internet depois de aberto uma vez |
| `icons/` | Ícones do app |
| `SPEC.md` | Especificação completa: módulos, dados, cálculos, segurança, PDFs |
| `CLAUDE.md` | Regras para o Claude Code trabalhar neste projeto |
| `tests/smoke_test.py` | Teste automático de ponta a ponta |

## Rodar no computador

```bash
python3 -m http.server 8000
# abra http://localhost:8000
```

## Publicar no GitHub Pages (grátis)

1. Crie um repositório no GitHub e envie estes arquivos:
   ```bash
   git init && git add . && git commit -m "Legítima Defesa Conjugal"
   git branch -M main
   git remote add origin https://github.com/SEU-USUARIO/legitima-defesa-conjugal.git
   git push -u origin main
   ```
2. No GitHub: **Settings → Pages → Branch: main / root → Save**.
3. Em alguns minutos o app estará em `https://SEU-USUARIO.github.io/legitima-defesa-conjugal/`.
4. No celular, abra esse endereço e use **Salvar no celular**. No Android aparece "Instalar app"; no iPhone, Compartilhar → Adicionar à Tela de Início.

Também funciona em Netlify, Vercel ou Cloudflare Pages, porque são só arquivos estáticos. Use HTTPS, que é obrigatório para a criptografia e a instalação.

## Testar

```bash
pip install playwright
python -m playwright install chromium
python tests/smoke_test.py
```

## Antes de divulgar

- Revise os textos jurídicos (seção 7 do `SPEC.md`) com um(a) advogado(a).
- Escolha uma licença (por exemplo, todos os direitos reservados ao autor, ou uma licença aberta).
- Teste num iPhone e num Android de verdade.
