"""ÁLBUM (PAGINA 1; en la 2 la foto llena la capa y no hay marco): la capa «Fotos sin marca de agua» (foto que tapa la marca «Mockup» del álbum) trae un marco
gris fino de 1-2 px en su borde, que se ve como un rectángulo alrededor del álbum. Se le pone una máscara de capa que
recorta INSET px de cada lado (no se toca la foto; la máscara se puede borrar en Photoshop).
  python album_marco.py             prueba (vistas de las esquinas en herramientas/_trabajo/_marco_*.jpg)
  python album_marco.py --aplicar   reemplaza los PSD (respaldo en ARCHIVO/RESPALDOS)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image

HERR = Path(__file__).resolve().parent
PROG = HERR.parent
sys.path.insert(0, str(PROG)); sys.path.insert(0, str(HERR))
import catalogo, photocraft  # noqa: E402
from corregir_textos import _render  # noqa: E402

CARPETA = PROG / "CATALOGO" / "ALBUM" / "PSD"
TR = HERR / "_trabajo"
CAPA = "Fotos sin marca de agua"
INSET = 8


def procesar(ses, psd, aplicar):
    info = ses.abrir(str(psd))
    pag = catalogo.paginas_de(info)[0]
    capas = [c for c, _ in catalogo.capas_de_pagina(info, pag["id"]) if c.get("name") == CAPA and c.get("visible", True)]
    if len(capas) != 1:
        print(psd.name, f": {len(capas)} capas «{CAPA}» (nada que hacer)")
        ses.cerrar()
        return
    c = capas[0]
    if c.get("mask") or c.get("hasMask") or c.get("layerMask"):
        print(psd.name, ": la capa ya tiene máscara (no se toca)")
        ses.cerrar()
        return
    x, y, w, h = c["bounds"]
    antes = _render(ses, pag)
    ses.lote([ses.cmd("select.rect", {"x": x + INSET, "y": y + INSET, "width": w - 2 * INSET, "height": h - 2 * INSET,
                                      "antiAlias": False}),
              ses.cmd("layer.layerMask.revealSelection", {"layer": c["id"]})])
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "sin marco"})])[0]["snapshot"]
    ses.doc["orig"] = snap
    despues = _render(ses, pag)
    px, py = pag["rect"][:2]
    caja = (x - px - 60, y - py + h - 260, x - px + 340, y - py + h + 60)   # esquina inferior izquierda
    a, b = antes.crop(caja).resize((600, 480)), despues.crop(caja).resize((600, 480))
    im = Image.new("RGB", (1210, 480), "red"); im.paste(a, (0, 0)); im.paste(b, (610, 0))
    im.save(TR / f"_marco_{psd.stem}.jpg", quality=90)
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / f"{psd.stem} (sin marco).psd"
    ses.guardar(destino)
    ses.cerrar()
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo {psd.stem} antes de marco {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(psd, resp)
        shutil.move(str(destino), str(psd))
        print(psd.name, ": máscara puesta; respaldo:", resp.name)
    else:
        print(psd.name, ": vista", TR / f"_marco_{psd.stem}.jpg")


if __name__ == "__main__":
    TR.mkdir(exist_ok=True)
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    for psd in sorted([CARPETA / "PAGINA 1 ALBUM.psd"]):
        procesar(ses, psd, "--aplicar" in sys.argv)
