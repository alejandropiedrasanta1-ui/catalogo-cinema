"""Servicios de AUDIOVISUALES (Cafetería, Hoteles, Restaurante, Salón de belleza): misma plantilla, mismas posiciones.
Medido con herramientas/medir_alineacion.py (página de 2800×2800):
  - Salón de belleza: barra blanca, «videos Comerciales», divisor y «¡agenda…» estaban 83 px a la derecha; el logo
    de la barra 46 px; el título 80 px a la derecha del centro.
  - Cafetería: título 90 px a la izquierda del centro.   - Hoteles: logo de la barra 20 px a la izquierda.
  - Los cuatro: el marco blanco (Rectángulo 1) 14 px a la izquierda del centro (margen 171 izq. / 199 der.).
Se mueve con edit.transform: conserva el dibujo (no redibuja los textos, aunque falte la fuente).
  python alinear_servicios.py             prueba (vistas en herramientas/_trabajo/_alinear_*.jpg)
  python alinear_servicios.py --aplicar   reemplaza los PSD (respaldo en ARCHIVO/RESPALDOS)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image

HERR = Path(__file__).resolve().parent
PROG = HERR.parent
sys.path.insert(0, str(PROG)); sys.path.insert(0, str(HERR))
import catalogo, photocraft  # noqa: E402
from corregir_textos import _render  # noqa: E402

SERV = PROG / "CATALOGO" / "AUDIOVISUALES" / "PSD" / "SERVICIOS"
TR = HERR / "_trabajo"
MARCO = ("Rectángulo 1", 14, 0)
MOVER = {   # PSD: [(nombre de la capa, dx, dy)]  (el nombre se comprueba antes de mover)
    "CAFETERIA.psd": [MARCO, ("CAFETERIA", 90, 0)],
    "hoteles.psd": [MARCO, ("55", 20, -1)],
    "RESTAURANTE.psd": [MARCO],
    "salon de belleza.psd": [MARCO, ("SALÓN DE BELLEZA", -80, 0), ("Rectángulo 2", -82, 1), ("Rectángulo 3", -84, 1),
                             ("videos Comerciales", -83, 1), (" ¡agenda tu cita con nosotros!", -83, 1), ("55", -46, 7)],
}


def procesar(ses, psd, movs, aplicar):
    info = ses.abrir(str(psd))
    pag = catalogo.paginas_de(info)[0]
    capas = {c.get("name"): c for c, _ in catalogo.capas_de_pagina(info, pag["id"])}
    antes = _render(ses, pag)
    pasos = []
    for nombre, dx, dy in movs:
        c = capas[nombre]          # KeyError si la capa no se llama así: no se toca nada
        pasos.append(ses.cmd("edit.transform", {"layer": c["id"], "dx": dx, "dy": dy}))
    ses.lote(pasos)
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "alineado"})])[0]["snapshot"]
    ses.doc["orig"] = snap
    despues = _render(ses, pag)
    a, b = antes.resize((900, 900)), despues.resize((900, 900))
    im = Image.new("RGB", (1810, 900), "red"); im.paste(a, (0, 0)); im.paste(b, (910, 0))
    im.save(TR / f"_alinear_{psd.stem}.jpg", quality=88)
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / f"{psd.stem} (alineado).psd"
    ses.guardar(destino)
    ses.cerrar()
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo {psd.stem} antes de alinear {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(psd, resp)
        shutil.move(str(destino), str(psd))
        print(psd.name, "reemplazado; respaldo:", resp.name)
    else:
        print(psd.name, "prueba lista:", TR / f"_alinear_{psd.stem}.jpg")


if __name__ == "__main__":
    TR.mkdir(exist_ok=True)
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    for nombre, movs in MOVER.items():
        procesar(ses, SERV / nombre, movs, "--aplicar" in sys.argv)
