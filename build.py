#!/usr/bin/env python3
"""Regenera las fichas de modulos.html y la lista de módulos del formulario de contacto.html a partir de modulos.json.

Uso:  python3 build.py            -> regenera las páginas
      python3 build.py --check    -> solo valida (no escribe nada)

Lo único que se edita a mano para cambiar los módulos es modulos.json.
Las zonas generadas (modulos.html y contacto.html) están entre las marcas <!-- MODULOS:...:INICIO --> y <!-- MODULOS:...:FIN -->.
"""
import html, json, re, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

ESTADOS = {"ok": "Disponible", "custom": "A medida", "dev": "En desarrollo"}

# Grupos del formulario de contacto (siguen las secciones del menú de la app). Cada módulo lleva "grupo" en modulos.json.
GRUPOS = ["Personas", "Calidad", "Operaciones", "Administración y herramientas"]

# Iconos disponibles para "icono" en modulos.json. Para un módulo nuevo sin icono propio: "generico".
ICONOS = {
    'fichaje': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    'ausencias': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>',
    'no-conformidades': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M10.3 4.2 2.6 17.6a2 2 0 0 0 1.7 2.9h15.4a2 2 0 0 0 1.7-2.9L13.7 4.2a2 2 0 0 0-3.4 0z"/><path d="M12 9.5v4M12 17h.01"/></svg>',
    'reclamaciones': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 15a2.5 2.5 0 0 1-2.5 2.5H8L3.5 21V6.5A2.5 2.5 0 0 1 6 4h11.5A2.5 2.5 0 0 1 20 6.5z"/><path d="M12 8v3.5M12 14.5h.01"/></svg>',
    'proveedores': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M2.5 6.5h11v9h-11zM13.5 9.5h4l3 3v3h-7"/><circle cx="6.5" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/></svg>',
    'mantenimiento': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>',
    'maquinaria': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="6.5"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/></svg>',
    'incidencias': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H12l-1 8 8.5-11H12z"/></svg>',
    'auditorias': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="5" y="4" width="14" height="17" rx="2.5"/><path d="M9 2.8h6v3H9zM9 13l2 2 4-4"/></svg>',
    'inventario': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="m3 8 9 5 9-5M12 13v8"/></svg>',
    'documental': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 7.5A2.5 2.5 0 0 1 5.5 5h4l2 2.5h7A2.5 2.5 0 0 1 21 10v7.5a2.5 2.5 0 0 1-2.5 2.5h-13A2.5 2.5 0 0 1 3 17.5z"/></svg>',
    'usuarios': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8.5" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 5.2a3.5 3.5 0 0 1 0 6.6M18 14.2a6.5 6.5 0 0 1 3.5 5.8"/></svg>',
    'notificaciones': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 2h-15z"/><path d="M10 21h4"/></svg>',
    'actividad': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 12h4l3-8 4 16 3-8h4"/></svg>',
    'graficos': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 20V11M11 20V5M17 20v-7M3 20.5h18"/></svg>',
    'facturacion': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 2.5h12v19l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/></svg>',
    'generico': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="4" y="4" width="7" height="7" rx="2"/><rect x="13" y="4" width="7" height="7" rx="2"/><rect x="4" y="13" width="7" height="7" rx="2"/><rect x="13" y="13" width="7" height="7" rx="2"/></svg>',
}

FLECHA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

# Texto que nunca debe aparecer en la web comercial (precios, datos internos, promesas legales).
PROHIBIDO = [
    (r"€|\beuros?\b|\bprecios?\b|\btarifas?\b|\bcuota\b|\bpresupuesto\b", "precios o importes"),
    (r"https?://|www\.|@", "enlaces o correos"),
    (r"\b(api|endpoint|token|jwt|sql|docker|supabase|render|vercel|fastapi|react|postgres(ql)?|mariadb|sqlalchemy|github|hash)\b", "detalles técnicos internos"),
    (r"\b(garantiza\w*|certificad[oa]s?|cumple|cumplimos|homologad[oa]s?|conforme a)\b", "promesas legales o de certificación"),
]

def esc(t):
    return html.escape(t, quote=False)

def validar(modulos):
    ids = set()
    for m in modulos:
        mid = m["id"]
        assert re.fullmatch(r"[a-z0-9-]+", mid), f"id no válido: {mid}"
        assert mid not in ids, f"id repetido: {mid}"
        ids.add(mid)
        assert m["icono"] in ICONOS, f"{mid}: icono desconocido '{m['icono']}'"
        assert m.get("grupo") in GRUPOS, f"{mid}: 'grupo' debe ser uno de {GRUPOS}"
        assert m["estados"] and all(e in ESTADOS for e in m["estados"]), f"{mid}: estados no válidos"
        assert m["nombre"].strip() and m["resumen"].strip() and m["descripcion"].strip(), f"{mid}: faltan textos"
        assert m["funciones"], f"{mid}: sin funciones"
        textos = [m["nombre"], m["resumen"], m["descripcion"]] + m["funciones"]
        for t in textos:
            for patron, motivo in PROHIBIDO:
                assert not re.search(patron, t, re.I), f"{mid}: contiene {motivo}: «{t}»"

