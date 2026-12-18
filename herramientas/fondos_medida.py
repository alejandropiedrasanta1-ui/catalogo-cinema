"""ACTIVIDADES · Fondos: la medida «2.20mts x 2.20mts» se corrigió (ediciones) a «2.20 m x 2.20 m», que es más corta;
como el texto está alineado a la izquierda quedó corrido a la izquierda. Se mueve la capa DX px para que la medida
quede centrada bajo los fondos (centro medido en el HD: 1194 → 1278; círculos 1281, página 1275).
  python fondos_medida.py             prueba (vista en herramientas/_trabajo/_medida_fondos.jpg, con la edición puesta)
  python fondos_medida.py --aplicar   reemplaza el PSD (respaldo en ARCHIVO/RESPALDOS)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image

HERR = Path(__file__).resolve().parent
PROG = HERR.parent
sys.path.insert(0, str(PROG)); sys.path.insert(0, str(HERR))
import catalogo, config, photocraft  # noqa: E402
from corregir_textos import _render  # noqa: E402

REL = "ACTIVIDADES/VERSION 3/PSD/Catalogo_fondos.psd"
PSD = PROG / "CATALOGO" / REL
TR = HERR / "_trabajo"
NOMBRE = "2.20mts x 2.20mts"
DX = 84


def main(aplicar):
    TR.mkdir(exist_ok=True)
    cfg = config.cargar()
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    info = ses.abrir(str(PSD))
    pag = catalogo.paginas_de(info)[0]
    capa = [c for c, _ in catalogo.capas_de_pagina(info, pag["id"]) if c.get("name") == NOMBRE and c.get("kind") == "Type"]
    assert len(capa) == 1, f"{len(capa)} capas «{NOMBRE}»"
    capa = capa[0]
    ses.lote([ses.cmd("edit.transform", {"layer": capa["id"], "dx": DX, "dy": 0})])
    snap = ses.lote([ses.cmd("history.newSnapshot", {"name": "medida centrada"})])[0]["snapshot"]
    ses.doc["orig"] = snap
    ed = config.Ediciones(cfg["carpeta_catalogo"]).de(REL)
    vista = _render(ses, pag, config.pasos(ed, info))
    vista.crop((300, 2250, 2250, 2520)).save(TR / "_medida_fondos.jpg", quality=90)
    ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": snap})])
    destino = TR / "Catalogo_fondos (medida).psd"
    ses.guardar(destino)
    ses.cerrar()
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo Catalogo_fondos antes de medida {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(PSD, resp)
        shutil.move(str(destino), str(PSD))
        print("PSD reemplazado; respaldo:", resp.name)
    else:
        print("prueba lista:", TR / "_medida_fondos.jpg")


if __name__ == "__main__":
    main("--aplicar" in sys.argv)
