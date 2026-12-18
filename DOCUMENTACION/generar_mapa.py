"""Mapa del código de Catálogo Cinema (para que Claude no relea todo).
Escribe en esta carpeta:
  MAPA_CODIGO.md     carpetas, cómo se hace cada cosa y cada archivo con su resumen y funciones principales
  MAPA_SIMBOLOS.txt  archivo:inicio-fin  tipo  nombre  resumen   (buscar con Grep y leer solo ese rango)
Uso:
  python DOCUMENTACION/generar_mapa.py              rehace el mapa (solo relee los archivos que cambiaron)
  python DOCUMENTACION/generar_mapa.py --si-cambio  igual, pero si nada cambió no toca los archivos"""
import ast
import json
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PROG = AQUI.parent
ESTADO = AQUI / ".mapa_estado.json"
SALTAR = {".git", ".github", "_trabajo", "dist", "build", "__pycache__", "realesrgan", ".cf", "node_modules"}
EXT = {".py", ".spec", ".ps1", ".cs", ".sh", ".bat", ".command"}

CARPETAS = [
    ("(raíz) *.py", "el programa: app.py arranca; ui_*.py pantallas; catalogo/config/envio/estado/photocraft/rutas lógica"),
    ("CATALOGO/", "los PSD por sección (ACTIVIDADES, ALBUM, AUDIOVISUALES, BODAS, EXTRAS, QUINCEAÑOS, Logo Final); "
                  "XV y Bodas versión vigente en <sección>/VERSION 4/"),
    ("herramientas/", "compilar_hd.py (CATALOGO HD), preparar_hd_instalador.py, corregir_textos.py (+ informe)"),
    ("herramientas/psd_xv_bodas/", "scripts que YA modificaron XV-PAQUETES.psd y BODAS-PAQUETES.psd (prueba sin argumentos, "
                                   "--aplicar respalda en ARCHIVO/RESPALDOS); su _trabajo/ guarda vistas"),
    ("PROPUESTAS/", "solo propuestas e imágenes para elegir (no tocan el catálogo): BODAS, ACTIVIDADES (íconos dorados en "
                    "Original - INCLUYE alineado/iconos_higgsfield_dorado), ALBUM, LOGO (logo definitivo: no rediseñar), etc."),
    ("ARCHIVO/", "RESPALDOS (PSD antes de cada cambio) y VERSIONES ANTERIORES"),
    ("empaquetar/", "catalogo.spec (PyInstaller), CREAR INSTALADOR WINDOWS.bat, windows/ (instalador C#), mac/"),
    ("recursos/", "íconos, ilustraciones y realesrgan (motor IA de ampliación)"),
    ("DOCUMENTACION/", "este mapa y su generador"),
    ("../CATALOGO HD/", "JPG + PDF listos para enviar (fuera de PROGRAMA), lo hace herramientas/compilar_hd.py"),
    ("../INSTALADOR/", "solo los instaladores vigentes (Windows .exe, Mac .dmg)"),
]
RECETAS = [
    ("Abrir el programa", "python app.py   (o ABRIR CATALOGO.bat); pruebas: python catalogo_cinema.py --verificar | --captura | --ver | --editor"),
    ("Regenerar CATALOGO HD", "python herramientas/compilar_hd.py   (~4 min, IA en GPU, caché en %APPDATA%/Catalogo Cinema Productions/hd)"),
    ("Instalador Windows", "subir VERSION en rutas.py → empaquetar/CREAR INSTALADOR WINDOWS.bat /sinpausa → ../INSTALADOR (~2 min); borrar el viejo"),
    ("Instalador Mac", "lo arma GitHub (.github/workflows) al subir; hoy 1.2.5"),
    ("Cambiar un PSD de XV/Bodas", "copiar un script de herramientas/psd_xv_bodas (patrón: abrir, comandos, vista en _trabajo, --aplicar con respaldo); "
                                   "luego compilar_hd.py"),
    ("PhotoCraft", "photocraft.Sesion(): configurar('', [CATALOGO]), abrir(psd) → info capas, lote([cmd(...)]), _pedir('doc.place'|'doc.inspect'), guardar(); "
                   "solo escribe en %APPDATA%/…/trabajo; al mover una capa a otra mesa de trabajo se desplaza: moverla antes de transformar"),
]


def lineas_fin(nodo):
    return getattr(nodo, "end_lineno", nodo.lineno)


def primera(doc):
    return (doc or "").strip().splitlines()[0][:110] if doc and doc.strip() else ""


