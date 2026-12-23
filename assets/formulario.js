(function () {
  'use strict';
  var cfg = window.LANDING_CONFIG || {};
  var form = document.getElementById('form-contacto');
  if (!form) return;
  var estado = document.getElementById('estado-form');
  var boton = form.querySelector('button[type=submit]');
  var inicio = Date.now();
  var linkedin = form.getAttribute('data-linkedin');

  function mostrar(texto, esError) {
    estado.hidden = false;
    estado.className = 'estado' + (esError ? ' error' : '');
    estado.textContent = texto;
  }

  var activo = Boolean(cfg.endpoint) && form.getAttribute('data-aviso-completo') === 'si';
  if (!activo) {
    Array.prototype.forEach.call(form.elements, function (el) { el.disabled = true; });
    form.classList.add('inactivo');
    mostrar('El formulario se activará muy pronto. Mientras tanto, puedes escribirme por LinkedIn.', false);
    return;
  }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    if (!form.reportValidity()) return;
    var v = function (n) { return (form.elements[n] && form.elements[n].value || '').trim(); };
    if (v('sitio_web')) return;                                   // campo trampa para robots
    if (Date.now() - inicio < 3000) { mostrar('Revisa tus datos y vuelve a enviar.', true); return; }
    var datos = {
      pieza: v('pieza'), titulo: v('titulo'), nombre: v('nombre'), correo: v('correo'),
      empresa: v('empresa'), puesto: v('puesto'), interes: v('interes'), mensaje: v('mensaje'),
      acepta_aviso: form.elements.acepta_aviso.checked ? 'Sí' : 'No',
      acepta_novedades: form.elements.acepta_novedades.checked ? 'Sí' : 'No',
      version_aviso: v('version_aviso'), pagina: location.origin + location.pathname, sitio_web: ''
    };
    boton.disabled = true;
    mostrar('Enviando…', false);
    fetch(cfg.endpoint, { method: 'POST', body: JSON.stringify(datos) })
      .then(function (r) { return r.json(); })
      .then(function (r) {
        if (!r || !r.ok) throw new Error((r && r.error) || 'error');
        var g = document.createElement('div');
        g.className = 'gracias'; g.setAttribute('role', 'status'); g.tabIndex = -1;
        g.innerHTML = '<h2>Gracias, ' + escapar(datos.nombre.split(' ')[0]) + '.</h2><p>Recibí tus datos y te escribiré al correo que indicaste.</p>';
        form.replaceWith(g); estado.hidden = true; g.focus();
      })
      .catch(function () {
        boton.disabled = false;
        mostrar('No se pudo enviar. Inténtalo de nuevo en unos minutos o escríbeme por LinkedIn: ' + linkedin, true);
      });
  });

  function escapar(t) {
    return String(t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; });
  }
})();
