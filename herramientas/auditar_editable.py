"""¿Se puede editar todo el catálogo con el programa? Revisa cada página de cada PSD (no cambia nada):
  1) abre y dibuja la página (igual que el programa al indexar);
  2) cuenta capas de texto y fotos (objetos inteligentes) visibles: lo que el Editor deja cambiar;
  3) «toca» todos los textos a la vez sin cambiarlos y mide si alguno se redibuja distinto (editarlo lo movería);
  4) dibuja la página con TODOS los textos ocultos: si ahí aún se leen letras, esas están pegadas en la imagen
     y no se pueden editar en el programa (hojas de contacto en herramientas/_trabajo/sin_textos_*.jpg).
  python herramientas/auditar_editable.py            → informe en herramientas/informe_editable.txt
  python herramientas/auditar_editable.py "PAQUETE #4"   → solo esos PSD (informe y hojas aparte)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalogo, config, photocraft  # noqa: E402
from corregir_textos import _render, _caja, _diferencia, UMBRAL  # noqa: E402

TR = Path(__file__).resolve().parent / "_trabajo"
FILTRO = sys.argv[1] if len(sys.argv) > 1 else ""   # opcional: solo los PSD cuya ruta contenga este texto


def visible(capa, padres_visibles=True):
    return padres_visibles and capa.get("visible", True)


def capas_visibles(info, pid):
    """[(capa)] visibles de la página (si un grupo está oculto, sus hijas no cuentan)"""
    salida = []

    def rec(ls, vis):
        for l in ls:
            v = vis and l.get("visible", True)
            if v:
                salida.append(l)
            rec(l.get("children") or [], v)
    raiz = info.get("layers") or []
    if pid:
        raiz = next((l.get("children") or [] for l in raiz if l["id"] == pid), [])
    rec(raiz, True)
    return salida


def main():
    TR.mkdir(exist_ok=True)
    cfg = config.cargar()
    secs = catalogo.escanear(cfg["carpeta_catalogo"])
    ses = photocraft.Sesion()
    ses.configurar(cfg.get("photocraft_cli") or "", [cfg["carpeta_catalogo"]])
    lineas, miniaturas = [], []
    for docs in secs.values():
        for d in docs:
            if FILTRO and FILTRO.lower() not in d.rel.lower():
                continue
            try:
                info = ses.abrir(d.ruta)
            except Exception as e:
                lineas.append(f"✗ {d.rel}: NO ABRE ({e})")
                ses.cerrar()
                continue
            for pag in catalogo.paginas_de(info):
                nombre = f"{d.rel} · {pag['nombre']}"
                try:
                    capas = capas_visibles(info, pag["id"])
                    textos = [c for c in capas if c.get("kind") == "Type"]
                    fotos = [c for c in capas if c.get("kind") == "Smart Object"]
                    base = _render(ses, pag)
                    malos = []
                    if textos:
                        tocar = []
                        for c in textos:
                            t = (c.get("text") or {}).get("text", "")
                            if not t:
                                continue
                            otra = "#" if t[:1] != "#" else "%"
                            tocar += [ses.cmd("type.edit", {"layer": c["id"], "replace": {"start": 0, "end": 1, "text": otra}}),
                                      ses.cmd("type.edit", {"layer": c["id"], "replace": {"start": 0, "end": 1, "text": t[:1]}})]
                        tocada = _render(ses, pag, tocar)
                        for c in textos:
                            dif = _diferencia(base, tocada, _caja(c, pag["rect"]))
                            if dif > UMBRAL:
                                t = (c.get("text") or {}).get("text", "").replace("\n", " / ")
                                malos.append(f"      capa {c['id']} «{c.get('name')}» dif {dif:.1f}: {t[:70]!r}")
                        sin = _render(ses, pag, [ses.cmd("layer.setProps", {"layers": [c["id"] for c in textos],
                                                                            "visible": False})])
                    else:
                        sin = base
                    estado = "✓" if not malos else "⚠"
                    lineas.append(f"{estado} {nombre}: {len(textos)} textos, {len(fotos)} fotos"
                                  + (f" · {len(malos)} textos cambian al editarlos:" if malos else ""))
                    lineas += malos
                    m = sin.copy(); m.thumbnail((900, 900), Image.LANCZOS)
                    miniaturas.append((nombre, m))
                except Exception as e:
                    lineas.append(f"✗ {nombre}: ERROR {e}")
                print(lineas[-1] if not lineas[-1].startswith("      ") else nombre, flush=True)
            ses.cerrar()
    (Path(__file__).parent / ("informe_editable.txt" if not FILTRO else "informe_editable_parcial.txt")).write_text("\n".join(lineas), encoding="utf-8")
    # hojas de contacto: 4 páginas por hoja (2×2), con el nombre arriba
    for n in range(0, len(miniaturas), 4):
        hoja = Image.new("RGB", (1840, 1900), "white")
        dib = ImageDraw.Draw(hoja)
        for i, (nom, m) in enumerate(miniaturas[n:n + 4]):
            x, y = (i % 2) * 920 + 10, (i // 2) * 950 + 10
            dib.text((x, y), nom[-80:], fill="black")
            hoja.paste(m, (x, y + 20))
        hoja.save(TR / f"sin_textos{'_parcial' if FILTRO else ''}_{n // 4 + 1:02d}.jpg", quality=88)
    print("listo:", len(miniaturas), "páginas")


if __name__ == "__main__":
    main()
