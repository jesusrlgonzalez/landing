# Páginas de aterrizaje de mis publicaciones

Cada publicación de LinkedIn enlaza a su propia página: qué muestra el caso, sus límites, la demo y un formulario para dejar datos de contacto. Los contactos se guardan en una hoja de Google Drive.

Sitio: https://jesusrlgonzalez.github.io/landing/ · Autor: Jesús R. L. González

## Cómo funciona

```
Publicación en LinkedIn ──► p/<página>/  (GitHub Pages)
                               │ formulario
                               ▼
                 Google Apps Script (apps-script/Codigo.gs)
                               │
                               ▼
        Google Drive · «Contactos desde publicaciones» · pestaña Contactos
```

- Con cada contacto: una fila nueva en la hoja, un aviso a jesus.rl.gonzalez@outlook.com (al responderlo le escribes directamente al visitante) y un correo de confirmación para el visitante (sus respuestas llegan a tu Outlook).
- No usa cookies ni analítica.
- El formulario queda desactivado mientras falten la dirección del script o los datos del aviso de privacidad.
- Protecciones: campo trampa contra robots, tiempo mínimo de llenado, validación en el servidor, origen permitido, bloqueo de envíos repetidos y neutralización de fórmulas en la hoja.

## Activación (una sola vez)

1. **Completa el aviso de privacidad.** En `fuente/sitio.json`, llena `aviso.domicilio` y `aviso.correo` y ejecuta `python build.py`.
2. **Implementa el script de Google.**
   1. Entra a https://script.google.com y crea un proyecto nuevo.
   2. Pega el contenido de `apps-script/Codigo.gs`.
   3. Ve a Implementar → Nueva implementación → Aplicación web. Elige «Ejecutar como: yo» y «Quién tiene acceso: cualquier usuario».
   4. Autoriza el acceso y copia la dirección que termina en `/exec`.
   5. Pega esa dirección en `assets/config.js`.
3. **Activa GitHub Pages** si no está activo: Settings → Pages → «Deploy from a branch» → `main` / raíz.

## Formulario apagado o encendido

`formulario_activo` en `fuente/sitio.json` decide cómo se recibe el contacto:

- `false` (actual): el sitio no pide datos. Muestra correo y LinkedIn, y un aviso breve sin domicilio.
- `true`: vuelve el formulario. Antes hay que llenar `aviso.responsable` y `aviso.domicilio`; sin ellos queda desactivado.

## Productos y servicios

La vitrina está en `productos/` y su texto en `fuente/productos.json`. Los seis casos públicos enlazan aquí. Cambia `estado` solo cuando haya evidencia.

## Uso diario

- **Al publicar una pieza en LinkedIn**, añade el nombre de su página a `publicadas` en `fuente/sitio.json` y ejecuta `python build.py`. Así la página aparece en la portada y deja de tener `noindex`.
- **Cuando publiques el repositorio `analitica-industrial-ejemplos`**, pon `repo_ejemplos_publicado: true` y vuelve a generar el sitio.
- **Para regenerar las imágenes desde el paquete de publicaciones:** `python build.py --importar-arte RUTA_DEL_PAQUETE`.

## Páginas de solución

Cada caso de LinkedIn tiene su página en `soluciones/<página>/`. El texto está en `fuente/soluciones.json`. Mientras una página no figure en `soluciones_publicadas` (`fuente/sitio.json`), lleva `noindex`.

## Pruebas

```bash
node pruebas/prueba_apps_script.js     # lógica del script con servicios simulados (8 pruebas)
python pruebas/prueba_formulario.py    # envío completo en Chrome sin interfaz contra un receptor simulado
```

## Estructura

| Ruta | Contenido |
|---|---|
| `fuente/sitio.json` | Autor, enlaces, aviso de privacidad y páginas ya publicadas |
| `fuente/paginas.json` | Una entrada por publicación (texto, demo, código y llamada a la acción) |
| `build.py` | Genera `index.html`, `p/<página>/` y `aviso-de-privacidad/` |
| `assets/` | Estilos, formulario, configuración e imágenes |
| `apps-script/` | Script que guarda los contactos en Drive |
| `pruebas/` | Pruebas automáticas |