def analizar(ruta, rel):
    texto = ruta.read_text(encoding="utf-8", errors="replace")
    n = texto.count("\n") + 1
    if ruta.suffix != ".py":
        com = next((l.strip(" #/rem@\t") for l in texto.splitlines()[:6] if l.strip().startswith(("#", "//", "rem", "REM"))
                    and len(l.strip(" #/rem@\t")) > 8 and not l.strip(" #").startswith(("!", "-*-"))), "")
        return {"lineas": n, "resumen": com[:110], "simbolos": []}
    try:
        arbol = ast.parse(texto)
    except SyntaxError:
        return {"lineas": n, "resumen": "(no se pudo analizar)", "simbolos": []}
    sims = []
    for nodo in arbol.body:
        if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef)):
            sims.append([nodo.lineno, lineas_fin(nodo), "def", nodo.name, primera(ast.get_docstring(nodo))])
        elif isinstance(nodo, ast.ClassDef):
            sims.append([nodo.lineno, lineas_fin(nodo), "class", nodo.name, primera(ast.get_docstring(nodo))])
            for m in nodo.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    sims.append([m.lineno, lineas_fin(m), "met", f"{nodo.name}.{m.name}", primera(ast.get_docstring(m))])
        elif isinstance(nodo, ast.If) and "__main__" in ast.unparse(nodo.test):
            sims.append([nodo.lineno, lineas_fin(nodo), "main", "__main__", ""])
    return {"lineas": n, "resumen": primera(ast.get_docstring(arbol)), "simbolos": sims}


def archivos():
    for p in sorted(PROG.rglob("*")):
        if p.is_file() and p.suffix.lower() in EXT and not (set(p.relative_to(PROG).parts[:-1]) & SALTAR):
            yield p


def main():
    t0 = time.time()
    viejo = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    nuevo, releidos = {}, 0
    for p in archivos():
        rel = p.relative_to(PROG).as_posix()
        st = p.stat()
        firma = [st.st_size, int(st.st_mtime)]
        if rel in viejo and viejo[rel]["firma"] == firma:
            nuevo[rel] = viejo[rel]
        else:
            nuevo[rel] = {"firma": firma, **analizar(p, rel)}
            releidos += 1
    cambio = releidos or set(viejo) != set(nuevo)
    if "--si-cambio" in sys.argv and not cambio and (AQUI / "MAPA_CODIGO.md").exists():
        print(f"MAPA al día: {len(nuevo)} archivos sin cambios ({time.time() - t0:.2f} s, no se leyó nada)")
        return
    version = next((l.split('"')[1] for l in (PROG / "rutas.py").read_text(encoding="utf-8").splitlines() if l.startswith("VERSION")), "?")
    md = [f"# MAPA DEL CÓDIGO — Catálogo Cinema {version}", "",
          f"Generado por `DOCUMENTACION/generar_mapa.py` el {time.strftime('%Y-%m-%d %H:%M')} ({len(nuevo)} archivos). "
          "Rutas desde `PROGRAMA/`. Si cambiaste código: `python DOCUMENTACION/generar_mapa.py --si-cambio` (solo relee lo que cambió).", "",
          "**Cómo usarlo (ahorra tokens):** no leas archivos enteros ni recorras carpetas. Ubica aquí el archivo, o Grep el nombre en "
          "`DOCUMENTACION/MAPA_SIMBOLOS.txt` (`archivo:inicio-fin  tipo  nombre  resumen`) y lee solo ese rango con Read.", "",
          "## Carpetas", ""]
    md += [f"- `{c}` · {d}" for c, d in CARPETAS]
    md += ["", "## Cómo se hace cada cosa", ""] + [f"- **{a}:** {b}" for a, b in RECETAS]
    md += ["", "## Archivos", ""]
    grupo = None
    for rel, d in nuevo.items():
        g = rel.rsplit("/", 1)[0] if "/" in rel else "(raíz)"
        if g != grupo:
            md += ["", f"### {g}"]
            grupo = g
        funcs = [s[3] for s in d["simbolos"] if s[2] in ("def", "class")]
        extra = f" · {', '.join(funcs[:12])}{' …' if len(funcs) > 12 else ''}" if funcs else ""
        md.append(f"- `{rel}` ({d['lineas']} l.) {d['resumen']}{extra}")
    (AQUI / "MAPA_CODIGO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    sims = [f"{rel}:{a}-{b}  {t}  {n}  {r}".rstrip() for rel, d in nuevo.items() for a, b, t, n, r in d["simbolos"]]
    (AQUI / "MAPA_SIMBOLOS.txt").write_text("\n".join(sims) + "\n", encoding="utf-8")
    ESTADO.write_text(json.dumps(nuevo, ensure_ascii=False), encoding="utf-8")
    print(f"MAPA rehecho: {len(nuevo)} archivos, releídos {releidos} ({time.time() - t0:.2f} s)")


if __name__ == "__main__":
    main()
