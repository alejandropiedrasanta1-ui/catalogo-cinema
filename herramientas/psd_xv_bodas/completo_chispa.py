"""COMPLETO (Bodas y XV): la última fila pasa de «BUZÓN DE AUDIO ★ O DETONADORES» a «CHISPA FRÍA ★ /
(DETONADORES VALS-PASTEL)» con el ícono de la chispa, igual que en EXCLUSIVO. Tamaños y separaciones copiados de la
fila «ÁLBUM DE FOTOS» de la misma página; ícono y estrella con las proporciones del EXCLUSIVO.
  python completo_chispa.py             prueba (vistas en _trabajo)
  python completo_chispa.py --aplicar   reemplaza los PSD (con respaldo)"""
import math, shutil, sys, time
from pathlib import Path
from PIL import Image

AQUI = Path(__file__).resolve().parent
PROG = AQUI.parents[1]
sys.path.insert(0, str(PROG))
import photocraft, rutas  # noqa: E402

PSDS = [PROG / "CATALOGO" / "QUINCEAÑOS" / "VERSION 4" / "XV-PAQUETES.psd",
        PROG / "CATALOGO" / "BODAS" / "VERSION 4" / "BODAS-PAQUETES.psd"]
ICONO = PROG / "PROPUESTAS" / "PROPUESTAS ACTIVIDADES" / "Original - INCLUYE alineado" / "iconos_higgsfield_dorado" / "chispa.png"
TR = AQUI / "_trabajo"


def caja(l):
    b = l.get("bounds")
    return [float(v) for v in b.split()] if isinstance(b, str) else b


def inc(pg):
    return next(g for g in pg["children"] if g["name"] == "INCLUYE (editable)")


def capa(g, texto=None, nombre=None):
    for c in g["children"]:
        if texto is not None and (c.get("text") or {}).get("text") == texto:
            return c
        if nombre is not None and c.get("name") == nombre:
            return c


def info_txt(ses, lid):
    t = ses.lote([ses.cmd("type.info", {"layer": lid})])[0]
    esc = math.hypot(t["transform"][0], t["transform"][1])
    return dict(x=t["transform"][4], base=t["transform"][5], size=t["runs"][0]["style"]["size_pt"] * esc, bounds=t["bounds"])


def cerca(g, ref, nombre):
    """capa con ese nombre más cercana (en vertical) a la capa ref"""
    rb = caja(ref)
    return min((c for c in g["children"] if c.get("name") == nombre and caja(c)), key=lambda c: abs(caja(c)[1] + caja(c)[3] / 2 - rb[1] - rb[3] / 2))


