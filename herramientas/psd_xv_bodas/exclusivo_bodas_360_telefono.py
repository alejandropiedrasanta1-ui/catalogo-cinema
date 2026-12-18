"""EXCLUSIVO de BODAS: en lugar de las 2 fotos de boda de abajo, las mismas tarjetas que XV (cabina 360 y teléfono).
En el PSD de Bodas esas capas de XV existen pero están ocultas, debajo de la capa «Fotos de boda»: se vuelven a
mostrar y se suben encima de ella, en el mismo orden que en XV. La foto de boda de arriba no se toca.
Comprueba que las dos tarjetas queden idénticas a las de XV. Respalda el PSD antes de reemplazarlo.
  python exclusivo_bodas_360_telefono.py             prueba (vista previa en _trabajo)
  python exclusivo_bodas_360_telefono.py --aplicar   reemplaza el PSD de Bodas (con respaldo)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

AQUI = Path(__file__).resolve().parent
PROG = AQUI.parents[1]
sys.path.insert(0, str(PROG))
import photocraft  # noqa: E402

XV = PROG / "CATALOGO" / "QUINCEAÑOS" / "VERSION 4" / "XV-PAQUETES.psd"
BODAS = PROG / "CATALOGO" / "BODAS" / "VERSION 4" / "BODAS-PAQUETES.psd"
PAGINA = "Page 5"
TARJETA_ARRIBA = {"Path 190", "2025_06_08_23_29_IMG_9488"}   # foto de arriba de XV (en Bodas va la de boda)
TR = AQUI / "_trabajo"


def hojas(pg, off):
    """{(nombre, x, y): (id, id del contenedor de primer nivel, visible)} de las fotos de la columna derecha."""
    out = {}
    def rec(ls, top):
        for l in ls:
            if l.get("children"):
                rec(l["children"], top or l)
            elif l.get("kind") in ("Smart Object", "Pixel") and l.get("bounds") and l["bounds"][0] - off >= 1200 \
                    and l["name"] not in ("Estrella", "Moño negro y dorado", "Fotos de boda") and "94948" not in l["name"]:
                b = l["bounds"]
                out[(l["name"], b[0] - off, b[1])] = (l["id"], (top or l)["id"], l.get("visible", True))
    rec(pg["children"], None)
    return out


def main():
    aplicar = "--aplicar" in sys.argv
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    info = ses.abrir(XV)
    pg = next(l for l in info["layers"] if l["name"] == PAGINA)
    off, rect = pg["artboard"]["rect"][0], pg["artboard"]["rect"]
    xv = hojas(pg, off)
    orden_xv = [l["id"] for l in pg["children"]]
    visibles_xv = {k: v for k, v in xv.items() if v[2]}
    # tarjeta de arriba = contenedores que tienen la foto de arriba (y su marco blanco, el más alto)
    arriba = {v[1] for k, v in visibles_xv.items() if k[0] in TARJETA_ARRIBA}
    marco_arriba = min((v for k, v in visibles_xv.items() if k[0] == "Bitmap"), key=lambda v: [k for k, w in visibles_xv.items() if w == v][0][2])
    arriba.add(marco_arriba[1])
    ses.pagina(rect)
    ref = ses.guardar(TR / "_xv_p5.png")
    ses.cerrar()

    info = ses.abrir(BODAS)
    pg = next(l for l in info["layers"] if l["name"] == PAGINA)
    bo = hojas(pg, off)
    fotos_boda = next(l for l in pg["children"] if l["name"] == "Fotos de boda")
    mostrar, contenedores = [], []
    for k, (idx, top, _) in visibles_xv.items():
        if top in arriba:
            continue
        if k not in bo:
            raise SystemExit(f"no encontré en Bodas la capa {k}")
        idb, topb, _ = bo[k]
        mostrar.append(idb)
        orden = orden_xv.index(top)
        contenedores.append((orden, topb))
    contenedores = [t for _, t in sorted(set(contenedores))]   # de arriba hacia abajo, como en XV
    print("mostrar:", mostrar, "subir:", contenedores)
    pasos = [ses.cmd("layer.setProps", {"layers": mostrar, "visible": True})]
    for c in contenedores:   # el primero queda arriba de todo, cada siguiente justo encima de «Fotos de boda»
        pasos.append(ses.cmd("layer.moveTo", {"layer": c, "target": fotos_boda["id"], "position": "above"}))
    ses.lote(pasos)
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "listo"})])[0]["snapshot"]
    ses.lote([ses.cmd("image.crop", {"x": rect[0], "y": rect[1], "width": rect[2], "height": rect[3]})])
    nuevo = ses.guardar(TR / "_bodas_p5_360_telefono.png")
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    # comprobación: zona de las 2 tarjetas de abajo igual a XV
    a, b = Image.open(ref).convert("RGB"), Image.open(nuevo).convert("RGB")
    zona = (1250, 950, 2448, 2460)
    d = ImageChops.difference(a.crop(zona), b.crop(zona)).convert("L")
    h = d.histogram()
    print(f"diferencia con XV en las tarjetas 360/teléfono: media {ImageStat.Stat(d).mean[0]:.2f}, "
          f"{sum(h[40:]) / sum(h) * 100:.2f}% píxeles distintos")
    destino = TR / "BODAS-PAQUETES (360 telefono).psd"
    ses.guardar(destino)
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo BODAS-PAQUETES antes de 360 y telefono {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(BODAS, resp)
        shutil.move(str(destino), str(BODAS))
        print("reemplazado; respaldo:", resp.name)
    ses.cerrar()


if __name__ == "__main__":
    main()
