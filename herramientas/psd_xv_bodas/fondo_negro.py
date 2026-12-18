"""Ornamento (damasco) del fondo negro de la tarjeta en Bodas y XV: grupo «<Group>» dentro de la máscara de la tarjeta,
hoy con opacidad 10 %. Se baja para que el negro se vea más sólido.
  python fondo_negro.py                 comparación de niveles (página INTERMEDIO de XV)
  python fondo_negro.py --aplicar 4     aplica 4 % en los 4 paquetes de XV y Bodas (con respaldo)"""
import shutil, sys, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
PROG = AQUI.parents[1]
sys.path.insert(0, str(PROG))
import photocraft  # noqa: E402

PSDS = [PROG / "CATALOGO" / "QUINCEAÑOS" / "VERSION 4" / "XV-PAQUETES.psd",
        PROG / "CATALOGO" / "BODAS" / "VERSION 4" / "BODAS-PAQUETES.psd"]
NIVELES = [10, 6, 4, 2, 0]
TR = AQUI / "_trabajo"


def grupos_ornamento(pg):
    """Grupos de opacidad ~10 % cuyo único hijo es la imagen del damasco sobre la tarjeta negra."""
    out = []
    def rec(ls):
        for l in ls:
            if l.get("kind") == "Group" and abs((l.get("opacity") or 1) - 0.102) < 0.02 and l.get("children"):
                out.append(l["id"])
            rec(l.get("children") or [])
    rec(pg["children"])
    return out


def comparar():
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    info = ses.abrir(PSDS[0])
    pg = next(l for l in info["layers"] if l["name"] == "Page 3")
    ids = grupos_ornamento(pg)
    x, y, w, h = pg["artboard"]["rect"]
    tiras = []
    for n in NIVELES:
        ses.lote([ses.cmd("history.selectSnapshot", {"snapshot": ses.doc["orig"]}),
                  ses.cmd("layer.setProps", {"layers": ids, "opacity": n / 100}),
                  ses.cmd("image.crop", {"x": x, "y": y, "width": w, "height": h})])
        im = Image.open(ses.guardar(TR / f"_fondo_{n}.png")).convert("RGB")
        c = im.crop((240, 300, 1500, 1900))
        c.thumbnail((520, 660))
        d = ImageDraw.Draw(c)
        d.rectangle([0, 0, c.width, 46], fill=(0, 0, 0))
        f = ImageFont.truetype(str(Path.home() / "AppData/Local/Microsoft/Windows/Fonts/Poppins-SemiBold.ttf"), 26)
        d.text((12, 8), f"{n} %" + ("  (actual)" if n == 10 else ""), font=f, fill=(255, 255, 255))
        tiras.append(c)
    ses.cerrar()
    hoja = Image.new("RGB", (len(tiras) * 530 + 10, tiras[0].height + 20), (40, 40, 40))
    for i, t in enumerate(tiras):
        hoja.paste(t, (10 + i * 530, 10))
    hoja.save(PROG / "PROPUESTAS" / "PROPUESTA BODAS" / "Propuestas fondo negro.jpg", quality=90)
    print("ids", ids, "→", PROG / "PROPUESTAS" / "PROPUESTA BODAS" / "Propuestas fondo negro.jpg")


def aplicar(nivel):
    ses = photocraft.Sesion()
    ses.configurar("", [str(PROG / "CATALOGO")])
    for psd in PSDS:
        info = ses.abrir(psd)
        ids = [i for pg in info["layers"] if pg.get("artboard") for i in grupos_ornamento(pg)]
        ses.lote([ses.cmd("layer.setProps", {"layers": ids, "opacity": nivel / 100})])
        destino = TR / f"{psd.stem} (fondo).psd"
        ses.guardar(destino)
        resp = PROG / "ARCHIVO" / "RESPALDOS" / f"respaldo {psd.stem} {psd.parent.parent.name} antes de fondo {time.strftime('%Y%m%d-%H%M')}.psd"
        shutil.copy2(psd, resp)
        shutil.move(str(destino), str(psd))
        print(psd.parent.parent.name, "grupos:", ids, f"→ {nivel} %; respaldo:", resp.name)
        ses.cerrar()


if __name__ == "__main__":
    if "--aplicar" in sys.argv:
        aplicar(float(sys.argv[sys.argv.index("--aplicar") + 1]))
    else:
        comparar()
