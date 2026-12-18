"""Ubicaciones del programa: recursos incluidos (solo lectura), datos del usuario y salida."""
import os
import sys
from pathlib import Path

APP = "Catalogo Cinema Productions"
VERSION = "1.2.10"
ES_WINDOWS = sys.platform.startswith("win")
ES_MAC = sys.platform == "darwin"
CONGELADO = getattr(sys, "frozen", False)

RECURSOS = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
CARPETA_APP = Path(sys.executable).resolve().parent if CONGELADO else Path(__file__).resolve().parent

if ES_WINDOWS:
    DATOS = Path(os.environ.get("APPDATA", Path.home())) / APP
elif ES_MAC:
    DATOS = Path.home() / "Library" / "Application Support" / APP
else:
    DATOS = Path.home() / ".config" / APP

CONFIG = DATOS / "config.json"
EDICIONES = DATOS / "ediciones.json"     # cambios hechos a los PSD (textos, fotos, capas visibles)
INDICE = DATOS / "indice.json"           # páginas de cada PSD y sus miniaturas
MINIATURAS = DATOS / "miniaturas"
IMAGENES = DATOS / "imagenes"            # fotos elegidas para reemplazar (PhotoCraft las lee de aquí)
TRABAJO = DATOS / "trabajo"              # PhotoCraft solo puede escribir aquí; luego se mueve al destino
HD = DATOS / "hd"                       # páginas ya ampliadas con IA (caché)

SALIDA_POR_DEFECTO = Path.home() / "Documents" / APP / "ENVIOS"
# el catálogo (secciones con los PSD) está en PROGRAMA\CATALOGO; instalado: Windows usa la del disco E:,
# Mac una carpeta en Documentos (se puede elegir otra en Ajustes › Carpeta del catálogo)
if not CONGELADO:
    CATALOGO_POR_DEFECTO = CARPETA_APP / "CATALOGO"
elif ES_MAC:
    CATALOGO_POR_DEFECTO = Path.home() / "Documents" / APP / "CATALOGO"
else:
    CATALOGO_POR_DEFECTO = Path(r"E:\CINEMA PRODUCTIONS\CATAGOLO COMPLETO\PROGRAMA\CATALOGO")


def _tiene_psd(carpeta):
    """¿Es una carpeta de catálogo? (alguna sección con PSD/PSB, sin recorrer todo el árbol)"""
    try:
        for sec in carpeta.iterdir():
            if sec.is_dir() and next((f for f in sec.rglob("*.ps[db]")), None):
                return True
    except OSError:
        pass
    return False


def buscar_catalogo(preferida=None):
    """La carpeta del catálogo: la elegida si existe; si no (otra letra de disco, otra computadora), la busca en
    los lugares de siempre: junto al programa, «…\\CINEMA PRODUCTIONS\\CATAGOLO COMPLETO\\PROGRAMA\\CATALOGO» en
    cualquier disco, o Documentos. Devuelve None si no hay ninguna."""
    candidatas = [Path(preferida)] if preferida else []
    candidatas += [CARPETA_APP / "CATALOGO", CATALOGO_POR_DEFECTO]
    if ES_WINDOWS:
        import string
        sufijo = Path("CINEMA PRODUCTIONS") / "CATAGOLO COMPLETO" / "PROGRAMA" / "CATALOGO"
        candidatas += [Path(f"{letra}:\\") / sufijo for letra in string.ascii_uppercase
                       if os.path.exists(f"{letra}:\\")]
    candidatas.append(Path.home() / "Documents" / APP / "CATALOGO")
    vistas = set()
    for c in candidatas:
        if str(c).lower() in vistas:
            continue
        vistas.add(str(c).lower())
        if c.is_dir() and (c == candidatas[0] or _tiene_psd(c)):
            return c
    return None


def abrir(ruta):
    """Abre una carpeta o archivo con el programa del sistema (Explorador / Finder)."""
    import subprocess
    ruta = str(ruta)
    if ES_WINDOWS:
        os.startfile(ruta)
    elif ES_MAC:
        subprocess.Popen(["open", ruta])
    else:
        subprocess.Popen(["xdg-open", ruta])


def recurso(relativa):
    p = Path(relativa)
    return p if p.is_absolute() else RECURSOS / p


CATALOGO_HD_INCLUIDO = RECURSOS / "CATALOGO HD"          # JPG + PDF de cada sección que trae el instalador
CATALOGO_HD_DOCUMENTOS = Path.home() / "Documents" / APP / "CATALOGO HD"


def carpeta_hd(carpeta_catalogo=None):
    """Dónde queda «CATALOGO HD» (imágenes y PDF listos para enviar): al lado de la carpeta PROGRAMA, fuera de ella
    (…\\CATAGOLO COMPLETO\\CATALOGO HD). En Mac instalado: Documentos/Catalogo Cinema Productions/CATALOGO HD."""
    cat = Path(carpeta_catalogo or CATALOGO_POR_DEFECTO)
    base = cat.parent.parent if cat.parent.name.upper() == "PROGRAMA" else cat.parent
    return base / "CATALOGO HD"


def armar_pdfs_catalogo_hd(carpeta):
    """El instalador trae solo los JPG (así pesa la mitad); aquí se arma el PDF de cada sección con esos mismos
    JPG, sin recomprimir (misma calidad), según manifest.json."""
    import json
    manifest = carpeta / "manifest.json"
    if not manifest.exists():
        return
    import envio
    for seccion, datos in json.loads(manifest.read_text(encoding="utf-8")).items():
        paginas = [(carpeta / seccion / nombre, ppi) for nombre, ppi in datos["paginas"]
                   if (carpeta / seccion / nombre).exists()]
        if paginas:
            envio.armar_pdf(paginas, carpeta / seccion / datos["pdf"])


def copiar_catalogo_hd():
    """La primera vez (y en cada versión nueva) copia el catálogo HD incluido a Documentos para tenerlo a mano."""
    import shutil
    if not (CONGELADO and CATALOGO_HD_INCLUIDO.is_dir()):
        return
    marca = CATALOGO_HD_DOCUMENTOS / ".version"
    try:
        if marca.exists() and marca.read_text(encoding="utf-8").strip() == VERSION:
            return
        shutil.copytree(CATALOGO_HD_INCLUIDO, CATALOGO_HD_DOCUMENTOS, dirs_exist_ok=True)
        armar_pdfs_catalogo_hd(CATALOGO_HD_DOCUMENTOS)
        marca.write_text(VERSION, encoding="utf-8")
    except OSError:
        pass                                              # sin permiso o sin espacio: el programa sigue igual


def preparar_carpetas():
    for c in (DATOS, MINIATURAS, IMAGENES, TRABAJO, HD):
        c.mkdir(parents=True, exist_ok=True)
    if CONGELADO and ES_MAC:
        CATALOGO_POR_DEFECTO.mkdir(parents=True, exist_ok=True)
    copiar_catalogo_hd()
