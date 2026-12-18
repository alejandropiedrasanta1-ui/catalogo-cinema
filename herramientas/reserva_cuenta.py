"""RESERVA TU FECHA: número de cuenta de PROMERICA corregido (dato del usuario, 17-12-2026):
32992981838818 → 32992081838818. Solo cambia ese dígito en la capa de texto «PROMERICA número».
  python reserva_cuenta.py             prueba (vista en herramientas/_trabajo)
  python reserva_cuenta.py --aplicar   reemplaza el PSD (respaldo en ARCHIVO/RESPALDOS)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image

PROG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROG))
import photocraft

PSD = PROG / "CATALOGO" / "EXTRAS" / "RESERVA TU FECHA.psd"
TR = Path(__file__).resolve().parent / "_trabajo"
CAPA, ANTES, AHORA = "PROMERICA número", "32992981838818", "32992081838818"


def capa(ses, nombre):
    def rec(ls):
        for c in ls:
            if c.get("name") == nombre:
                return c
            r = rec(c.get("children") or [])
            if r:
                return r
    return rec(ses._pedir("doc.inspect", {})["layers"])


def main(aplicar):
    TR.mkdir(exist_ok=True)
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    ses.abrir(str(PSD))
    c = capa(ses, CAPA)
    texto = ses.lote([ses.cmd("type.info", {"layer": c["id"]})])[0]["text"]
    print("antes:", repr(texto))
    if AHORA in texto:
        print("ya estaba corregido; no se cambia nada")
        ses.cerrar()
        return
    i = texto.index(ANTES)
    ses.lote([ses.cmd("type.edit", {"layer": c["id"], "replace": {"start": i, "end": i + len(ANTES), "text": AHORA}})])
    print("después:", repr(ses.lote([ses.cmd("type.info", {"layer": c["id"]})])[0]["text"]), capa(ses, CAPA)["bounds"])
    im = Image.open(ses.guardar(TR / "_reserva_cuenta.png")).convert("RGB")
    im.crop((1980, 1420, 3000, 1780)).save(TR / "_reserva_cuenta_zoom.jpg", quality=92)
    destino = TR / "RESERVA TU FECHA (cuenta).psd"
    ses.guardar(destino)
    ses.cerrar()
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo RESERVA TU FECHA antes de cuenta Promerica {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(PSD, resp)
        shutil.move(str(destino), str(PSD))
        print("reemplazado; respaldo:", resp.name)
    print("vista:", TR / "_reserva_cuenta_zoom.jpg")


if __name__ == "__main__":
    main("--aplicar" in sys.argv)
