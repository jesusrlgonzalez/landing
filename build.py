"""Genera el sitio estático de páginas de aterrizaje (GitHub Pages).

Uso:
  python build.py                               # genera index.html, p/<página>/ y aviso-de-privacidad/
  python build.py --importar-arte RUTA_PAQUETE  # además copia el arte de cada publicación a assets/img/
  python build.py --sitio otro.json --salida dir  (para pruebas)
Fuente: fuente/sitio.json y fuente/paginas.json.  Autor: Jesús R. L. González
"""
import argparse, html, json, shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
import hashlib
# Marca de versión de los recursos: cambia cuando cambian, para que el navegador no use una copia antigua.
VERSION = hashlib.sha256(b''.join((RAIZ / 'assets' / f).read_bytes() for f in ('config.js', 'formulario.js', 'estilos.css'))).hexdigest()[:10]
E = lambda t: html.escape(str(t), quote=True)

INTERES_TECNICO = ['Probar la primera versión con mis datos', 'Tengo una vacante o un proceso de selección', 'Colaborar en un proyecto', 'Otro']
INTERES_TRAYECTORIA = ['Tengo una vacante o un proceso de selección', 'Conversación profesional', 'Colaborar en un proyecto', 'Otro']
COMPETENCIAS = {
 'Steel Plates': ['Contrato de datos y validación de esquema', 'Evaluación única en un conjunto independiente (macro-F1 0.815)', 'Análisis de errores y política de revisión humana', 'Conciliación de Power BI con Python', 'Exportación a ONNX con equivalencia verificada'],
 'C-MAPSS': ['Análisis de supervivencia (Weibull AFT y Cox)', 'Validación sin fuga temporal, con prueba automática', 'Comparación de políticas de mantenimiento por costo', 'MVP que convierte órdenes de trabajo en una lista semanal'],
 'APS': ['Clasificación con costos asimétricos', 'Calibración isotónica y análisis de incertidumbre', 'Pruebas de estrés y monitoreo', 'Datos reales del reto Scania (IDA 2016)'],
 'SECOM': ['Dictamen de viabilidad basado en evidencia', 'Monitoreo de deriva (PSI) en un servicio', 'Estabilidad de explicaciones (SHAP)', 'Datos reales de semiconductores (UCI)'],
 'Scrap & COPQ': ['Costo de la mala calidad y Pareto por costo', 'Cartas p′ de Laney', 'Modelo validado fuera de muestra', 'SQL portable (DuckDB y PostgreSQL)', 'Procesamiento en el navegador, sin enviar datos'],
 'Predix': ['Pronóstico con demanda censurada (binomial negativa)', 'Simulación de políticas de inventario', 'App de campo que funciona sin conexión'],
 'Metodología independiente': ['Razonamiento estadístico y de operaciones', 'Ejemplos pequeños, reproducibles y con prueba automática'],
}
DISPONIBILIDAD = 'Busco incorporarme a un equipo de ciencia de datos, analítica industrial, calidad u operaciones. Vivo en Tlaxcala y puedo trabajar de forma presencial, híbrida o remota.'

def bloque_reclutador(s, competencias):
    lista = ''.join(f'<li>{E(c)}</li>' for c in competencias)
    demuestra = f'<p><strong>Qué demuestra este caso:</strong></p><ul>{lista}</ul>' if competencias else ''
    return f"""<section class="tarjeta reclutador"><h2>Para equipos de contratación</h2>{demuestra}<p>{E(DISPONIBILIDAD)}</p>
<div class="enlaces"><a class="boton secundario" href="{E(s['linkedin'])}" rel="noopener">Ver mi perfil completo</a><a class="boton secundario" href="#t-form">Proponer una conversación</a></div></section>"""

def aviso_completo(s):
    a = s['aviso']; return bool(a['responsable'] and a['domicilio'] and a['correo'])

