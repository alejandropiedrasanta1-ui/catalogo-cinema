"""RESERVA TU FECHA: la «p» de «en 4 pasos» caía encima del corazoncito dorado del fondo (entre los pasos 02 y 03).
Se achica el texto al 84 % y se centra en el hueco entre el título (y=560) y el corazón (y≈747, PSD de 3072×2048); sigue centrado
y sigue siendo texto editable.
  python reserva_pasos.py             prueba (vista en herramientas/_trabajo)
  python reserva_pasos.py --aplicar   reemplaza el PSD (respaldo en ARCHIVO/RESPALDOS)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image

PROG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROG))
import photocraft

PSD = PROG / "CATALOGO" / "EXTRAS" / "RESERVA TU FECHA.psd"
TR = Path(__file__).resolve().parent / "_trabajo"
ESCALA = .84
FONDO_MAX = 736          # y donde debe terminar la «p»: el corazón empieza en ~747 y el título acaba en 560


def caja(ses, nombre):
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
    sub = caja(ses, "en 4 pasos")
    x, y, w, h = sub["bounds"]
    print("antes:", sub["bounds"])
    if y + h <= FONDO_MAX:
        print("ya estaba corregido; no se cambia nada")
        ses.cerrar()
        return
    size = ses.lote([ses.cmd("type.info", {"layer": sub["id"]})])[0]["runs"][0]["style"]["size_pt"]
    ses.lote([ses.cmd("type.setStyle", {"layer": sub["id"], "size": round(size * ESCALA, 3)})])
    x2, y2, w2, h2 = caja(ses, "en 4 pasos")["bounds"]
    ses.lote([ses.cmd("type.edit", {"layer": sub["id"], "move": [round((x + w / 2) - (x2 + w2 / 2), 2),
                                                                 round(FONDO_MAX - (y2 + h2), 2)]})])
    nuevo = caja(ses, "en 4 pasos")["bounds"]
    print(f"tamaño {size} -> {round(size * ESCALA, 3)} pt; después:", nuevo)
    vista = ses.guardar(TR / "_reserva_pasos.png")
    im = Image.open(vista).convert("RGB")
    im.crop((800, 250, 2300, 1000)).save(TR / "_reserva_pasos_zoom.jpg", quality=92)
    destino = TR / "RESERVA TU FECHA (pasos).psd"
    ses.guardar(destino)
    ses.cerrar()
    if aplicar:
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo RESERVA TU FECHA antes de en 4 pasos {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(PSD, resp)
        shutil.move(str(destino), str(PSD))
        print("reemplazado; respaldo:", resp.name)
    print("vista:", TR / "_reserva_pasos_zoom.jpg")


if __name__ == "__main__":
    main("--aplicar" in sys.argv)
