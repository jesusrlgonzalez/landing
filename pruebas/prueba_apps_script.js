// Ejecuta apps-script/Codigo.gs con servicios de Google simulados.  Uso: node pruebas/prueba_apps_script.js
const fs = require('fs'); const path = require('path'); const vm = require('vm'); const assert = require('assert');
const codigo = fs.readFileSync(path.join(__dirname, '..', 'apps-script', 'Codigo.gs'), 'utf8');

function entorno() {
  const filas = [], correos = [], cache = {};
  const ctx = {
    filas, correos, JSON, Date, Object, String,
    SpreadsheetApp: { openById: () => ({ getSheetByName: () => ({ appendRow: (r) => filas.push(r) }) }) },
    LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
    CacheService: { getScriptCache: () => ({ get: (k) => cache[k] || null, put: (k, v) => { cache[k] = v; } }) },
    Utilities: { base64EncodeWebSafe: (s) => Buffer.from(s).toString('base64') },
    MailApp: { sendEmail: (m) => correos.push(m) },
    Session: { getEffectiveUser: () => ({ getEmail: () => 'propietario@example.com' }) },
    ContentService: { MimeType: { JSON: 'json' }, createTextOutput: (t) => ({ setMimeType: () => ({ texto: t }) }) },
  };
  vm.createContext(ctx); vm.runInContext(codigo, ctx); return ctx;
}
const post = (ctx, d) => JSON.parse(ctx.doPost({ postData: { contents: JSON.stringify(d) } }).texto);
const base = { pieza: 'revisar-tambien-lo-que-el-modelo-acepta', titulo: 'Revisar también lo que el modelo acepta', nombre: 'Ana Pérez',
  correo: 'ana@empresa.mx', empresa: 'Planta Ejemplo', puesto: 'Calidad', interes: 'Probar la primera versión con mis datos',
  mensaje: 'Hola', acepta_aviso: 'Sí', acepta_novedades: 'No', version_aviso: '2026-12-02',
  pagina: 'https://jesusrlgonzalez.github.io/landing/p/revisar-tambien-lo-que-el-modelo-acepta/', sitio_web: '' };

let c = entorno(); let r = post(c, base);
assert.strictEqual(r.ok, true); assert.strictEqual(c.filas.length, 1); assert.strictEqual(c.filas[0].length, 15);
assert.strictEqual(c.filas[0][1], base.pieza); assert.strictEqual(c.filas[0][13], 'Nuevo'); assert.strictEqual(c.correos.length, 2);
assert.strictEqual(c.correos[0].to, 'jesus.rl.gonzalez@outlook.com'); assert.strictEqual(c.correos[0].replyTo, base.correo);
assert.strictEqual(c.correos[1].to, base.correo); assert.strictEqual(c.correos[1].replyTo, 'jesus.rl.gonzalez@outlook.com'); assert.ok(c.correos[1].body.startsWith('Hola Ana:'));
console.log('OK guarda una fila, te avisa en Outlook y confirma al visitante con respuesta a tu Outlook');

r = post(c, base); assert.strictEqual(r.ok, true); assert.strictEqual(c.filas.length, 1); assert.strictEqual(c.correos.length, 2);
console.log('OK ignora el envío repetido del mismo correo en la misma página');

c = entorno(); r = post(c, Object.assign({}, base, { sitio_web: 'http://spam' })); assert.strictEqual(r.ok, true); assert.strictEqual(c.filas.length, 0);
console.log('OK descarta envíos con el campo trampa lleno');

c = entorno(); r = post(c, Object.assign({}, base, { acepta_aviso: 'No' })); assert.strictEqual(r.ok, false); assert.strictEqual(c.filas.length, 0);
console.log('OK rechaza sin aceptación del aviso');

c = entorno(); r = post(c, Object.assign({}, base, { correo: 'no-es-correo' })); assert.strictEqual(r.ok, false);
console.log('OK rechaza un correo inválido');

c = entorno(); r = post(c, Object.assign({}, base, { pagina: 'https://otro-sitio.com/x' })); assert.strictEqual(r.ok, false);
console.log('OK rechaza un origen distinto del sitio');

c = entorno(); r = post(c, Object.assign({}, base, { empresa: '=HYPERLINK("http://x")', mensaje: 'x'.repeat(5000) }));
assert.strictEqual(r.ok, true); assert.ok(c.filas[0][5].startsWith("'=")); assert.strictEqual(c.filas[0][8].length, 1000);
console.log('OK neutraliza fórmulas y recorta textos largos');

c = entorno(); r = JSON.parse(c.doPost({ postData: { contents: '{roto' } }).texto); assert.strictEqual(r.ok, false);
console.log('OK responde con error controlado ante datos dañados');