def plantilla(s, titulo, descripcion, cuerpo, ruta_rel, imagen='', indexar=True):
    b = s['ruta_base']; url = s['url_base'] + ruta_rel
    og_img = f'<meta property="og:image" content="{E(s["url_base"] + imagen)}">' if imagen else ''
    robots = '' if indexar else '<meta name="robots" content="noindex">'
    return f"""<!DOCTYPE html>
<html lang="es-MX">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titulo)} · {E(s['autor'])}</title>
<meta name="description" content="{E(descripcion)}">
<meta name="author" content="{E(s['autor'])}">
{robots}
<link rel="canonical" href="{E(url)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(titulo)}">
<meta property="og:description" content="{E(descripcion)}">
<meta property="og:url" content="{E(url)}">
{og_img}
<link rel="stylesheet" href="{b}assets/estilos.css?v={VERSION}">
</head>
<body>
<header class="barra"><div class="contenido"><a class="nombre" href="{b}">{E(s['autor'])}</a><span class="titular">{E(s['titular'])}</span></div></header>
<main>
{cuerpo}
</main>
<footer><div class="contenido"><span>© 2026 {E(s['autor'])}</span><span><a href="{b}aviso-de-privacidad/">Aviso de privacidad</a> · <a href="{E(s['linkedin'])}" rel="noopener">LinkedIn</a> · <a href="{E(s['github'])}" rel="noopener">GitHub</a></span></div></footer>
<script src="{b}assets/config.js?v={VERSION}"></script>
<script src="{b}assets/formulario.js?v={VERSION}"></script>
</body>
</html>
"""

def formulario(s, pieza, titulo, intereses, titulo_form, intro):
    a = s['aviso']; b = s['ruta_base']
    opciones = '\n'.join(f'<option>{E(i)}</option>' for i in intereses)
    return f"""<section class="tarjeta" aria-labelledby="t-form">
<h2 id="t-form">{E(titulo_form)}</h2>
<p>{E(intro)}</p>
<form id="form-contacto" novalidate data-aviso-completo="{'si' if aviso_completo(s) else 'no'}" data-linkedin="{E(s['linkedin'])}">
<input type="hidden" name="pieza" value="{E(pieza)}">
<input type="hidden" name="titulo" value="{E(titulo)}">
<input type="hidden" name="version_aviso" value="{E(a['version'])}">
<div class="trampa" aria-hidden="true"><label for="sitio_web">No llenar</label><input type="text" id="sitio_web" name="sitio_web" tabindex="-1" autocomplete="off"></div>
<div class="campo"><label for="nombre">Nombre</label><input type="text" id="nombre" name="nombre" required minlength="2" maxlength="120" autocomplete="name"></div>
<div class="campo"><label for="correo">Correo</label><input type="email" id="correo" name="correo" required maxlength="254" autocomplete="email"></div>
<div class="campo"><label for="empresa">Empresa <span class="opcional">(opcional)</span></label><input type="text" id="empresa" name="empresa" maxlength="150" autocomplete="organization"></div>
<div class="campo"><label for="puesto">Puesto <span class="opcional">(opcional)</span></label><input type="text" id="puesto" name="puesto" maxlength="120" autocomplete="organization-title"></div>
<div class="campo"><label for="interes">¿Qué te interesa?</label><select id="interes" name="interes" required>
<option value="">Elige una opción</option>
{opciones}
</select></div>
<div class="campo"><label for="mensaje">Cuéntame tu caso <span class="opcional">(opcional, sin datos confidenciales)</span></label><textarea id="mensaje" name="mensaje" maxlength="1000"></textarea></div>
<label class="casilla"><input type="checkbox" id="acepta_aviso" name="acepta_aviso" required><span>He leído el <a href="{b}aviso-de-privacidad/">aviso de privacidad</a> y acepto que uses mis datos para responder a mi solicitud.</span></label>
<label class="casilla"><input type="checkbox" id="acepta_novedades" name="acepta_novedades"><span>También quiero recibir novedades sobre nuevas publicaciones y proyectos (opcional).</span></label>
<button class="boton" type="submit">Enviar mis datos</button>
<p class="nota">Solo pido lo necesario para escribirte. No compartas datos confidenciales de tu empresa en este formulario.</p>
</form>
<div id="estado-form" class="estado" role="status" aria-live="polite" hidden></div>
</section>"""