def badges(estados, solo_no_ok=False):
    return "".join(
        f'<span class="badge badge-{e}">{ESTADOS[e]}</span>'
        for e in estados if not (solo_no_ok and e == "ok")
    )

def ficha(m):
    cabecera = (
        f'<div class="module-head"><span class="icon-badge">{ICONOS[m["icono"]]}</span><div>'
        f'<h3 id="h-{m["id"]}">{esc(m["nombre"])}</h3><div class="module-badges">{badges(m["estados"])}</div></div></div>'
    )
    lista = "".join(f"<li>{esc(f)}</li>" for f in m["funciones"])
    return (
        f'          <article class="module reveal" id="{m["id"]}" aria-labelledby="h-{m["id"]}">\n'
        f'            {cabecera}<p>{esc(m["resumen"])}</p>\n'
        f'            <details class="module-more"><summary>Qué incluye</summary><p>{esc(m["descripcion"])}</p><ul class="checklist">{lista}</ul></details>\n'
        f'          </article>'
    )

def slug_grupo(g):
    return "grupo-" + re.sub(r"[^a-z]+", "-", g.lower().replace("ó", "o").replace("á", "a")).strip("-")

def casilla(m):
    n = esc(m["nombre"])
    return f'                    <label class="check"><input type="checkbox" name="modulos" value="{n}">{n}</label>'

def casillas_por_grupo(modulos):
    """Casillas del formulario en grupos desplegables como el menú de la app (el orden dentro de cada grupo es el de modulos.json)."""
    bloques = []
    for g in GRUPOS:
        items = [casilla(m) for m in modulos if m["grupo"] == g]
        if items:
            bloques.append(
                f'                <details class="check-group">\n                  <summary>{esc(g)}</summary>\n'
                f'                  <div class="checks">\n' + "\n".join(items) + '\n                  </div>\n                </details>'
            )
    return "\n".join(bloques)

def indice_por_grupo(modulos):
    bloques = []
    for g in GRUPOS:
        enlaces = "\n".join(f'              <a href="#{m["id"]}">{esc(m["nombre"])}</a>' for m in modulos if m["grupo"] == g)
        if enlaces:
            bloques.append(
                f'          <div class="anchor-group">\n            <p class="anchor-group-title"><a href="#{slug_grupo(g)}">{esc(g)}</a></p>\n'
                f'            <div class="anchor-nav">\n{enlaces}\n            </div>\n          </div>'
            )
    return "\n".join(bloques)

def fichas_por_grupo(modulos):
    secciones = []
    for g in GRUPOS:
        fichas = "\n".join(ficha(m) for m in modulos if m["grupo"] == g)
        if fichas:
            sid = slug_grupo(g)
            secciones.append(
                f'        <section class="module-group" id="{sid}" aria-labelledby="t-{sid}">\n'
                f'          <h2 id="t-{sid}" class="group-title">{esc(g)}</h2>\n'
                f'          <div class="modules-list">\n{fichas}\n          </div>\n        </section>'
            )
    return "\n".join(secciones)

def reemplazar(texto, zona, contenido, archivo):
    patron = re.compile(r"(<!-- MODULOS:%s:INICIO -->\n).*?(\n[ ]*<!-- MODULOS:%s:FIN -->)" % (zona, zona), re.S)
    assert patron.search(texto), f"{archivo}: faltan las marcas de {zona}"
    return patron.sub(lambda mo: mo.group(1) + contenido + mo.group(2), texto, count=1)

def main():
    modulos = json.loads((RAIZ / "modulos.json").read_text(encoding="utf8"))["modulos"]
    validar(modulos)
    if "--check" in sys.argv:
        print(f"modulos.json correcto ({len(modulos)} módulos)")
        return
    ruta_c, ruta_m = RAIZ / "contacto.html", RAIZ / "modulos.html"
    c = reemplazar(ruta_c.read_text(encoding="utf8"), "CONTACTO", casillas_por_grupo(modulos), "contacto.html")
    t = ruta_m.read_text(encoding="utf8")
    t = reemplazar(t, "INDICE", indice_por_grupo(modulos), "modulos.html")
    t = reemplazar(t, "FICHAS", fichas_por_grupo(modulos), "modulos.html")
    ruta_c.write_text(c, encoding="utf8")
    ruta_m.write_text(t, encoding="utf8")
    print(f"Generadas {len(modulos)} fichas y casillas del formulario")

if __name__ == "__main__":
    main()
