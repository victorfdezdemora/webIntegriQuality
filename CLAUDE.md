# Web comercial de IntegriQuality

Sitio estático (HTML + `styles.css` + `main.js`) publicado con GitHub Pages desde `main`. La web es solo informativa: su fin es que posibles clientes soliciten información.

## Qué se genera y qué se escribe a mano

Los módulos se escriben **solo** en `modulos.json`. Después se ejecuta `python3 build.py`, que regenera:

- el índice y las fichas de `modulos.html` (entre `<!-- MODULOS:INDICE:...-->` y `<!-- MODULOS:FICHAS:...-->`)
- las casillas «Módulos de interés» del formulario de `contacto.html` (entre `<!-- MODULOS:CONTACTO:...-->`)

`python3 build.py --check` valida el JSON sin escribir nada. Si falla, no se sube nada.

Campos de cada módulo: `id`, `nombre`, `icono` (clave de `ICONOS` en `build.py`; `generico` si no hay otro), `estados` (`ok` = Disponible, `custom` = A medida, `dev` = En desarrollo), `resumen`, `descripcion` y `funciones` (ficha).

La página de Inicio **no** lista los módulos: solo enlaza a `modulos.html`. No volver a duplicar el listado.

## Mantener la web al día con la app

El agente diario no solo actualiza los módulos: revisa también que los textos de `index.html`, `como-funciona.html` y `personalizacion.html` sigan siendo ciertos respecto a `main` de la app, y los corrige con lenguaje comercial si han quedado desfasados. Ejemplos de lo que debe vigilar:

- Roles: no hay roles fijos. Cada empresa crea los suyos y da permisos de ver, crear o modificar por módulo. No volver a hablar de «administrador y empleado» como los únicos roles.
- Acceso desde el móvil: qué pantallas hay en móvil.
- Doble verificación, avisos, notificaciones, foto de perfil, búsqueda y cualquier otra capacidad que cambie lo que dicen esas páginas.
- Cifras o listas de módulos citadas en frases sueltas.

## Imágenes y maquetas

- **No se publican capturas, maquetas ni ilustraciones de pantallas de la app**: las que existían eran inventadas y daban a entender un aspecto que la app no tiene. No añadir ninguna, ni dibujada con CSS ni en imagen.
- Solo se publicarán capturas reales cuando Victor las aporte y las pida expresamente.

## Qué puede escribir el agente diario

- `modulos.json` y el resultado de `build.py` en `modulos.html` y `contacto.html`.
- Los textos (no la estructura, el CSS ni los enlaces) de `index.html`, `como-funciona.html` y `personalizacion.html`, solo para corregir lo que ya no es cierto o para reflejar algo nuevo y relevante de la app.
- Lenguaje comercial: qué resuelve cada cosa y para qué negocio sirve. La app vale para cualquier negocio (bar, taller, oficina, fábrica), no solo para empresas con ISO.
- Un módulo solo pasa a `ok` si ya está mezclado en `main` de la app y funciona. Si está a medias, `dev`; si no está mezclado, no aparece.

## Qué no puede escribir nunca

- Precios, cuotas, presupuestos ni importes.
- Nombres de clientes ni datos de terceros.
- Stack, endpoints, estructura de base de datos, infraestructura, seguridad interna o nombres de proveedores técnicos.
- Promesas legales o de certificación («cumple…», «garantiza…», «certificado…»). Usar «te ayuda a…».
- Planes futuros que no estén en `main`.
- Enlaces a una demo mientras Victor no lo pida.

`build.py` rechaza varios de estos casos en los módulos, pero no sustituye al criterio: ante la duda, no publicar.

## Qué no se toca

- Páginas legales (`aviso-legal`, `privacidad`, `condiciones`, `cookies`, `encargado-tratamiento`) y `404.html`: son borradores con `noindex`.
- `styles.css`, `main.js`, `demo.html` y la estructura del formulario de `contacto.html` (solo se regeneran sus casillas).
- Los enlaces del menú y del pie.

## Reglas de subida

- Hacer commit solo si hay cambios reales (nada de commits vacíos).
- Si el cambio toca más de 3 módulos, toca textos de páginas distintas a `modulos.json` o el diff supera unas 150 líneas, abrir una pull request en vez de subir a `main`.
- Mensaje de commit: `web: actualiza módulos (<resumen corto>)`, o `web: actualiza contenido (<resumen corto>)` si también cambian textos de otras páginas.