def pagina_publicacion(s, p):
    b = s['ruta_base']; img = f'assets/img/{p["slug"]}.webp'
    parrafos = '\n'.join(f'<p>{E(x)}</p>' for x in p['cuerpo'])
    limite = f'<p class="limite">{E(p["limite"])}</p>' if p['limite'] else ''
    codigo = p['codigo'] if p['codigo'] and (not p['codigo_requiere_repo_ejemplos'] or s['repo_ejemplos_publicado']) else ''
    if p['trayectoria']:
        etiqueta = 'Trayectoria profesional'
        accion = f"""<section class="tarjeta"><h2>Mi perfil completo</h2><p>Mi experiencia, formación y casos públicos están en LinkedIn y GitHub.</p>
<div class="enlaces"><a class="boton secundario" href="{E(s['linkedin'])}" rel="noopener">Ver mi perfil de LinkedIn</a><a class="boton secundario" href="{E(s['github'])}" rel="noopener">Ver mis casos en GitHub</a></div></section>"""
        form = formulario(s, p['slug'], p['titulo'], INTERES_TRAYECTORIA, 'Conversemos', 'Si tienes una vacante o trabajas en calidad, mantenimiento, operaciones o datos, déjame tus datos y te escribo.')
        accion += bloque_reclutador(s, [])
    else:
        etiqueta = f"{p['proyecto']} · {p['tipo_dato'].lower()}"
        botones = []
        if p['demo']: botones.append(f'<a class="boton" href="{E(p["demo"])}" rel="noopener">Abrir la demo</a>')
        if codigo: botones.append(f'<a class="boton secundario" href="{E(codigo)}" rel="noopener">Ver el código y sus límites</a>')
        if p['demo']:
            accion = f"""<section class="tarjeta"><h2>Pruébalo</h2><p>{E(p['demo_que'])}</p>
<div class="enlaces">{''.join(botones)}</div>
<p class="nota">La demo usa datos públicos, simulados o sintéticos. No es un resultado con un cliente.</p></section>"""
        elif codigo:
            accion = f"""<section class="tarjeta"><h2>El ejemplo, en código</h2><p>Es un ejemplo pequeño y reproducible, con su prueba automática.</p><div class="enlaces">{''.join(botones)}</div></section>"""
        else:
            accion = ''
        form = formulario(s, p['slug'], p['titulo'], INTERES_TECNICO, 'Pruébalo o conversemos', f'Si eres de una empresa, coordinamos una prueba de la primera versión {p["oferta"]}. Si reclutas, cuéntame la posición.')
        accion += bloque_reclutador(s, COMPETENCIAS.get(p['proyecto'], []))
    resumen_de = f'<p class="nota" lang="de"><strong>Auf Deutsch:</strong> {E(p["resumen_de"])}</p>' if p.get('resumen_de') else ''
    cuerpo = f"""<span class="etiqueta">{E(etiqueta)}</span>
<h1>{E(p['titulo'])}</h1>
<p class="gancho">{E(p['gancho'])}</p>
<p class="ir-form"><a class="boton" href="#t-form">Déjame tus datos</a></p>
<div class="rejilla">
<div>
<figure class="figura"><img src="{b}{img}" width="720" height="900" alt="{E(p['titulo'])}" loading="eager"></figure>
<section class="tarjeta"><h2>De qué trata</h2>{parrafos}{limite}<p class="pregunta">{E(p['pregunta'])}</p>{resumen_de}</section>
{accion}
</div>
<div>{form}</div>
</div>"""
    return plantilla(s, p['titulo'], p['gancho'], cuerpo, f'p/{p["slug"]}/', img, p['slug'] in s['publicadas'])

