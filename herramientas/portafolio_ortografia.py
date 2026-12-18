"""Portafolio de video (AUDIOVISUALES): faltas de ortografía corregidas DIRECTO en el PSD (siguen siendo texto editable):
RODAGE→RODAJE, PÚBLCO→PÚBLICO, DIA→DÍA (2 veces), MAXIMA→MÁXIMA, «proyectos.incluyendo»→«proyectos, incluyendo».
Solo se cambian las letras necesarias (se conservan colores y estilos de cada tramo). PhotoCraft redibuja algunas de
estas capas unos píxeles corridas: cada capa se vuelve a poner donde estaba (misma alineación y mismo borde de arriba).
  python portafolio_ortografia.py             prueba (antes/después en herramientas/_trabajo/_porta_*.jpg)
  python portafolio_ortografia.py --aplicar   reemplaza el PSD (respaldo en ARCHIVO/RESPALDOS)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image

HERR = Path(__file__).resolve().parent
PROG = HERR.parent
sys.path.insert(0, str(PROG)); sys.path.insert(0, str(HERR))
import catalogo, config, photocraft  # noqa: E402
from corregir_textos import corregir, _render, _caja  # noqa: E402

PSD = PROG / "CATALOGO" / "AUDIOVISUALES" / "PSD" / "SERVICIOS" / "OTROS" / "proceso de vide" / "portafolio DE VIDEO.psd"
TR = HERR / "_trabajo"
KERN_AJ = -110          # 1/1000 em entre la «A» y la «J»


def bounds(ses, lid):
    def rec(ls):
        for c in ls:
            if c["id"] == lid:
                return c["bounds"]
            r = rec(c.get("children") or [])
            if r:
                return r
    return rec(ses._pedir("doc.inspect", {})["layers"])


def main(aplicar):
    TR.mkdir(exist_ok=True)
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    info = ses.abrir(str(PSD))
    pag = catalogo.paginas_de(info)[0]
    capas = [c for c, _ in catalogo.capas_de_pagina(info, pag["id"]) if c.get("kind") == "Type"]
    cambios = []
    for c in capas:
        original = (c.get("text") or {}).get("text", "")
        nuevo = corregir(original)
        if nuevo != original:
            cambios.append((c, original, nuevo))
    if not cambios:
        print("no hay nada que corregir (ya estaba corregido)")
        ses.cerrar()
        return
    antes = _render(ses, pag)
    for c, original, nuevo in cambios:
        lid = c["id"]
        x, y, w, h = bounds(ses, lid)
        alin = ((ses.lote([ses.cmd("type.info", {"layer": lid})])[0].get("paragraphs") or [{}])[0]
                .get("style", {}).get("align", "Left")).lower()
        ses.lote([ses.cmd("type.edit", {"layer": lid, "replace": r}) for r in config.reemplazos(original, nuevo)])
        if "AJ" in nuevo.upper():   # en LEMON MILK la «J» deja un hueco después de la «A» («RODA JE»): se acerca
            i = nuevo.upper().index("AJ")
            ses.lote([ses.cmd("type.setStyle", {"layer": lid, "range": [i, i + 1], "kerning": KERN_AJ})])
        x2, y2, w2, h2 = bounds(ses, lid)
        dx = {"center": (x + w / 2) - (x2 + w2 / 2), "right": (x + w) - (x2 + w2)}.get(alin, x - x2)
        dy = y - y2
        if abs(dx) > .5 or abs(dy) > .5:
            ses.lote([ses.cmd("type.edit", {"layer": lid, "move": [round(dx, 2), round(dy, 2)]})])
        print(f"capa {lid} ({alin}): {original!r} -> {nuevo!r}  movida {dx:+.0f},{dy:+.0f}")
    # dejar los cambios en una instantánea para dibujar la página y guardar
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "corregido"})])[0]["snapshot"]
    ses.doc["orig"] = snap
    despues = _render(ses, pag)
    for c, _, _ in cambios:
        cj = _caja(c, pag["rect"]); cj = (max(0, cj[0] - 40), max(0, cj[1] - 40), cj[2] + 120, cj[3] + 60)
        a, b = antes.crop(cj), despues.crop(cj)
        im = Image.new("RGB", (a.width, a.height * 2 + 8), "red"); im.paste(a, (0, 0)); im.paste(b, (0, a.height + 8))
        im.thumbnail((1400, 1400)); im.save(TR / f"_porta_{c['id']}.jpg", quality=90)
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / "portafolio DE VIDEO (ortografia).psd"
    ses.guardar(destino)
    ses.cerrar()
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo portafolio DE VIDEO antes de ortografia {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(PSD, resp)
        shutil.move(str(destino), str(PSD))
        print("reemplazado; respaldo:", resp.name)
    print("vistas: herramientas/_trabajo/_porta_*.jpg")


if __name__ == "__main__":
    main("--aplicar" in sys.argv)
