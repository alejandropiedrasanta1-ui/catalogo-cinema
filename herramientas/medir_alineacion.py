"""Alineación y simetría del catálogo (solo mide, no cambia nada).
Saca la caja de cada capa visible de cada página (relativa a la página) y compara las capas que se llaman igual
entre páginas de la misma plantilla (p. ej. los 4 servicios de Audiovisuales, los 4 paquetes, Bodas/XV).
Informa lo que se aparta de lo que hacen la mayoría (mediana) y lo que no está centrado en la página.
  python herramientas/medir_alineacion.py      → herramientas/_trabajo/geometria.json + informe_alineacion.txt"""
import json, re, statistics, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import catalogo, config, photocraft  # noqa: E402

HERR = Path(__file__).resolve().parent
TR = HERR / "_trabajo"
GRUPOS = {   # plantilla: patrón de la ruta del PSD (y de la página)
    "Actividades": r"^ACTIVIDADES/(?!.*portada)",
    "Álbum paquetes": r"^ALBUM/PSD/PAGINA",
    "Paquetes audiovisual": r"^AUDIOVISUALES/PSD/AUDIOVISUAL/",
    "Servicios audiovisual": r"^AUDIOVISUALES/PSD/SERVICIOS/[^/]+\.psd$(?<!BANNER\.psd)",
    "Bodas y XV": r"VERSION 4/(BODAS|XV)-PAQUETES",
}
TOL = 12   # px de diferencia que ya se notan


def medir():
    cfg = config.cargar()
    ses = photocraft.Sesion()
    ses.configurar(cfg.get("photocraft_cli") or "", [cfg["carpeta_catalogo"]])
    datos = {}
    for docs in catalogo.escanear(cfg["carpeta_catalogo"]).values():
        for d in docs:
            info = ses.abrir(d.ruta)
            for pag in catalogo.paginas_de(info):
                px, py, pw, ph = pag["rect"]
                capas = []

                def rec(ls, vis, grupo):
                    for c in ls:
                        v = vis and c.get("visible", True)
                        b = c.get("bounds")
                        if v and b and c.get("kind") != "Group" and b[2] > 0 and b[3] > 0:
                            capas.append(dict(id=c["id"], nombre=c.get("name") or "", tipo=c.get("kind"), grupo=grupo,
                                              x=b[0] - px, y=b[1] - py, w=b[2], h=b[3],
                                              texto=((c.get("text") or {}).get("text") or "")[:60]))
                        rec(c.get("children") or [], v, c.get("name") if c.get("kind") == "Group" else grupo)
                raiz = info["layers"]
                if pag.get("id"):
                    raiz = next((l.get("children") or [] for l in raiz if l["id"] == pag["id"]), [])
                rec(raiz, True, "")
                datos[f"{d.rel} · {pag['nombre']}"] = dict(ancho=pw, alto=ph, capas=capas)
            ses.cerrar()
    (TR / "geometria.json").write_text(json.dumps(datos, ensure_ascii=False, indent=0), encoding="utf-8")
    return datos


def informe(datos):
    out = []
    for grupo, patron in GRUPOS.items():
        pags = {k: v for k, v in datos.items() if re.search(patron, k.split(" · ")[0])}
        if len(pags) < 2:
            continue
        out.append(f"\n=== {grupo} ({len(pags)} páginas) ===")
        por_nombre = defaultdict(dict)
        for k, v in pags.items():
            vistos = defaultdict(int)
            for c in v["capas"]:
                n = f"{c['grupo']}/{c['nombre']}"
                vistos[n] += 1
                por_nombre[f"{n}#{vistos[n]}"][k] = c
        for n, cs in sorted(por_nombre.items()):
            if len(cs) < max(2, len(pags) - 1):
                continue
            for eje, f in (("x izq", lambda c: c["x"]), ("y arriba", lambda c: c["y"]),
                           ("centro x", lambda c: c["x"] + c["w"] / 2), ("ancho", lambda c: c["w"])):
                vals = {k: f(c) for k, c in cs.items()}
                med = statistics.median(vals.values())
                raros = {k: v - med for k, v in vals.items() if abs(v - med) > TOL}
                if raros and len(raros) <= len(vals) // 2:
                    for k, dv in raros.items():
                        c = cs[k]
                        out.append(f"  {k.split('/')[-1]}: «{n.split('#')[0]}» ({c['tipo']}) {eje} {dv:+.0f} px "
                                   f"(los demás {med:.0f})  {c['texto']!r}")
    # simetría: capas anchas que parecen centradas pero no lo están
    out.append("\n=== Centrado en la página (capas de más de 40 % del ancho, desviadas 15-150 px) ===")
    for k, v in datos.items():
        for c in v["capas"]:
            if c["w"] > .4 * v["ancho"] and c["w"] < .98 * v["ancho"]:
                dx = (c["x"] + c["w"] / 2) - v["ancho"] / 2
                if 15 < abs(dx) < 150:
                    out.append(f"  {k}: «{c['nombre']}» ({c['tipo']}) corrido {dx:+.0f} px  {c['texto']!r}")
    (HERR / "informe_alineacion.txt").write_text("\n".join(out), encoding="utf-8")
    return out


if __name__ == "__main__":
    g = TR / "geometria.json"
    datos = json.loads(g.read_text(encoding="utf-8")) if "--sin-medir" in sys.argv and g.exists() else medir()
    print("\n".join(informe(datos)))
