"""Prueba de punta a punta del formulario en Chrome sin interfaz, con un receptor simulado.
Uso: python pruebas/prueba_formulario.py   (requiere playwright y Chrome)"""
import json, shutil, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[1]; SAL = RAIZ / 'pruebas' / '_salida'
WEB, API = 8765, 8766
recibidos = []

class Receptor(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0)); recibidos.append(json.loads(self.rfile.read(n)))
        self.send_response(200); self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Content-Type', 'application/json'); self.end_headers()
        self.wfile.write(b'{"ok":true}')
    def log_message(self, *a): pass

class Silencioso(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def construir():
    if SAL.exists(): shutil.rmtree(SAL)
    sitio = json.loads((RAIZ / 'fuente' / 'sitio.json').read_text(encoding='utf-8'))
    sitio['url_base'] = f'http://127.0.0.1:{WEB}/landing/'
    sitio['formulario_activo'] = True
    sitio['aviso'].update(domicilio='Domicilio de prueba', correo='prueba@example.com')
    (SAL).mkdir(parents=True); (SAL / 'sitio.json').write_text(json.dumps(sitio, ensure_ascii=False), encoding='utf-8')
    subprocess.run([sys.executable, str(RAIZ / 'build.py'), '--sitio', str(SAL / 'sitio.json'), '--salida', str(SAL / 'web' / 'landing')], check=True)

def main():
    construir()
    threading.Thread(target=HTTPServer(('127.0.0.1', WEB), partial(Silencioso, directory=str(SAL / 'web'))).serve_forever, daemon=True).start()
    threading.Thread(target=HTTPServer(('127.0.0.1', API), Receptor).serve_forever, daemon=True).start()
    paginas = json.loads((RAIZ / 'fuente' / 'paginas.json').read_text(encoding='utf-8'))
    slug = paginas[0]['slug']; url = f'http://127.0.0.1:{WEB}/landing/p/{slug}/'
    with sync_playwright() as pw:
        nav = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        # 1. Sin dirección configurada el formulario queda desactivado y no envía nada
        ctx0 = nav.new_context()
        ctx0.route('**/assets/config.js*', lambda r: r.fulfill(content_type='application/javascript', body='window.LANDING_CONFIG={endpoint:""};'))
        pg = ctx0.new_page(); pg.goto(url)
        assert pg.locator('#nombre').is_disabled(), 'debería estar desactivado'
        assert 'se activará' in pg.locator('#estado-form').inner_text()
        print('OK sin configuración: formulario desactivado'); ctx0.close()
        # 2. Con dirección configurada: validación y envío
        ctx = nav.new_context(viewport={'width': 390, 'height': 844})
        ctx.route('**/assets/config.js*', lambda r: r.fulfill(content_type='application/javascript', body=f'window.LANDING_CONFIG={{endpoint:"http://127.0.0.1:{API}/"}};'))
        pg = ctx.new_page(); errores = []; pg.on('pageerror', lambda e: errores.append(str(e)))
        pg.goto(url); pg.screenshot(path=str(SAL / 'movil.png'), full_page=True)
        pg.fill('#nombre', 'Ana Pérez'); pg.fill('#correo', 'ana@empresa.mx'); pg.select_option('#interes', index=1)
        time.sleep(3.2); pg.click('button[type=submit]'); time.sleep(.5)
        assert not recibidos, 'no debe enviar sin aceptar el aviso'
        print('OK sin aceptar el aviso no se envía')
        pg.check('#acepta_aviso'); pg.fill('#empresa', 'Planta Ejemplo'); pg.click('button[type=submit]')
        pg.wait_for_selector('.gracias', timeout=5000)
        d = recibidos[-1]
        assert d['pieza'] == slug and d['acepta_aviso'] == 'Sí' and d['acepta_novedades'] == 'No' and d['pagina'].endswith(f'/p/{slug}/'), d
        assert d['titulo'] == paginas[0]['titulo'] and d['empresa'] == 'Planta Ejemplo'
        print('OK envío completo: pieza, consentimiento, página y título correctos')
        assert not errores, errores; print('OK sin errores de JavaScript')
        ctx.close()
        # 3. Capturas de escritorio: una pieza técnica, una de trayectoria y el aviso
        ctx = nav.new_context(viewport={'width': 1280, 'height': 900})
        ctx.route('**/assets/config.js*', lambda r: r.fulfill(content_type='application/javascript', body=f'window.LANDING_CONFIG={{endpoint:"http://127.0.0.1:{API}/"}};'))
        pg = ctx.new_page()
        tray = next(p for p in paginas if p['trayectoria'])
        for nombre, ruta in (('escritorio_tecnica.png', f'p/{slug}/'), ('escritorio_trayectoria.png', f'p/{tray["slug"]}/'), ('aviso.png', 'aviso-de-privacidad/'), ('portada.png', '')):
            pg.goto(f'http://127.0.0.1:{WEB}/landing/{ruta}'); pg.screenshot(path=str(SAL / nombre), full_page=True)
        # 4. Todas las páginas cargan su imagen
        rotas = []
        for p in paginas:
            pg.goto(f'http://127.0.0.1:{WEB}/landing/p/{p["slug"]}/')
            if not pg.evaluate("document.querySelector('.figura img').naturalWidth > 0"): rotas.append(p['slug'])
        assert not rotas, rotas; print(f'OK las {len(paginas)} páginas cargan su imagen')
        nav.close()

if __name__ == '__main__':
    main()
