"""Teste de fumaça do app Legítima Defesa Conjugal.

Requisitos:  pip install playwright  &&  python -m playwright install chromium
Uso:         python tests/smoke_test.py
Sobe um servidor local na pasta do projeto, abre o app num celular simulado
(390 px), percorre os módulos com dados de exemplo, gera os PDFs, ativa o PIN,
confere que os dados ficam criptografados e que o PIN errado é recusado.
"""
import asyncio, functools, http.server, os, sys, threading
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'test-output')
PORT = 8765


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


async def save_download(pg, selector, name):
    async with pg.expect_download() as d:
        await pg.click(selector)
    dl = await d.value
    path = os.path.join(OUT, name)
    await dl.save_as(path)
    assert os.path.getsize(path) > 1000, f'{name} vazio'
    with open(path, 'rb') as f:
        head = f.read(5)
    if name.endswith('.pdf'):
        assert head == b'%PDF-', f'{name} não é PDF'
    print('  ok', name)


async def main():
    os.makedirs(OUT, exist_ok=True)
    httpd = serve()
    errors = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, accept_downloads=True)
        pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(f'http://localhost:{PORT}/index.html')

        print('Primeira abertura')
        await pg.wait_for_timeout(300)
        assert await pg.is_hidden('#lgpdDlg'), 'a janela de LGPD não deve abrir sozinha'
        await pg.click('#menuBtn')
        assert await pg.is_visible('#topMenu'), 'o menu ⋯ não abriu'
        await pg.click('#lgpdBtn')
        assert await pg.is_hidden('#topMenu'), 'o menu ⋯ não fechou'
        assert await pg.is_visible('#lgpdDlg'), 'o botão LGPD não abriu a janela'
        await pg.click('#lgpdClose')
        assert await pg.is_hidden('#lgpdDlg'), 'a janela de LGPD não fechou'
        z = await pg.evaluate('getComputedStyle(document.documentElement).zoom')
        assert str(z) in ('1', '1.0'), f'o texto não começou no tamanho Normal (zoom {z})'
        assert await pg.is_visible('#fsHi'), 'pergunta sobre a letra maior não apareceu'
        await pg.click('#fsHiNo')
        assert await pg.is_hidden('#fsHi'), 'pergunta sobre a letra não sumiu'
        print('  ok')

        print('Gastos dos filhos')
        await pg.click('#demo')
        await pg.click('#tabsDesp [data-tab=div]')
        await pg.fill('#pFixed', '1000'); await pg.dispatch_event('#pFixed', 'change')
        await pg.fill('#pStart', '2026-08'); await pg.dispatch_event('#pStart', 'change')
        await pg.click('#addPay'); await pg.fill('#pyDate', '2026-08-09'); await pg.fill('#pyRef', '2026-08')
        await pg.click('#pyForm button[type=submit]')
        await pg.click('#tabsDesp [data-tab=rel]')
        await save_download(pg, '#pdfBtn', 'despesas.pdf')

        print('Gastos do mês')
        await pg.click('#tabsDesp [data-tab=mes]')
        assert 'Dentista' in await pg.inner_text('#gmList'), 'gastos do exemplo não apareceram no mês atual'
        await pg.click('#gAdd'); await pg.fill('#gAmt', '250,00'); await pg.fill('#gDesc', 'Óculos de teste')
        await pg.click('#gForm button[type=submit]')
        assert 'Óculos de teste' in await pg.inner_text('#gmList'), 'gasto novo não apareceu no mês'
        await pg.click('#gmPrev')
        assert 'Passeio da escola' in await pg.inner_text('#gmList'), 'mês anterior não mostrou os gastos dele'
        await pg.click('#tabsDesp [data-tab=rel]')
        await save_download(pg, '#gmPdf', 'gastos-mes-a-mes.pdf')

        print('Agenda de Convivência')
        await pg.click('[data-mod=conv]')
        assert await pg.is_visible('#rgModel'), 'o primeiro passo (como é o regime) não apareceu aberto'
        assert 'Primeiro passo' in await pg.inner_text('#rgSum'), 'o primeiro passo não está no topo'
        await pg.click('#tabsConv [data-tab=dia]')
        await pg.click('#cvDemo')
        pend = await pg.locator('#cvPend [data-okp]').count()
        assert pend >= 1, 'não apareceu período para confirmar'
        await pg.click('#cvPend [data-okp]')
        assert await pg.locator('#cvPend [data-okp]').count() == pend - 1, 'confirmar com um toque não registrou'
        await pg.click('#tabsConv [data-tab=reg]')
        assert await pg.is_visible('#rgModel'), 'as regras não ficaram abertas na aba Convívio'
        await pg.select_option('#rgModel', 'todo')
        await pg.click('#tabsConv [data-tab=dia]')
        n = await pg.evaluate("document.querySelectorAll('#cal .cd.prev, #cal .cd.pend, #cal .cd.ok, #cal .cd.atraso, #cal .cd.nao, #cal .cd.troca').length")
        assert n >= 8, f'todo fim de semana marcou poucos dias ({n})'
        await pg.click('#tabsConv [data-tab=reg]')
        await pg.select_option('#rgModel', 'alt_dia')
        await pg.click('#goDia')
        await pg.click('#whatToday')
        assert await pg.locator('#whatDlg [data-w=cok]').count() == 0, 'opções de chamada apareceram fora do dia combinado'
        await pg.click('#whatClose')
        await pg.click('#cal .cd:has(.ph.pend)')
        await pg.click('#whatDlg [data-w=cok]')
        await pg.click('#wSave')
        ok = await pg.evaluate("JSON.parse(localStorage.getItem('ldc.convivio.v1')).recs.some(r=>r.type==='contato'&&r.cStatus==='ok')")
        assert ok, 'chamada feita não foi registrada'
        assert await pg.locator('#cal .ph').count() >= 1, 'o selo de chamada não apareceu no calendário'
        n0 = await pg.evaluate("JSON.parse(localStorage.getItem('ldc.convivio.v1')).recs.filter(r=>r.type==='ocor').length")
        await pg.click('#whatToday')
        await pg.click('#whatDlg [data-w=ocor]')
        assert await pg.is_visible('#wOCat'), 'os detalhes da ocorrência não apareceram na mesma tela'
        await pg.fill('#wNote', 'Fato de teste na mesma tela.')
        await pg.click('#wSave')
        n1 = await pg.evaluate("JSON.parse(localStorage.getItem('ldc.convivio.v1')).recs.filter(r=>r.type==='ocor').length")
        assert n1 == n0 + 1, 'a ocorrência não foi salva'
        assert await pg.is_hidden('#cvDlg'), 'abriu uma segunda tela'
        n0 = await pg.evaluate("JSON.parse(localStorage.getItem('ldc.convivio.v1')).recs.filter(r=>r.type==='conv').length")
        await pg.click('#cal .cd.ok')
        assert await pg.locator('#whatDlg [data-w=nao]').count() == 1 and await pg.locator('#whatDlg [data-w=cancel]').count() == 1, 'dia passado já registrado sem Não ocorreu / Cancelado'
        await pg.click('#whatDlg [data-w=cancel]')
        await pg.fill('#wAvisoH', '24')
        await pg.click('#wSave')
        rec = await pg.evaluate("JSON.parse(localStorage.getItem('ldc.convivio.v1')).recs.filter(r=>r.type==='conv')")
        assert len(rec) == n0, 'corrigir criou registro duplicado'
        assert any(r['status'] == 'nao' and r['aviso'] == 'sim' and r.get('updatedAt') for r in rec), 'cancelamento com aviso não foi gravado'
        print('  ok cancelado com aviso em dia passado já registrado')
        tot = await pg.evaluate("JSON.parse(localStorage.getItem('ldc.convivio.v1')).recs.length")
        await pg.click('#cal .cd.ok')
        await pg.click('#whatDlg [data-delrec]')
        await pg.click('#askOk'); await pg.wait_for_timeout(150)
        assert await pg.is_hidden('#whatDlg'), 'depois de apagar, a tela O que aconteceu continuou aberta'
        assert await pg.is_visible('#cal'), 'depois de apagar, não voltou ao Diário'
        t1 = await pg.evaluate("JSON.parse(localStorage.getItem('ldc.convivio.v1')).recs.length")
        assert t1 == tot - 1, 'apagar um registro pelo dia não funcionou'
        await pg.evaluate("document.getElementById('cvHist').open=true")
        await pg.fill('#cvClrDate', '2099-01-01')
        await pg.click('#cvClrBefore')
        await pg.click('#askOk'); await pg.wait_for_timeout(150)
        t2 = await pg.evaluate("JSON.parse(localStorage.getItem('ldc.convivio.v1')).recs.length")
        assert t2 == 0, 'limpar registros anteriores a uma data não funcionou'
        await pg.click('#toastU')
        t3 = await pg.evaluate("JSON.parse(localStorage.getItem('ldc.convivio.v1')).recs.length")
        assert t3 == t1, 'desfazer a limpeza não devolveu os registros'
        print('  ok apagar registro e limpar registros antigos')
        await pg.click('#cal [data-d]')
        assert await pg.is_visible('#whatDlg'), 'tocar no dia não abriu a janela'
        await pg.click('#whatClose')
        print('  ok confirmar com um toque e modelos de regime')
        await pg.click('#tabsConv [data-tab=res]')
        await save_download(pg, '#cvPdf', 'convivio.pdf')

        print('Sinais de perigo')
        await pg.click('[data-mod=rel]')
        for k in ['l2', 'd2', 'p1', 'v3']:
            await pg.check(f'[data-mk={k}]')
        assert await pg.is_visible('#rRisk'), 'alerta de risco grave não apareceu'
        await pg.click('#tabsRel [data-tab=epi]'); await pg.click('#rAdd')
        await pg.fill('#rxDesc', 'Fato de teste.'); await pg.click('#rxForm button[type=submit]')
        await pg.click('#tabsRel [data-tab=rel]')
        await save_download(pg, '#rPdf', 'relacoes.pdf')

        print('Patrimônio')
        await pg.click('[data-mod=pat]'); await pg.click('#pDemo')
        await pg.click('#tabsPat [data-tab=rel]')
        await save_download(pg, '#paPdf', 'patrimonio.pdf')

        print('Dossiê')
        await pg.click('[data-mod=dos]')
        await save_download(pg, '#dsPdf', 'dossie.pdf')

        print('Esconder (calculadora) e tema')
        await pg.click('[data-mod=seg]')
        await pg.check('input[name=theme][value=light]')
        assert await pg.evaluate("document.documentElement.dataset.theme") == 'light', 'o tema claro não foi aplicado'
        await pg.check('input[name=theme][value=dark]')
        assert await pg.evaluate("document.documentElement.dataset.theme") == 'dark', 'o tema escuro não foi aplicado'
        await pg.check('input[name=theme][value=""]')
        await pg.click('#qx')
        assert await pg.is_visible('#disgCalc'), 'a calculadora não apareceu'
        for k in ['1', '2', '+', '3', '=']:
            await pg.click(f'#cKeys [data-k="{k}"]')
        assert (await pg.inner_text('#cVal')).strip() == '15', 'a calculadora não somou certo'
        for k in ['8', '×', '2', ',', '5', '=']:
            await pg.click(f'#cKeys [data-k="{k}"]')
        assert (await pg.inner_text('#cVal')).strip() == '20', 'a calculadora não multiplicou certo'
        await pg.dispatch_event('#cKeys [data-k="="]', 'pointerdown')
        await pg.wait_for_timeout(2200)
        await pg.dispatch_event('#cKeys [data-k="="]', 'pointerup')
        assert await pg.is_hidden('#disg'), 'segurar o = não voltou ao app'
        await pg.fill('#qxCode', '2580'); await pg.dispatch_event('#qxCode', 'change')
        await pg.click('#qx')
        for k in ['2', '5', '8', '0', '=']:
            await pg.click(f'#cKeys [data-k="{k}"]')
        assert await pg.is_hidden('#disg'), 'o código + = não voltou ao app'
        print('  ok calculadora, código e tema')

        print('Configurações (PIN)')
        await pg.click('[data-mod=seg]')
        await pg.fill('#pin1', '2468'); await pg.fill('#pin2', '2468'); await pg.click('#pinOn')
        await pg.wait_for_timeout(1500)
        keys = await pg.evaluate('Object.keys(localStorage)')
        assert 'ldc.vault' in keys and 'ldc.despesasFilhos.v1' not in keys, f'dados não criptografados: {keys}'
        await save_download(pg, '#sgSave', 'backup.json')
        await pg.reload(); await pg.wait_for_timeout(500)
        assert await pg.is_visible('#lockScr'), 'tela de PIN não apareceu'
        await pg.fill('#lockPin', '1111'); await pg.click('#lockForm button'); await pg.wait_for_timeout(1500)
        assert await pg.is_visible('#lockScr'), 'PIN errado abriu o app'
        await pg.fill('#lockPin', '2468'); await pg.click('#lockForm button'); await pg.wait_for_timeout(1500)
        assert await pg.is_hidden('#lockScr'), 'PIN certo não abriu o app'
        print('  ok PIN e criptografia')

        print('Larguras de tela')
        for w in (320, 360, 412, 1024):
            await pg.set_viewport_size({'width': w, 'height': 800})
            for z in ('1', '1.3'):
                await pg.evaluate(f"fsZoom('{z}')")
                for m in ['desp', 'conv', 'rel', 'pat', 'dos', 'seg']:
                    await pg.click(f'[data-mod={m}]')
                    sw = await pg.evaluate('document.documentElement.scrollWidth')
                    assert sw <= w, f'rolagem lateral em {w}px no módulo {m} (texto {z})'
            await pg.evaluate("fsZoom('1')")
        print('  ok sem rolagem lateral (texto normal e muito grande)')
        await b.close()
    httpd.shutdown()
    if errors:
        print('ERROS DE JAVASCRIPT:', *errors, sep='\n  ')
        sys.exit(1)
    print('Tudo certo.')


asyncio.run(main())
