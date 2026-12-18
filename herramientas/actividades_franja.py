"""ACTIVIDADES (VERSION 3): en el borde de abajo de las páginas quedó una franja de 3 rectángulos planos
(negro / gris / gris claro, «Grupo 9 copia › Rectángulo 10, …copia, …copia 2», 60 px de alto pegados al borde).
Se OCULTAN (no se borran: se pueden volver a mostrar con el ojo en el Editor del programa).
  python actividades_franja.py             prueba (vistas del pie en herramientas/_trabajo/_franja_*.jpg)
  python actividades_franja.py --aplicar   reemplaza los PSD (respaldo en ARCHIVO/RESPALDOS)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image

HERR = Path(__file__).resolve().parent
PROG = HERR.parent
sys.path.insert(0, str(PROG)); sys.path.insert(0, str(HERR))
import catalogo, photocraft  # noqa: E402
from corregir_textos import _render  # noqa: E402

CARPETA = PROG / "CATALOGO" / "ACTIVIDADES" / "VERSION 3" / "PSD"
TR = HERR / "_trabajo"


def franja(info, pag):
    """ids de los rectángulos «Rectángulo 10…» visibles pegados al borde inferior de la página"""
    px, py, pw, ph = pag["rect"]
    ids = []
    for c, _ in catalogo.capas_de_pagina(info, pag["id"]):
        b = c.get("bounds")
        if (c.get("kind") == "Shape" and (c.get("name") or "").startswith("Rectángulo 10") and c.get("visible", True)
                and b and b[1] - py > ph - 120 and b[3] < 120):
            ids.append(c["id"])
    return ids


def procesar(ses, psd, aplicar):
    info = ses.abrir(str(psd))
    pag = catalogo.paginas_de(info)[0]
    ids = franja(info, pag)
    if not ids:
        print(psd.name, ": sin franja (nada que hacer)")
        ses.cerrar()
        return
    antes = _render(ses, pag)
    ses.lote([ses.cmd("layer.setProps", {"layers": ids, "visible": False})])
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "sin franja"})])[0]["snapshot"]
    ses.doc["orig"] = snap
    despues = _render(ses, pag)
    w, h = antes.size
    pie = lambda im: im.crop((0, h - 500, w, h)).resize((1200, round(500 * 1200 / w)))
    a, b = pie(antes), pie(despues)
    im = Image.new("RGB", (1200, a.height * 2 + 8), "red"); im.paste(a, (0, 0)); im.paste(b, (0, a.height + 8))
    im.save(TR / f"_franja_{psd.stem}.jpg", quality=88)
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / f"{psd.stem} (sin franja).psd"
    ses.guardar(destino)
    ses.cerrar()
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo {psd.stem} antes de franja {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(psd, resp)
        shutil.move(str(destino), str(psd))
        print(psd.name, f": {len(ids)} rectángulos ocultos; respaldo:", resp.name)
    else:
        print(psd.name, f": {len(ids)} rectángulos; vista {TR / f'_franja_{psd.stem}.jpg'}")


if __name__ == "__main__":
    TR.mkdir(exist_ok=True)
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    for psd in sorted(CARPETA.glob("*.psd")):
        procesar(ses, psd, "--aplicar" in sys.argv)