def procesar(ses, psd, aplicar):
    info = ses.abrir(psd)
    pags = {l["name"]: l for l in info["layers"] if l.get("artboard")}
    comp, excl = inc(pags["Page 4"]), inc(pags["Page 5"])
    # fila de referencia (misma página)
    A, As = capa(comp, "ÁLBUM DE FOTOS"), capa(comp, "(LAS MEJORES FOTOS)")
    Ai = cerca(comp, A, "Ícono 4") if capa(comp, nombre="Ícono 4") else None
    a, a_s = info_txt(ses, A["id"]), info_txt(ses, As["id"])
    Ai_b = caja(Ai)
    # proporciones del EXCLUSIVO (chispa)
    E, Es = capa(excl, "CHISPA FRÍA"), capa(excl, "(DETONADORES VALS-PASTEL)")
    e = info_txt(ses, E["id"])
    Ee, Ei = cerca(excl, E, "Estrella"), cerca(excl, E, "Ícono 3")
    eb, ib = caja(Ee), caja(Ei)
    # fila actual del buzón
    T = capa(comp, "BUZÓN DE AUDIO")
    S = next(c for c in comp["children"] if (c.get("text") or {}).get("text", "").startswith("(MENSAJES"))
    O = capa(comp, "O DETONADORES")
    st, icon = cerca(comp, T, "Estrella"), cerca(comp, T, "Ícono 5")
    t0 = caja(T)
    base = t0[1] + (a["base"] - a["bounds"][1])                 # misma altura de arriba de la fila
    k = a["size"] / e["size"]                                    # escala Exclusivo → Completo
    pasos = [ses.cmd("type.edit", {"layer": T["id"], "text": "CHISPA FRÍA"}),
             ses.cmd("type.setStyle", {"layer": T["id"], "size": round(a["size"], 3), "metricsAsShown": True}),
             ses.cmd("type.edit", {"layer": S["id"], "text": "(DETONADORES VALS-PASTEL)"}),
             ses.cmd("type.setStyle", {"layer": S["id"], "size": round(a_s["size"], 3), "metricsAsShown": True}),
             ses.cmd("layer.setProps", {"layers": [O["id"]], "visible": False})]
    ses.lote(pasos)
    t, s = info_txt(ses, T["id"]), info_txt(ses, S["id"])
    ses.lote([ses.cmd("type.edit", {"layer": T["id"], "move": [a["x"] - t["x"], base - t["base"]]}),
              ses.cmd("type.edit", {"layer": S["id"], "move": [a_s["x"] - s["x"], base + (a_s["base"] - a["base"]) - s["base"]]})])
    t = info_txt(ses, T["id"])
    # estrella: misma separación y tamaño (relativos) que en Exclusivo
    sw, sh = eb[2] * k, eb[3] * k
    sx = t["bounds"][2] + (eb[0] - e["bounds"][2]) * k
    sy = base - (e["base"] - eb[1]) * k
    sb = caja(st)
    # ícono de chispa: mismo centro que el ícono del álbum (en x) y que la fila (en y), alto del ícono del Exclusivo
    rutas.TRABAJO.mkdir(parents=True, exist_ok=True)
    png = rutas.TRABAJO / "icono_chispa.png"
    shutil.copy2(ICONO, png)
    iw, ih = ib[2] * k, ib[3] * k
    icx = Ai_b[0] + Ai_b[2] / 2
    icy = base - (e["base"] - (ib[1] + ib[3] / 2)) * k
    lugar = ses._pedir("doc.place", {"path": str(png.resolve())})
    nid, nb = lugar["layer"], lugar["bounds"]
    ses.lote([ses.cmd("edit.transform", {"layer": st["id"], "rect": [sb[0], sb[1], sb[0] + sb[2], sb[1] + sb[3]],
                                          "quad": [[sx, sy], [sx + sw, sy], [sx + sw, sy + sh], [sx, sy + sh]]}),
              ses.cmd("edit.transform", {"layer": nid, "rect": nb, "quad": [[icx - iw / 2, icy - ih / 2], [icx + iw / 2, icy - ih / 2],
                                                                           [icx + iw / 2, icy + ih / 2], [icx - iw / 2, icy + ih / 2]]}),
              ses.cmd("layer.setProps", {"layer": nid, "name": "Ícono 5 (chispa)"}),
              ses.cmd("layer.moveTo", {"layer": nid, "target": icon["id"], "position": "above"}),
              ses.cmd("layer.setProps", {"layers": [icon["id"]], "visible": False})])
    x, y, w, h = pags["Page 4"]["artboard"]["rect"]
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "listo"})])[0]["snapshot"]
    ses.lote([ses.cmd("image.crop", {"x": x, "y": y, "width": w, "height": h})])
    ses.guardar(TR / f"_completo_chispa_{psd.parent.parent.name}.png")
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / f"{psd.stem} (chispa).psd"
    ses.guardar(destino)
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo {psd.stem} {psd.parent.parent.name} antes de chispa completo {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(psd, resp)
        shutil.move(str(destino), str(psd))
        print(psd.parent.parent.name, "reemplazado; respaldo:", resp.name)
    ses.cerrar()


def main():
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    for psd in PSDS:
        procesar(ses, psd, "--aplicar" in sys.argv)
    print("ok")


if __name__ == "__main__":
    main()
