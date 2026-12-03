# Web comercial de IntegriQuality

Sitio estático (HTML + `styles.css` + `main.js`) publicado con GitHub Pages desde `main`. Se sirve en el dominio propio https://integriquality.com/ (archivo `CNAME`): todas las URL absolutas (`canonical`, `og:url`, `og:image`, `sitemap.xml` y `robots.txt`) usan ese dominio, nunca el de github.io. La web es solo informativa: su fin es que posibles clientes soliciten información.

## Qué se genera y qué se escribe a mano

Los módulos se escriben **solo** en `modulos.json`. Después se ejecuta `python3 build.py`, que regenera:

- el índice y las fichas de `modulos.html` (entre `<!-- MODULOS:INDICE:...-->` y `<!-- MODULOS:FICHAS:...-->`)
- las casillas «Módulos de interés» del formulario de `contacto.html` (entre `<!-- MODULOS:CONTACTO:...-->`)

`python3 build.py --check` valida el JSON sin escribir nada. Si falla, no se sube nada.

Campos de cada módulo: `id`, `nombre`, `icono` (clave de `ICONOS` en `build.py`; `generico` si no hay otro), `grupo` (uno de `GRUPOS` en `build.py`: Personas, Calidad, Operaciones o Administración, como las secciones del menú de la app; agrupa las casillas del formulario de contacto), `estados` (`ok` = Disponible, `custom` = A medida, `dev` = En desarrollo), `resumen`, `descripcion` y `funciones` (ficha).

La página de Inicio **no** lista los módulos: solo enlaza a `modulos.html`. No volver a duplicar el listado.

## Mantener la web al día con la app

El agente diario no solo actualiza los módulos: revisa también que los textos de `index.html`, `como-funciona.html` y `personalizacion.html` sigan siendo ciertos respecto a `main` de la app, y los corrige con lenguaje comercial si han quedado desfasados. Ejemplos de lo que debe vigilar:

- Roles: no hay roles fijos. Cada empresa crea los suyos y da permisos de ver, crear o modificar por módulo. No volver a hablar de «administrador y empleado» como los únicos roles.
- Acceso desde el móvil: qué pantallas hay en móvil.
- Doble verificación, avisos, notificaciones, foto de perfil, búsqueda y cualquier otra capacidad que cambie lo que dicen esas páginas.
- Cifras o listas de módulos citadas en frases sueltas.

## Imágenes y maquetas

- **Solo hay capturas reales de la app**, aportadas por Victor y guardadas en `img/` (`app-inicio`, `app-nc`, `app-acciones`, `app-objetivos`, `app-turnos`, `app-permisos`, `app-movil`, en WebP). Se hicieron con datos de ejemplo (no hay datos de clientes ni de personas reales) y llevan el pie «Datos de ejemplo».
- **El agente no crea, sustituye ni retoca imágenes**, ni dibuja pantallas con CSS o ilustraciones que aparenten ser la app. Las capturas nuevas las aporta y pide Victor.
- Si la app cambia de aspecto o de contenido de forma visible (menú, pantallas retratadas, colores), el agente **no toca las imágenes**: lo anota en la descripción de la PR para que Victor decida si rehace las capturas.
- Toda captura nueva lleva `alt` descriptivo, `width` y `height`, y `loading="lazy"` salvo la del primer pantallazo.

## Qué puede escribir el agente diario

- `modulos.json` y el resultado de `build.py` en `modulos.html` y `contacto.html`.
- Los textos (no la estructura, el CSS ni los enlaces) de `index.html`, `como-funciona.html` y `personalizacion.html`, solo para corregir lo que ya no es cierto o para reflejar algo nuevo y relevante de la app.
- Lenguaje comercial: qué resuelve cada cosa y para qué negocio sirve. La app vale para cualquier negocio (bar, taller, oficina, fábrica), no solo para empresas con ISO.
- Un módulo solo pasa a `ok` si ya está mezclado en `main` de la app y funciona. Si está a medias, `dev`; si no está mezclado, no aparece.
- **Si un módulo de `modulos.json` ya no existe en `main` de la app (o nunca existió), se elimina del JSON**, se ejecuta `build.py` y se revisan los textos de `index.html`, `como-funciona.html` y `personalizacion.html` por si lo citan. Al abrir la PR se avisa de qué módulos se han retirado y por qué.

## Qué no puede escribir nunca

- Precios, cuotas, presupuestos ni importes.
- Nombres de clientes ni datos de terceros.
- Stack, endpoints, estructura de base de datos, infraestructura, seguridad interna o nombres de proveedores técnicos.
- Promesas legales o de certificación («cumple…», «garantiza…», «certificado…»). Usar «te ayuda a…».
- Planes futuros que no estén en `main`.
- Enlaces a una demo mientras Victor no lo pida.

`build.py` rechaza varios de estos casos en los módulos, pero no sustituye al criterio: ante la duda, no publicar.

## Qué no se toca

- Páginas legales (`aviso-legal`, `privacidad`, `condiciones`, `cookies`, `encargado-tratamiento`): son contenido revisado y publicado (indexable); el agente no las modifica nunca.
- `404.html`: lleva `noindex` y tampoco se toca.
- `styles.css`, `main.js`, `demo.html` y la estructura del formulario de `contacto.html` (solo se regeneran sus casillas).
- Los enlaces del menú y del pie.

## Reglas de subida

- Hacer commit solo si hay cambios reales (nada de commits vacíos).
- Si el cambio toca más de 3 módulos, toca textos de páginas distintas a `modulos.json` o el diff supera unas 150 líneas, abrir una pull request en vez de subir a `main`.
- Mensaje de commit: `web: actualiza módulos (<resumen corto>)`, o `web: actualiza contenido (<resumen corto>)` si también cambian textos de otras páginas.
