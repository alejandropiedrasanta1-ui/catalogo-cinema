"""Paquete COMPLETO (Bodas y XV, VERSION 4): «BUZÓN DE AUDIO ★ O DETONADORES» y
«(MENSAJES DE TUS INVITADOS O CHISPA FRÍA)». Si la línea no cabe en la zona de la lista, se achica solo esa línea.
Respalda el PSD en ARCHIVO\\RESPALDOS antes de reemplazarlo.
  python agregar_detonadores.py            prueba: guarda vistas previas y PSD en _trabajo (no toca el catálogo)
  python agregar_detonadores.py --aplicar  reemplaza los PSD del catálogo (con respaldo)"""
import base64, shutil, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROG = AQUI.parents[1]
sys.path.insert(0, str(PROG))
import photocraft  # noqa: E402

PSDS = [PROG / "CATALOGO" / "BODAS" / "VERSION 4" / "BODAS-PAQUETES.psd",
        PROG / "CATALOGO" / "QUINCEAÑOS" / "VERSION 4" / "XV-PAQUETES.psd"]
PAGINA = "Page 4"                 # COMPLETO
TITULO = "BUZÓN DE AUDIO"
DETALLE_ANTES, DETALLE = "(MENSAJES DE TUS INVITADOS)", "(MENSAJES DE TUS INVITADOS O CHISPA FRÍA)"
EXTRA = "O DETONADORES"
TR = AQUI / "_trabajo"
TR.mkdir(exist_ok=True)


def buscar(capas, f):
    for l in capas:
        if f(l):
            return l
        r = buscar(l.get("children") or [], f)
        if r:
            return r


def caja(l):
    b = l.get("bounds")
    return [float(v) for v in b.split()] if isinstance(b, str) else b


def procesar(ses, psd, aplicar):
    info = ses.abrir(psd)
    pag = next(l for l in info["layers"] if l["name"] == PAGINA)
    rect = pag["artboard"]["rect"]
    inc = buscar(pag["children"], lambda l: l.get("name") == "INCLUYE (editable)")
    tit = buscar(inc["children"], lambda l: l.get("kind") == "Type" and (l.get("text") or {}).get("text") == TITULO)
    det = buscar(inc["children"], lambda l: l.get("kind") == "Type" and (l.get("text") or {}).get("text") == DETALLE_ANTES)
    tb, db = caja(tit), caja(det)
    est = min((l for l in inc["children"] if l.get("name") == "Estrella" and caja(l)),
              key=lambda l: abs(caja(l)[1] - tb[1]))
    eb = caja(est)
    # zona de la lista: hasta donde llega la línea dorada más larga de la página
    lineas = [caja(l) for l in inc["children"] if (l.get("name") or "").startswith("Línea") and caja(l)]
    xmax = max(b[0] + b[2] for b in lineas)
    x0 = tb[0]
    ti = ses.lote([ses.cmd("type.info", {"layer": tit["id"]})])[0]
    import math
    escala = math.hypot(ti["transform"][0], ti["transform"][1])      # el título tiene escala dentro del PSD
    size, base_y = ti["runs"][0]["style"]["size_pt"] * escala, ti["transform"][5]   # tamaño tal como se ve
    hueco = eb[0] - (tb[0] + tb[2])                       # espacio título → estrella
    # medir «O DETONADORES» al tamaño actual (capa de prueba)
    r = ses.lote([ses.cmd("type.create", {"x": 0, "y": 0, "text": EXTRA, "font": "LEMON MILK", "weight": 700, "size": size,
                                          "color": "#ffffff", "name": EXTRA})])[0]
    ext_id, ext_w = r["layer"], r["bounds"][2] - r["bounds"][0]
    total = tb[2] + hueco + eb[2] + hueco * 1.6 + ext_w
    k = min(1.0, (xmax - x0) / total)
    print(f"  {psd.parent.parent.name}: ancho {total:.0f} px, zona {xmax - x0:.0f} px → escala {k:.3f}")
    s2 = round(size * k, 3)
    pasos = [ses.cmd("type.setStyle", {"layer": tit["id"], "size": s2, "metricsAsShown": True})]
    ses.lote(pasos)
    tb2 = ses.lote([ses.cmd("type.edit", {"layer": tit["id"]})])[0]["bounds"]          # x0, y0, x1, y1
    ew, eh = eb[2] * k, eb[3] * k
    ex = tb2[2] + hueco * k
    ey = base_y - (base_y - eb[1]) * k                     # misma relación con la línea base
    ses.lote([ses.cmd("edit.transform", {"layer": est["id"], "quad": [[ex, ey], [ex + ew, ey], [ex + ew, ey + eh], [ex, ey + eh]]}),
              ses.cmd("type.setStyle", {"layer": ext_id, "size": s2}),
              ])
    eb2 = ses.lote([ses.cmd("type.edit", {"layer": ext_id})])[0]["bounds"]
    tx = ex + ew + hueco * 1.6 * k
    ses.lote([ses.cmd("type.edit", {"layer": ext_id, "move": [tx - eb2[0], base_y - ses.lote([ses.cmd("type.info", {"layer": ext_id})])[0]["transform"][5]]}),
              ses.cmd("layer.moveTo", {"layer": ext_id, "target": tit["id"], "position": "above"})])
    # detalle naranja: texto nuevo; si no cabe, se achica solo esa línea
    di = ses.lote([ses.cmd("type.edit", {"layer": det["id"], "replace": {"start": 0, "end": len(DETALLE_ANTES), "text": DETALLE}})])[0]
    dw = di["bounds"][2] - di["bounds"][0]
    if dw > xmax - x0:
        de = math.hypot(di["transform"][0], di["transform"][1])
        dsize = di["runs"][0]["style"]["size_pt"] * de * (xmax - x0) / dw
        ses.lote([ses.cmd("type.setStyle", {"layer": det["id"], "size": round(dsize, 3), "metricsAsShown": True})])
    # vista previa de la página y guardar
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "listo"})])[0]["snapshot"]
    x, y, w, h = rect
    ses.lote([ses.cmd("image.crop", {"x": x, "y": y, "width": w, "height": h})])
    vista = TR / f"_vista_completo_{psd.parent.parent.name}.png"
    ses.guardar(vista)
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / f"{psd.stem} (detonadores).psd"
    ses.guardar(destino)
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo {psd.stem} {psd.parent.parent.name} antes de detonadores {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(psd, resp)
        shutil.move(str(destino), str(psd))
        print("  reemplazado; respaldo:", resp.name)
    ses.cerrar()
    return vista


def main():
    aplicar = "--aplicar" in sys.argv
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    for psd in PSDS:
        print(procesar(ses, psd, aplicar))


if __name__ == "__main__":
    main()
