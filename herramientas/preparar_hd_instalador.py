"""Copia liviana del catálogo HD para el instalador: solo las páginas en JPG (calidad 85, color completo 4:4:4,
progresivo) — visualmente igual a la versión de calidad 95 y ~3 veces más chica — y un manifest.json.
Los PDF NO se incluyen: el programa los arma en la computadora del usuario la primera vez que abre
(rutas.copiar_catalogo_hd → envio.armar_pdf, que mete los mismos JPG sin recomprimir).
Salida: empaquetar/catalogo_hd_ligero/CATALOGO HD          python preparar_hd_instalador.py"""
import json, shutil, sys
from pathlib import Path
from PIL import Image

PROG = Path(__file__).resolve().parents[1]
ORIGEN = PROG.parent / "CATALOGO HD"          # …\CATAGOLO COMPLETO\CATALOGO HD (fuera de PROGRAMA)
if not ORIGEN.is_dir():
    ORIGEN = PROG / "CATALOGO" / "CATALOGO HD"   # ubicación anterior
DESTINO = PROG / "empaquetar" / "catalogo_hd_ligero" / "CATALOGO HD"
CALIDAD = 85
CARTA = 11.0          # pulgadas del lado mayor de la página en el PDF (carta)

Image.MAX_IMAGE_PIXELS = None


def main():
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    manifest, antes, despues = {}, 0, 0
    for sec in sorted(p for p in ORIGEN.iterdir() if p.is_dir()):
        paginas = []
        (DESTINO / sec.name).mkdir(parents=True, exist_ok=True)
        for f in sorted(sec.glob("*.jpg")):
            out = DESTINO / sec.name / f.name
            shutil.copy2(f, out)                       # el catálogo HD ya viene liviano (calidad 80): no se recomprime
            with Image.open(f) as im:
                paginas.append([f.name, round(im.info.get("dpi", (max(im.size) / CARTA,) * 2)[0], 2)])   # mismo tamaño de página
            antes += f.stat().st_size; despues += out.stat().st_size
        pdf = next(sec.glob("*.pdf"), None)
        manifest[sec.name] = {"pdf": pdf.name if pdf else f"{sec.name} - Cinema Productions.pdf", "paginas": paginas}
    (DESTINO / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"JPG: {antes / 1e6:.0f} MB -> {despues / 1e6:.0f} MB (sin los PDF, que se arman al instalar)")


if __name__ == "__main__":
    main()
