# Web comercial de IntegriQuality

Sitio estático (HTML + `styles.css` + `main.js`) publicado con GitHub Pages desde `main`.

## Cómo se actualizan los módulos

Los módulos se escriben **solo** en `modulos.json`. Después se ejecuta `python3 build.py`, que regenera:

- las tarjetas de `index.html` (entre `<!-- MODULOS:TARJETAS:INICIO/FIN -->`)
- el índice y las fichas de `modulos.html` (entre `<!-- MODULOS:INDICE:...-->` y `<!-- MODULOS:FICHAS:...-->`)

`python3 build.py --check` valida el JSON sin escribir nada. Si falla, no se sube nada.

Campos de cada módulo: `id`, `nombre`, `icono` (clave de `ICONOS` en `build.py`; `generico` si no hay otro), `estados` (`ok` = Disponible, `custom` = A medida, `dev` = En desarrollo), `resumen` (tarjeta del inicio), `descripcion` y `funciones` (ficha). `ancho` y `maqueta` solo los llevan Fichaje, Ausencias y Notificaciones: no tocarlos.

## Qué puede escribir el agente diario

- Solo `modulos.json` (y el resultado de `build.py` en `index.html` y `modulos.html`).
- Lenguaje comercial: qué resuelve el módulo y para qué negocio sirve, sin tecnicismos. La app vale para cualquier negocio (bar, taller, oficina, fábrica), no solo para empresas con ISO.
- Un módulo solo pasa a `ok` si ya está mezclado en `main` de la app y funciona. Si está a medias, `dev`; si no está mezclado, no aparece.

## Qué no puede escribir nunca

- Precios, cuotas, presupuestos ni importes.
- Nombres de clientes ni datos de terceros.
- Stack, endpoints, estructura de base de datos, infraestructura, seguridad interna o nombres de proveedores técnicos.
- Promesas legales o de certificación («cumple…», «garantiza…», «certificado…»). Usar «te ayuda a…».
- Planes futuros que no estén en `main`.

`build.py` rechaza varios de estos casos, pero no sustituye al criterio: ante la duda, no publicar.

## Qué no se toca

- Páginas legales (`aviso-legal`, `privacidad`, `condiciones`, `cookies`, `encargado-tratamiento`) y `404.html`: son borradores con `noindex`.
- `styles.css`, `main.js`, `contacto.html`, `demo.html`, `personalizacion.html`, `como-funciona.html`.

## Reglas de subida

- Hacer commit solo si hay cambios reales (nada de commits vacíos).
- Si el cambio toca más de 3 módulos o el diff supera unas 150 líneas, abrir una pull request en vez de subir a `main`.
- Mensaje de commit: `web: actualiza módulos (<resumen corto>)`.
