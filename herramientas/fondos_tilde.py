"""ACTIVIDADES · Fondos: el título dorado 3D dice «Diseño a eleccion» (es un objeto inteligente vectorial, no texto).
Se le pone la tilde: una COPIA del objeto pasada a píxeles (capa nueva «tilde de elección») con solo el punto
de la «i», transformada (cuadrilátero) en un acento inclinado sobre la «o». El título original no se toca; para
quitar la tilde basta borrar u ocultar esa capa.
  python fondos_tilde.py             prueba (vista en herramientas/_trabajo/_tilde_fondos.jpg)
  python fondos_tilde.py --aplicar   reemplaza el PSD (respaldo en ARCHIVO/RESPALDOS)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image

HERR = Path(__file__).resolve().parent
PROG = HERR.parent
sys.path.insert(0, str(PROG)); sys.path.insert(0, str(HERR))
import catalogo, photocraft  # noqa: E402
from corregir_textos import _render  # noqa: E402

PSD = PROG / "CATALOGO" / "ACTIVIDADES" / "VERSION 3" / "PSD" / "Catalogo_fondos.psd"
TR = HERR / "_trabajo"
TITULO = "Objeto inteligente vectorial"
PUNTO = [1489, 714, 1561, 763]                       # punto de la «i» con su borde (coordenadas de la página)
ACENTO = [[1630, 692], [1688, 692], [1648, 758], [1596, 758]]   # sup-izq, sup-der, inf-der, inf-izq


def main(aplicar):
    TR.mkdir(exist_ok=True)
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    info = ses.abrir(str(PSD))
    pag = catalogo.paginas_de(info)[0]
    capas = {c.get("name"): c for c, _ in catalogo.capas_de_pagina(info, pag["id"])}
    if "tilde de elección" in capas:
        print("Ya tiene la tilde (nada que hacer)")
        return
    px, py = pag["rect"][:2]
    x0, y0, x1, y1 = PUNTO
    titulo = [c for c, _ in catalogo.capas_de_pagina(info, pag["id"])     # hay varios con ese nombre: el visible
              if c.get("name") == TITULO and c.get("visible") and c["bounds"][0] - px <= x0
              and c["bounds"][0] - px + c["bounds"][2] >= x1 and c["bounds"][1] - py <= y0
              and c["bounds"][1] - py + c["bounds"][3] >= y1]
    assert len(titulo) == 1, f"{len(titulo)} títulos visibles sobre el punto de la «i»"
    titulo = titulo[0]
    antes = _render(ses, pag)
    r = ses.lote([ses.cmd("layer.duplicate", {"layer": titulo["id"], "name": "tilde de elección", "inPlace": True})])[0]
    nuevo = r.get("layer") or (r.get("layers") or [None])[0] or r.get("id")
    if isinstance(nuevo, dict):
        nuevo = nuevo.get("id")
    print("título:", titulo["id"], "· capa nueva:", nuevo)
    ses.lote([ses.cmd("layer.rasterize.smartObject", {"layer": nuevo})])   # la copia queda en píxeles
    ses.lote([ses.cmd("select.rect", {"x": px + x0, "y": py + y0, "width": x1 - x0, "height": y1 - y0, "antiAlias": False}),
              ses.cmd("select.inverse", {}),
              ses.cmd("edit.clear", {"layer": nuevo}),
              ses.cmd("select.deselect", {}),
              ses.cmd("edit.transform", {"layer": nuevo, "rect": [px + x0, py + y0, px + x1, py + y1],
                                         "quad": [[px + a, py + b] for a, b in ACENTO]})])
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "tilde"})])[0]["snapshot"]
    ses.doc["orig"] = snap
    despues = _render(ses, pag)
    caja = (1380, 600, 1820, 960)
    a, b = antes.crop(caja).resize((660, 540)), despues.crop(caja).resize((660, 540))
    t1, t2 = antes.crop((600, 420, 1950, 980)), despues.crop((600, 420, 1950, 980))
    im = Image.new("RGB", (1330, 540 + 8 + 560), "red")
    im.paste(a, (0, 0)); im.paste(b, (670, 0)); im.paste(t2.resize((1330, 552)), (0, 548))
    im.save(TR / "_tilde_fondos.jpg", quality=90)
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / "Catalogo_fondos (tilde).psd"
    ses.guardar(destino)
    ses.cerrar()
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo Catalogo_fondos antes de tilde {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(PSD, resp)
        shutil.move(str(destino), str(PSD))
        print("PSD reemplazado; respaldo:", resp.name)
    else:
        print("prueba lista:", TR / "_tilde_fondos.jpg")


if __name__ == "__main__":
    main("--aplicar" in sys.argv)