def portada(s, paginas):
    pub = [p for p in paginas if p['slug'] in s['publicadas']]
    lista = ''.join(f'<li><a href="{s["ruta_base"]}p/{p["slug"]}/">{E(p["titulo"])}</a></li>' for p in pub)
    bloque = f'<section class="tarjeta"><h2>Publicaciones</h2><ul class="lista-paginas">{lista}</ul></section>' if pub else ''
    cuerpo = f"""<span class="etiqueta">Calidad · mantenimiento · operaciones</span>
<h1>Datos de planta convertidos en decisiones con costo y límites declarados</h1>
<p class="gancho">Soy {E(s['autor'])}. Combino formación dual en manufactura en Alemania, el curso de Auditor Líder ISO 9001 y ciencia de datos aplicada a calidad y manufactura.</p>
<div class="rejilla"><div>
<section class="tarjeta"><h2>Qué encontrarás aquí</h2><p>Cada publicación de LinkedIn tiene su página: qué muestra el caso, sus límites, la demo y una forma de probar la primera versión con tus datos.</p>
<div class="enlaces"><a class="boton secundario" href="{E(s['linkedin'])}" rel="noopener">LinkedIn</a><a class="boton secundario" href="{E(s['github'])}" rel="noopener">GitHub</a></div></section>
{bloque}
{bloque_reclutador(s, ['Formación dual de 4 años en manufactura metalmecánica (IHK Regensburg)', 'Curso y examen de Auditor Líder ISO 9001:2015, certificado por CQI-IRCA (LRQA México, 2026)', 'Seis casos públicos con código, pruebas y límites declarados', 'Español nativo y alemán profesional'])}
</div><div>{formulario(s, 'general', 'Contacto general', INTERES_TECNICO, 'Escríbeme', 'Déjame tus datos y te respondo por correo.')}</div></div>"""
    return plantilla(s, 'Ciencia de datos para calidad y manufactura', 'Casos de datos para calidad, mantenimiento y operaciones, con demos y límites declarados.', cuerpo, '')

