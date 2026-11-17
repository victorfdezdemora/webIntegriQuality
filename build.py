#!/usr/bin/env python3
"""Regenera las tarjetas de index.html y las fichas de modulos.html a partir de modulos.json.

Uso:  python3 build.py            -> regenera las páginas
      python3 build.py --check    -> solo valida (no escribe nada)

Lo único que se edita a mano para cambiar los módulos es modulos.json.
Las zonas generadas están entre las marcas <!-- MODULOS:...:INICIO --> y <!-- MODULOS:...:FIN -->.
"""
import html, json, re, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

ESTADOS = {"ok": "Disponible", "custom": "A medida", "dev": "En desarrollo"}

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
        assert m["estados"] and all(e in ESTADOS for e in m["estados"]), f"{mid}: estados no válidos"
        assert m["nombre"].strip() and m["resumen"].strip() and m["descripcion"].strip(), f"{mid}: faltan textos"
        assert m["funciones"], f"{mid}: sin funciones"
        textos = [m["nombre"], m["resumen"], m["descripcion"]] + m["funciones"]
        for t in textos:
            for patron, motivo in PROHIBIDO:
                assert not re.search(patron, t, re.I), f"{mid}: contiene {motivo}: «{t}»"
        if m.get("maqueta"):
            assert (RAIZ / m["maqueta"]).is_file(), f"{mid}: no existe {m['maqueta']}"

def badges(estados, solo_no_ok=False):
    return "".join(
        f'<span class="badge badge-{e}">{ESTADOS[e]}</span>'
        for e in estados if not (solo_no_ok and e == "ok")
    )

def tarjeta(m):
    extra = badges(m["estados"], True)
    titulo = esc(m["nombre"]) + (" " + extra if extra else "")
    return (
        f'          <a class="card card-link module-card reveal" href="modulos.html#{m["id"]}">'
        f'<span class="icon-badge">{ICONOS[m["icono"]]}</span><h3>{titulo}</h3><p>{esc(m["resumen"])}</p>'
        f'<span class="text-link">Ver detalle{FLECHA}</span></a>'
    )

def ficha(m):
    ancho = bool(m.get("ancho"))
    cabecera = (
        f'<div class="module-head"><span class="icon-badge">{ICONOS[m["icono"]]}</span><div>'
        f'<h2 id="h-{m["id"]}">{esc(m["nombre"])}</h2><div class="module-badges">{badges(m["estados"])}</div></div></div>'
    )
    p = '<p class="muted">' if ancho else "<p>"
    lista = "".join(f"<li>{esc(f)}</li>" for f in m["funciones"])
    cuerpo = f'{cabecera}{p}{esc(m["descripcion"])}</p><ul class="checklist">{lista}</ul>'
    maqueta = (RAIZ / m["maqueta"]).read_text(encoding="utf8") if m.get("maqueta") else None
    clase = "module module-wide reveal" if ancho else "module reveal"
    abre = f'        <article class="{clase}" id="{m["id"]}" aria-labelledby="h-{m["id"]}">'
    if ancho:
        assert maqueta is not None, f"{m['id']}: una ficha ancha necesita maqueta"
        return (
            f"{abre}\n          <div class=\"module-cols\">\n            <div>{cuerpo}</div>\n"
            f"            <div>\n{maqueta}</div>\n          </div>\n        </article>"
        )
    return f"{abre}\n          {cuerpo}" + (f"\n{maqueta}" if maqueta is not None else "") + "\n        </article>"

def indice(m):
    return f'          <a href="#{m["id"]}">{esc(m["nombre"])}</a>'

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
    ruta_i, ruta_m = RAIZ / "index.html", RAIZ / "modulos.html"
    i = reemplazar(ruta_i.read_text(encoding="utf8"), "TARJETAS", "\n".join(tarjeta(m) for m in modulos), "index.html")
    t = ruta_m.read_text(encoding="utf8")
    t = reemplazar(t, "INDICE", "\n".join(indice(m) for m in modulos), "modulos.html")
    t = reemplazar(t, "FICHAS", "\n".join(ficha(m) for m in modulos), "modulos.html")
    ruta_i.write_text(i, encoding="utf8")
    ruta_m.write_text(t, encoding="utf8")
    print(f"Generadas {len(modulos)} tarjetas y fichas")

if __name__ == "__main__":
    main()
