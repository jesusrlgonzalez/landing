/**
 * Recibe los formularios de las páginas de aterrizaje y guarda cada contacto
 * en la hoja «Contactos desde publicaciones» de Google Drive.
 * Autor: Jesús R. L. González
 *
 * Implementación: ver README.md del repositorio (paso 2).
 */
var CONFIG = {
  HOJA_ID: '1rK-t7Kfp5eEl2QEu2B278padnZvMgZpant5x2HdKIXs',
  PESTANA: 'Contactos',
  ORIGEN_PERMITIDO: 'https://jesusrlgonzalez.github.io/landing/',
  CORREO_AVISOS: 'jesus.rl.gonzalez@outlook.com',   // recibe un aviso con cada contacto nuevo
  NOMBRE_REMITENTE: 'Jesús R. L. González',
  CONFIRMAR_AL_VISITANTE: true,    // correo de confirmación a quien deja sus datos (las respuestas llegan a CORREO_AVISOS)
  ESPERA_MISMO_CORREO_SEG: 60,     // evita envíos repetidos del mismo correo
  AVISO_URL: 'https://jesusrlgonzalez.github.io/landing/aviso-de-privacidad/',
  LINKEDIN: 'https://www.linkedin.com/in/jesus-r-l-gonzalez/'
};

var LIMITES = { nombre: 120, correo: 254, empresa: 150, puesto: 120, interes: 80, mensaje: 1000, titulo: 200, pieza: 80, version_aviso: 20, pagina: 300 };

function doGet() {
  return responder_({ ok: true, servicio: 'contactos-landing' });
}

function doPost(e) {
  try {
    var d = JSON.parse((e && e.postData && e.postData.contents) || '{}');
    if (d.sitio_web) return responder_({ ok: true });               // robot: se descarta sin guardar
    var limpio = validar_(d);
    if (!limpio.ok) return responder_({ ok: false, error: limpio.error });
    var x = limpio.datos;

    var cache = CacheService.getScriptCache();
    var clave = 'c_' + Utilities.base64EncodeWebSafe(x.correo + '|' + x.pieza);
    if (cache.get(clave)) return responder_({ ok: true, repetido: true });

    var lock = LockService.getScriptLock();
    lock.waitLock(10000);
    try {
      SpreadsheetApp.openById(CONFIG.HOJA_ID).getSheetByName(CONFIG.PESTANA).appendRow([
        new Date(), x.pieza, x.titulo, x.nombre, x.correo, x.empresa, x.puesto, x.interes, x.mensaje,
        x.acepta_aviso, x.acepta_novedades, x.version_aviso, x.pagina, 'Nuevo', ''
      ]);
    } finally {
      lock.releaseLock();
    }
    cache.put(clave, '1', CONFIG.ESPERA_MISMO_CORREO_SEG);

    MailApp.sendEmail({
      to: CONFIG.CORREO_AVISOS,
      replyTo: x.correo,
      name: 'Formulario de publicaciones',
      subject: 'Nuevo contacto: ' + x.titulo,
      body: x.nombre + ' (' + x.correo + ')\nEmpresa: ' + (x.empresa || '—') + '\nPuesto: ' + (x.puesto || '—') +
        '\nInterés: ' + x.interes + '\nMensaje: ' + (x.mensaje || '—') + '\nAcepta novedades: ' + x.acepta_novedades +
        '\nPágina: ' + x.pagina + '\n\nResponde a este correo para escribirle directamente.'
    });
    if (CONFIG.CONFIRMAR_AL_VISITANTE) {
      MailApp.sendEmail({
        to: x.correo,
        replyTo: CONFIG.CORREO_AVISOS,
        name: CONFIG.NOMBRE_REMITENTE,
        subject: 'Recibí tus datos · ' + x.titulo,
        body: 'Hola ' + x.nombre.split(' ')[0] + ':\n\n' +
          'Gracias por dejar tus datos en la página de «' + x.titulo + '». Revisaré tu mensaje y te escribiré personalmente.\n\n' +
          'Si quieres añadir algo, responde a este correo.\n\n' +
          CONFIG.NOMBRE_REMITENTE + '\nCiencia de datos aplicada a calidad y manufactura\n' + CONFIG.LINKEDIN + '\n\n' +
          'Aviso de privacidad: ' + CONFIG.AVISO_URL
      });
    }
    return responder_({ ok: true });
  } catch (err) {
    return responder_({ ok: false, error: 'No se pudo procesar la solicitud.' });
  }
}

function validar_(d) {
  var x = {};
  Object.keys(LIMITES).forEach(function (k) { x[k] = recortar_(d[k], LIMITES[k]); });
  x.acepta_aviso = d.acepta_aviso === 'Sí' ? 'Sí' : 'No';
  x.acepta_novedades = d.acepta_novedades === 'Sí' ? 'Sí' : 'No';
  if (x.acepta_aviso !== 'Sí') return { ok: false, error: 'Es necesario aceptar el aviso de privacidad.' };
  if (!/^[a-z0-9-]{3,80}$/.test(x.pieza)) return { ok: false, error: 'Página no válida.' };
  if (x.pagina.indexOf(CONFIG.ORIGEN_PERMITIDO) !== 0) return { ok: false, error: 'Origen no permitido.' };
  if (x.nombre.length < 2) return { ok: false, error: 'Escribe tu nombre.' };
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(x.correo)) return { ok: false, error: 'Revisa tu correo.' };
  if (!x.interes) return { ok: false, error: 'Elige tu interés.' };
  Object.keys(x).forEach(function (k) { x[k] = sinFormula_(x[k]); });
  return { ok: true, datos: x };
}

function recortar_(v, n) {
  return String(v == null ? '' : v).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, '').trim().slice(0, n);
}

// Evita que un texto que empieza por = + - @ se interprete como fórmula en la hoja.
function sinFormula_(v) {
  return /^[=+\-@]/.test(v) ? "'" + v : v;
}

function responder_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
