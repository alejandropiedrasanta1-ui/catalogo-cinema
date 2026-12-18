"""Cambia el ícono de CHISPA FRÍA (Completo pág. 4 y Exclusivo pág. 5, XV y Bodas) por chispa_v2.png:
mismo ancho y columna que los otros íconos de la lista, centrado en la fila. El ícono viejo queda oculto.
  python chispa_icono_pulido.py             prueba (vistas en _trabajo)
  python chispa_icono_pulido.py --aplicar   reemplaza los PSD (con respaldo)"""
import shutil, sys, time
from PIL import Image
from completo_chispa import PSDS, PROG, TR, inc, caja, capa, cerca
import photocraft, rutas

ICONO = PROG / "PROPUESTAS" / "PROPUESTAS ACTIVIDADES" / "Original - INCLUYE alineado" / "iconos_higgsfield_dorado" / "chispa_v2.png"


def medir(ses, lid):
    def rec(ls):
        for c in ls:
            if c["id"] == lid:
                return c["bounds"]
            r = rec(c.get("children") or [])
            if r:
                return r
    x, y, w, h = rec(ses._pedir("doc.inspect", {})["layers"])
    return [x, y, x + w, y + h]


def procesar(ses, psd, aplicar):
    info = ses.abrir(psd)
    pags = {l["name"]: l for l in info["layers"] if l.get("artboard")}
    png = rutas.TRABAJO / "icono_chispa_v2.png"
    shutil.copy2(ICONO, png)
    bw, bh = (lambda b: (b[2] - b[0], b[3] - b[1]))(Image.open(ICONO).getbbox())
    pasos, vistas = [], []
    for pg in ("Page 4", "Page 5"):
        g = inc(pags[pg])
        T = capa(g, "CHISPA FRÍA")
        viejo = next(c for c in g["children"] if c.get("name", "").startswith("Ícono") and c.get("visible", True)
                     and abs(caja(c)[1] + caja(c)[3] / 2 - caja(T)[1] - caja(T)[3] / 2) < 120)
        otros = [caja(c) for c in g["children"] if c.get("name", "").startswith("Ícono") and c is not viejo and c.get("visible", True)]
        ancho = max(o[2] for o in otros)
        cx = sum(o[0] + o[2] / 2 for o in otros) / len(otros)
        vb = caja(viejo)
        cy = vb[1] + vb[3] / 2
        w, h = ancho, ancho * bh / bw
        lugar = ses._pedir("doc.place", {"path": str(png.resolve())})
        nid = lugar["layer"]
        # primero a su página (al cambiar de mesa de trabajo la capa se desplaza), luego medir y transformar
        ses.lote([ses.cmd("layer.moveTo", {"layer": nid, "target": viejo["id"], "position": "below"})])
        nb = medir(ses, nid)
        ses.lote([ses.cmd("edit.transform", {"layer": nid, "rect": nb, "quad": [[cx - w / 2, cy - h / 2], [cx + w / 2, cy - h / 2],
                                                                                [cx + w / 2, cy + h / 2], [cx - w / 2, cy + h / 2]]}),
                  ses.cmd("layer.setProps", {"layer": nid, "name": viejo["name"].split(" (")[0] + " (chispa v2)"}),
                  ses.cmd("layer.setProps", {"layers": [viejo["id"]], "visible": False})])
        vistas.append((pg, pags[pg]["artboard"]["rect"], (cx, cy)))
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "listo"})])[0]["snapshot"]
    for pg, (x, y, w, h), (cx, cy) in vistas:
        ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap}),
                  ses.cmd("image.crop", {"x": x, "y": y, "width": w, "height": h})])
        im = Image.open(ses.guardar(TR / f"_chispa_v2_{psd.parent.parent.name}_{pg}.png")).convert("RGB")
        im.crop((int(cx - x - 120), int(cy - y - 450), int(cx - x + 1500), int(cy - y + 200))).save(TR / f"_chispa_v2_{psd.parent.parent.name}_{pg}_zoom.jpg", quality=90)
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / f"{psd.stem} (chispa v2).psd"
    ses.guardar(destino)
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo {psd.stem} {psd.parent.parent.name} antes de icono chispa {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(psd, resp)
        shutil.move(str(destino), str(psd))
        print(psd.parent.parent.name, "reemplazado; respaldo:", resp.name)
    ses.cerrar()


if __name__ == "__main__":
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    for psd in PSDS:
        procesar(ses, psd, "--aplicar" in sys.argv)
    print("ok")
