"""Agranda la lista «El paquete incluye» (íconos + títulos + detalles naranjas) en las 4 páginas de los catálogos de
Bodas y XV años (VERSION 4). Cada página crece lo más que permite su espacio: sin pasar la línea dorada (antes de las
fotos) ni tocar el ticket del precio. Las líneas doradas siguen de lado a lado y se reparten entre los servicios.
Una fila que ya ocupa todo el ancho (p. ej. «BUZÓN DE AUDIO ★ O DETONADORES») crece solo lo que quepa.
Respalda los PSD en ARCHIVO\\RESPALDOS antes de reemplazarlos.
  python agrandar_lista.py             prueba: vistas previas y PSD en _trabajo (no toca el catálogo)
  python agrandar_lista.py --aplicar   reemplaza los PSD del catálogo (con respaldo)"""
import shutil, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROG = AQUI.parents[1]
sys.path.insert(0, str(PROG))
import photocraft  # noqa: E402

PSDS = [PROG / "CATALOGO" / "QUINCEAÑOS" / "VERSION 4" / "XV-PAQUETES.psd",
        PROG / "CATALOGO" / "BODAS" / "VERSION 4" / "BODAS-PAQUETES.psd"]
K_MAX = 1.45          # sin exagerar aunque sobre espacio
HUECO_MIN = 34        # px mínimos entre una fila y la línea dorada
MARGEN_PRECIO = 120   # px libres sobre el ticket del precio
TR = AQUI / "_trabajo"
TR.mkdir(exist_ok=True)


def caja(l):
    b = l.get("bounds")
    return [float(v) for v in b.split()] if isinstance(b, str) else b


def filas_de(grupo):
    """Separa la lista en filas (ícono, título, estrella, detalle…) usando las líneas doradas como divisiones."""
    capas = [c for c in grupo["children"] if c.get("visible", True) and caja(c)]
    lineas = sorted([c for c in capas if (c.get("name") or "").startswith("Línea")], key=lambda c: caja(c)[1])
    resto = [c for c in capas if c not in lineas]
    cortes = [caja(l)[1] for l in lineas] + [1e9]
    filas = [[] for _ in cortes]
    for c in resto:
        b = caja(c)
        cy = b[1] + b[3] / 2
        filas[next(i for i, y in enumerate(cortes) if cy < y)].append(c)
    return [f for f in filas if f], lineas


def bbox(capas):
    bs = [caja(c) for c in capas]
    x0, y0 = min(b[0] for b in bs), min(b[1] for b in bs)
    return x0, y0, max(b[0] + b[2] for b in bs), max(b[1] + b[3] for b in bs)


def procesar(ses, psd, aplicar):
    info = ses.abrir(psd)
    vistas = []
    for pg in [l for l in info["layers"] if l.get("artboard")]:
        inc = next(g for g in pg["children"] if g["name"] == "INCLUYE (editable)")
        pre = next(g for g in pg["children"] if g["name"] == "PRECIO (editable)")
        ticket_y = min(caja(c)[1] for c in pre["children"] if caja(c))
        filas, lineas = filas_de(inc)
        xmax = max(caja(l)[0] + caja(l)[2] for l in lineas)
        texto_x = min(caja(l)[0] for l in lineas)          # las líneas empiezan donde empieza el texto
        cajas = [bbox(f) for f in filas]
        icon_x = min(b[0] for b in cajas)
        top, bottom = cajas[0][1], ticket_y - MARGEN_PRECIO
        flex = [any((c.get("text") or {}).get("text") == "O DETONADORES" for c in f) for f in filas]
        es_detalle = lambda c: (c.get("text") or {}).get("text", "").startswith("(")   # línea naranja
        # el ancho lo deciden ícono + título + estrella; un detalle naranja largo se ajusta aparte
        ajuste = [(xmax - b[0]) / (max(caja(c)[0] + caja(c)[2] for c in f if not es_detalle(c)) - b[0])
                  for f, b in zip(filas, cajas)]
        k_w = min([a for a, fl in zip(ajuste, flex) if not fl] or [K_MAX])
        alto = sum(b[3] - b[1] for b in cajas)
        n = len(filas)
        k_h = (bottom - top - 2 * HUECO_MIN * (n - 1)) / alto
        k = max(1.0, min(K_MAX, k_w, k_h))
        ks = [min(k, a) if fl else k for a, fl in zip(ajuste, flex)]
        altos = [(b[3] - b[1]) * ki for b, ki in zip(cajas, ks)]
        hueco = (bottom - top - sum(altos)) / max(1, n - 1)
        print(f"  {pg['name']}: k={k:.3f} (ancho {k_w:.2f}, alto {k_h:.2f}), filas {n}, hueco {hueco:.0f}px")
        pasos, y = [], top
        nuevas_x = []
        for f, b, ki, h in zip(filas, cajas, ks, altos):
            ids = [c["id"] for c in f]
            pasos.append(ses.cmd("edit.transform", {"layers": ids, "scaleX": ki * 100, "scaleY": ki * 100,
                                                     "reference": [b[0], b[1]], "dy": y - b[1],
                                                     "interpolation": "bicubicSharper"}))
            nuevas_x.append(b[0] + (texto_x - b[0]) * ki)
            for c in f:   # detalle naranja que ya no cabe: se achica solo él, desde su esquina izquierda
                if es_detalle(c):
                    cb = caja(c)
                    nx, ny = b[0] + (cb[0] - b[0]) * ki, y + (cb[1] - b[1]) * ki
                    ancho = cb[2] * ki
                    if nx + ancho > xmax:
                        s = (xmax - nx) / ancho
                        pasos.append(ses.cmd("edit.transform", {"layer": c["id"], "scaleX": s * 100, "scaleY": s * 100,
                                                                 "reference": [nx, ny], "interpolation": "bicubicSharper"}))
            y += h + hueco
        # líneas doradas: en medio de cada hueco, desde donde empieza el texto hasta el borde de siempre
        y = top
        for i, (h, l) in enumerate(zip(altos, lineas)):
            lb = caja(l)
            ly = y + h + hueco / 2 - lb[3] / 2
            xs = min(nuevas_x)
            pasos.append(ses.cmd("edit.transform", {"layer": l["id"], "rect": [lb[0], lb[1], lb[0] + lb[2], lb[1] + lb[3]],
                                                     "quad": [[xs, ly], [xmax, ly], [xmax, ly + lb[3]], [xs, ly + lb[3]]]}))
            y += h + hueco
        ses.lote(pasos)
        vistas.append((pg["name"], pg["artboard"]["rect"]))
    # vistas previas
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "listo"})])[0]["snapshot"]
    archivos = []
    for nombre, (x, y, w, h) in vistas:
        ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap}),
                  ses.cmd("image.crop", {"x": x, "y": y, "width": w, "height": h})])
        archivos.append(ses.guardar(TR / f"_lista_{psd.parent.parent.name}_{nombre}.png"))
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / f"{psd.stem} (lista grande).psd"
    ses.guardar(destino)
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo {psd.stem} {psd.parent.parent.name} antes de lista grande {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(psd, resp)
        shutil.move(str(destino), str(psd))
        print("  reemplazado; respaldo:", resp.name)
    ses.cerrar()
    return archivos


def main():
    aplicar = "--aplicar" in sys.argv
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    for psd in PSDS:
        print(psd.parent.parent.name)
        procesar(ses, psd, aplicar)


if __name__ == "__main__":
    main()
