"""Propuesta 97 «Letrero colgante · crema» en el precio de los 4 paquetes de Bodas y XV años (VERSION 4).
Capas editables: letrero + cadenas en vector (SVG) y textos INVERSIÓN / precio / reserva. El ticket rasgado
anterior queda oculto (grupo «PRECIO (editable)»), no se borra. Respalda los PSD antes de reemplazarlos.
  python aplicar_letrero.py             prueba: vistas previas y PSD en _trabajo
  python aplicar_letrero.py --aplicar   reemplaza los PSD del catálogo (con respaldo)"""
import shutil, sys, time
from pathlib import Path
from PIL import ImageFont

AQUI = Path(__file__).resolve().parent
PROG = AQUI.parents[1]
sys.path.insert(0, str(PROG))
import photocraft, rutas  # noqa: E402

PSDS = [PROG / "CATALOGO" / "QUINCEAÑOS" / "VERSION 4" / "XV-PAQUETES.psd",
        PROG / "CATALOGO" / "BODAS" / "VERSION 4" / "BODAS-PAQUETES.psd"]
TR = AQUI / "_trabajo"
TR.mkdir(exist_ok=True)
FONTS = [Path(r"C:\Windows\Fonts"), Path.home() / "AppData/Local/Microsoft/Windows/Fonts"]
F = lambda n, t: ImageFont.truetype(next(str(d / n) for d in FONTS if (d / n).exists()), t)
PX_POR_PT = 2.0                      # 144 ppi
W, H, TAPA = 640, 320, 110           # letrero (px) y espacio de las cadenas encima
COLORES = dict(papel="#FFFCF4", filo="#C9963C", cadena="#D6A84E", inv="#A8752A", precio="#141006", reserva="#7A561B")


def svg_letrero():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H + TAPA}" width="{W * 4}" height="{(H + TAPA) * 4}">'
            f'<g stroke="{COLORES["cadena"]}" stroke-width="5" stroke-linecap="round" fill="none">'
            f'<line x1="120" y1="{TAPA + 4}" x2="{W / 2}" y2="22"/><line x1="{W - 120}" y1="{TAPA + 4}" x2="{W / 2}" y2="22"/>'
            f'<circle cx="{W / 2}" cy="20" r="12"/></g>'
            f'<circle cx="120" cy="{TAPA + 4}" r="7" fill="{COLORES["cadena"]}"/><circle cx="{W - 120}" cy="{TAPA + 4}" r="7" fill="{COLORES["cadena"]}"/>'
            f'<rect x="0" y="{TAPA}" width="{W}" height="{H}" rx="24" fill="{COLORES["papel"]}"/>'
            f'<rect x="12" y="{TAPA + 12}" width="{W - 24}" height="{H - 24}" rx="14" fill="none" stroke="{COLORES["filo"]}" stroke-width="2"/>'
            '</svg>')


def medidas(precio):
    bw, bh = W * .84, H * .82
    tp = 150
    while F("Poppins-ExtraBold.ttf", tp).getlength(precio) > bw * .96:
        tp -= 2
    ti, tr = max(22, int(tp * .22)), max(26, int(tp * .27))
    return tp, ti, tr, bh


def procesar(ses, psd, aplicar):
    info = ses.abrir(psd)
    svg = rutas.TRABAJO / "letrero_colgante.svg"
    svg.write_text(svg_letrero(), encoding="utf-8")
    paginas = []
    for pg in [l for l in info["layers"] if l.get("artboard")]:
        x0p = pg["artboard"]["rect"][0]
        pre = next(g for g in pg["children"] if g["name"] == "PRECIO (editable)")
        precio = next(c for c in pre["children"] if c["name"] == "Precio")["text"]["text"]
        ticket = next(c for c in pre["children"] if c["name"].startswith("Ticket"))
        tb = ticket["bounds"]
        cx, cy = tb[0] + tb[2] / 2, tb[1] + tb[3] / 2 + 40          # centro del ticket, un poco más abajo
        x, y = cx - W / 2, cy - H / 2                                 # cuerpo del letrero
        tp, ti, tr, bh = medidas(precio)
        # grupo nuevo junto al anterior (que se oculta)
        r = ses.lote([ses.cmd("layer.setProps", {"layers": [pre["id"]], "visible": False}),
                      ses.cmd("layer.select", {"layer": pre["id"]}),
                      ses.cmd("layer.new.group", {"name": "PRECIO letrero (editable)"})])
        grupo = r[2]["layer"]
        # el grupo nuevo va junto al anterior (no dentro, que está oculto) y visible
        ses.lote([ses.cmd("layer.moveTo", {"layer": grupo, "target": pre["id"], "position": "above"}),
                  ses.cmd("layer.setProps", {"layers": [grupo], "visible": True})])
        lugar = ses._pedir("doc.place", {"path": str(svg.resolve())})
        lid, b = lugar["layer"], lugar["bounds"]
        creadas = [lid]
        ses.lote([ses.cmd("edit.transform", {"layer": lid, "rect": b, "quad": [[x, y - TAPA], [x + W, y - TAPA], [x + W, y + H], [x, y + H]]}),
                  ses.cmd("layer.setProps", {"layer": lid, "name": "Letrero colgante (vector)"}),
                  ses.cmd("layer.layerStyle.dropShadow", {"layer": lid, "color": "#000000", "opacity": 65, "angle": 90,
                                                          "distance": 14, "size": 22})])
        total = ti * 1.4 + tp * .9 + tr * 1.6
        top = y + H * .12 + (bh - total) / 2
        inv_y = top + ti
        py = inv_y + ti * .5 + tp * .82
        for t, fuente, peso, px, color, base, extra in (
                ("INVERSIÓN", "LEMON MILK", 700, ti, COLORES["inv"], inv_y, {"tracking": 320}),
                (precio, "Poppins", 800, tp, COLORES["precio"], py, {}),
                ("Reserva con Q600", "Poppins", 700, tr, COLORES["reserva"], py + tr * 1.45, {})):
            r = ses.lote([ses.cmd("type.create", {"x": round(cx, 2), "y": round(base, 2), "text": t, "font": fuente,
                                                  "weight": peso, "size": round(px / PX_POR_PT, 3), "color": color,
                                                  "align": "center", "name": "Precio" if t == precio else t, **extra})])
            creadas.append(r[0]["layer"])
        ses.lote([ses.cmd("layer.moveTo", {"layers": creadas, "target": grupo, "position": "into"})])
        paginas.append((pg["name"], pg["artboard"]["rect"]))
        print(f"  {pg['name']}: {precio}  letrero en x={x - x0p:.0f}, y={y:.0f}")
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "listo"})])[0]["snapshot"]
    for nombre, (x, y, w, h) in paginas:
        ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap}), ses.cmd("image.crop", {"x": x, "y": y, "width": w, "height": h})])
        ses.guardar(TR / f"_letrero_{psd.parent.parent.name}_{nombre}.png")
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / f"{psd.stem} (letrero).psd"
    ses.guardar(destino)
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo {psd.stem} {psd.parent.parent.name} antes de letrero {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(psd, resp)
        shutil.move(str(destino), str(psd))
        print("  reemplazado; respaldo:", resp.name)
    ses.cerrar()


def main():
    aplicar = "--aplicar" in sys.argv
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    for psd in PSDS:
        print(psd.parent.parent.name)
        procesar(ses, psd, aplicar)


if __name__ == "__main__":
    main()