def aviso(s):
    a = s['aviso']
    if not aviso_completo(s):
        cuerpo = f"""<section class="aviso"><h1>Aviso de privacidad</h1><p>Este aviso se está completando. Mientras tanto, los formularios de este sitio están desactivados y no se recaba ningún dato personal.</p>
<p>Si quieres contactarme, escríbeme por <a href="{E(s['linkedin'])}" rel="noopener">LinkedIn</a>.</p></section>"""
        return plantilla(s, 'Aviso de privacidad', 'Aviso de privacidad del sitio.', cuerpo, 'aviso-de-privacidad/')
    cuerpo = f"""<section class="aviso">
<h1>Aviso de privacidad integral</h1>
<p class="nota">Versión {E(a['version'])}</p>
<h2>Responsable</h2>
<p>{E(a['responsable'])}, persona física, con domicilio en {E(a['domicilio'])}, es responsable del tratamiento de los datos personales que proporciones en este sitio. Contacto: <a href="mailto:{E(a['correo'])}">{E(a['correo'])}</a>.</p>
<h2>Datos que se recaban</h2>
<p>Nombre, correo electrónico y, si decides darlos, empresa, puesto, interés y el mensaje que escribas. No se solicitan datos personales sensibles. Te pido no incluir información confidencial de tu empresa.</p>
<h2>Finalidades</h2>
<p><strong>Necesarias:</strong> responder a tu solicitud y, si lo pides, coordinar contigo una prueba de la primera versión de un proyecto o una conversación profesional.</p>
<p><strong>Adicionales, solo con tu consentimiento:</strong> enviarte novedades sobre nuevas publicaciones y proyectos. Si no marcas la casilla correspondiente, tus datos no se usarán para esta finalidad. Puedes retirar tu consentimiento en cualquier momento escribiendo al correo de contacto.</p>
<h2>Dónde se guardan</h2>
<p>Los datos se registran en una hoja de cálculo de Google Drive de la cuenta del responsable, con acceso restringido, y se recibe un aviso con ellos en su buzón de correo. Google y Microsoft prestan esos servicios como proveedores. Al enviar el formulario recibirás un correo de confirmación. El sitio se aloja en GitHub Pages. Tus datos no se venden ni se transfieren a terceros.</p>
<h2>Conservación</h2>
<p>Los datos se conservan mientras atiendo tu solicitud y hasta {E(a['conservacion_meses'])} meses después del último contacto; después se eliminan.</p>
<h2>Tus derechos</h2>
<p>Puedes solicitar el acceso, la rectificación, la cancelación de tus datos u oponerte a su tratamiento (derechos ARCO), así como revocar tu consentimiento, enviando un correo a <a href="mailto:{E(a['correo'])}">{E(a['correo'])}</a> con tu nombre, el derecho que quieres ejercer y un medio para responderte. Atenderé tu solicitud en los plazos que establece la Ley Federal de Protección de Datos Personales en Posesión de los Particulares.</p>
<h2>Cookies y analítica</h2>
<p>Este sitio no usa cookies ni herramientas de analítica o rastreo.</p>
<h2>Cambios a este aviso</h2>
<p>Cualquier cambio se publicará en esta página con su fecha de versión.</p>
</section>"""
    return plantilla(s, 'Aviso de privacidad', 'Aviso de privacidad integral del sitio.', cuerpo, 'aviso-de-privacidad/')

def escribir(ruta, contenido):
    ruta.parent.mkdir(parents=True, exist_ok=True); ruta.write_text(contenido, encoding='utf-8')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sitio', default=str(RAIZ / 'fuente' / 'sitio.json'))
    ap.add_argument('--paginas', default=str(RAIZ / 'fuente' / 'paginas.json'))
    ap.add_argument('--salida', default=str(RAIZ))
    ap.add_argument('--importar-arte', default='')
    a = ap.parse_args()
    s = json.loads(Path(a.sitio).read_text(encoding='utf-8')); paginas = json.loads(Path(a.paginas).read_text(encoding='utf-8'))
    out = Path(a.salida)
    if a.importar_arte:   # RUTA del paquete de publicaciones: su índice privado dice qué arte va con cada página
        from PIL import Image
        (RAIZ / 'assets' / 'img').mkdir(parents=True, exist_ok=True)
        origen = {x['slug']: x['imagen_origen'] for x in json.loads((Path(a.importar_arte) / '99_reproducibilidad' / 'paginas_aterrizaje.json').read_text(encoding='utf-8'))}
        for p in paginas:
            im = Image.open(Path(a.importar_arte) / origen[p['slug']]).convert('RGB').resize((720, 900), Image.LANCZOS)
            im.save(RAIZ / 'assets' / 'img' / f'{p["slug"]}.webp', 'WEBP', quality=86, method=6)
    if out != RAIZ:
        shutil.copytree(RAIZ / 'assets', out / 'assets', dirs_exist_ok=True)
    if (out / 'p').exists(): shutil.rmtree(out / 'p')
    for p in paginas:
        assert (RAIZ / 'assets' / 'img' / f'{p["slug"]}.webp').exists(), p['slug']
        escribir(out / 'p' / p['slug'] / 'index.html', pagina_publicacion(s, p))
    escribir(out / 'index.html', portada(s, paginas))
    escribir(out / 'aviso-de-privacidad' / 'index.html', aviso(s))
    print(f'{len(paginas)} páginas · aviso completo: {aviso_completo(s)} · salida: {out}')

if __name__ == '__main__':
    main()
