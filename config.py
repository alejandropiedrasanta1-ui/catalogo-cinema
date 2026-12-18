"""Ajustes del usuario (config.json) y ediciones guardadas de cada PSD (ediciones.json)."""
import hashlib
import json

import rutas

POR_DEFECTO = dict(
    carpeta_catalogo=str(rutas.CATALOGO_POR_DEFECTO),
    carpeta_salida=str(rutas.SALIDA_POR_DEFECTO),
    photocraft_cli="",
    calidad_jpg=95,
    calidad_envio="alta",    # normal | alta | maxima (ver envio.NIVELES)
    tema="Oscuro",
    excluir=[],              # PSD (ruta relativa) que no se muestran en el catálogo
    enviar_pdf=True,
    enviar_imagenes=True,
    formato_imagen="JPG",
)


def _leer(ruta, defecto):
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return defecto


def _escribir(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(ruta)


def cargar():
    cfg = dict(POR_DEFECTO)
    cfg.update(_leer(rutas.CONFIG, {}))
    if not cfg.get("hd"):   # versión 1.1: más calidad por defecto
        cfg["calidad_jpg"] = max(int(cfg.get("calidad_jpg", 95)), 95)
        cfg["hd"] = True
    from pathlib import Path
    if not Path(cfg["carpeta_catalogo"]).is_dir():   # otra letra de disco u otra computadora: se busca sola
        hallada = rutas.buscar_catalogo()
        if hallada:
            cfg["carpeta_catalogo"] = str(hallada)
    return cfg


def guardar(cfg):
    _escribir(rutas.CONFIG, cfg)


class Ediciones:
    """Por PSD: {"textos": {id: texto}, "visibles": {id: bool}, "imagenes": {id: ruta}, "nombres": {id: nombre}}.
    No se toca el PSD original: los cambios se aplican al dibujar las miniaturas y al exportar."""

    ARCHIVO = "ediciones.json"

    def __init__(self, carpeta_catalogo=None):
        """Se guardan JUNTO AL CATÁLOGO (<carpeta del catálogo>/ediciones.json: viajan con los PSD a otra
        computadora) y con copia en los datos del programa. Se lee la más nueva de las dos."""
        from pathlib import Path
        cat = Path(carpeta_catalogo or cargar()["carpeta_catalogo"])
        self.rutas = ([cat / self.ARCHIVO] if cat.is_dir() else []) + [rutas.EDICIONES]
        existentes = [r for r in self.rutas if r.exists()]
        nueva = max(existentes, key=lambda r: r.stat().st_mtime) if existentes else None
        self.datos = _leer(nueva, {}) if nueva else {}

    def de(self, rel):
        ed = self.datos.get(rel) or {}
        return {k: dict(ed.get(k) or {}) for k in ("textos", "visibles", "imagenes", "nombres", "originales")}

    def poner(self, rel, ed):
        if vacia(ed):
            self.datos.pop(rel, None)
        else:
            self.datos[rel] = ed
        self.guardar()

    def guardar(self):
        escrito = False
        for r in self.rutas:
            try:
                _escribir(r, self.datos)
                escrito = True
            except OSError:
                pass                     # catálogo de solo lectura: queda la copia del programa
        if not escrito:
            raise OSError("No se pudieron guardar las ediciones")

    def firma(self, rel):
        return firma(self.de(rel))


def vacia(ed):
    return not any(ed.get(k) for k in ("textos", "visibles", "imagenes"))


def firma(ed):
    if vacia(ed):
        return "original"
    datos = {k: ed.get(k) for k in ("textos", "visibles", "imagenes")}
    return hashlib.sha1(json.dumps(datos, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def reemplazos(antes, despues):
    """Cambios mínimos de antes → despues como [{start, end, text}], del final al principio (así los índices
    de los anteriores siguen valiendo)."""
    import difflib
    ops = difflib.SequenceMatcher(None, antes, despues, autojunk=False).get_opcodes()
    return [{"start": i1, "end": i2, "text": despues[j1:j2]} for tag, i1, i2, j1, j2 in reversed(ops)
            if tag != "equal"]


def ajustar_ids(ed, info):
    """Las ediciones se guardan por número de capa, y ese número cambia si el PSD se vuelve a guardar con capas
    nuevas. Si en ese número ya no está la capa editada (otro nombre, o no es texto), se busca por nombre (y por
    texto original); si no aparece, esa edición se salta en vez de romper el dibujo."""
    capas = {}

    def recorrer(ls):
        for l in ls:
            capas[str(l["id"])] = l
            recorrer(l.get("children") or [])
    recorrer(info.get("layers") or [])
    nombres, originales = ed.get("nombres") or {}, ed.get("originales") or {}

    def sirve(capa, lid, texto):
        if capa is None or (nombres.get(lid) and capa.get("name") != nombres[lid]):
            return False
        if texto and capa.get("kind") != "Type":
            return False
        return not (texto and lid in originales and (capa.get("text") or {}).get("text", originales[lid]) != originales[lid])

    nuevo_id, usados = {}, set()
    for clave in ("textos", "visibles", "imagenes"):
        for lid in ed.get(clave) or {}:
            if lid in nuevo_id:
                continue
            texto = clave == "textos"
            if sirve(capas.get(lid), lid, texto):
                nuevo_id[lid] = lid
            elif nombres.get(lid):
                otro = next((i for i, c in capas.items() if i not in usados and sirve(c, lid, texto)
                             and c.get("name") == nombres[lid]), None)
                nuevo_id[lid] = otro
            else:
                nuevo_id[lid] = None
            if nuevo_id[lid]:
                usados.add(nuevo_id[lid])
    if all(a == b for a, b in nuevo_id.items()):
        return ed
    out = dict(ed)
    for clave in ("textos", "visibles", "imagenes", "nombres", "originales"):
        out[clave] = {nuevo_id[lid]: v for lid, v in (ed.get(clave) or {}).items()
                      if nuevo_id.get(lid, lid)} if clave in ("textos", "visibles", "imagenes") else \
                     {nuevo_id.get(lid) or lid: v for lid, v in (ed.get(clave) or {}).items()}
    return out


def pasos(ed, info=None):
    """Los cambios como pasos de PhotoCraft: primero fotos, luego textos y capas visibles.
    Con info (lo que devuelve Sesion.abrir) se comprueba que cada número de capa siga siendo la misma capa."""
    if info is not None:
        ed = ajustar_ids(ed, info)
    p = []
    for lid, ruta in (ed.get("imagenes") or {}).items():
        p.append(("doc.replaceSmartObject", {"layer": int(lid), "path": ruta}))
    originales = ed.get("originales") or {}
    for lid, texto in (ed.get("textos") or {}).items():
        if lid in originales:   # solo las letras que cambian: conserva colores y estilos de cada tramo
            p += [("engine.execute", {"command": "type.edit", "params": {"layer": int(lid), "replace": r}})
                  for r in reemplazos(originales[lid], texto)]
        else:
            p.append(("engine.execute", {"command": "type.edit", "params": {"layer": int(lid), "text": texto}}))
    for lid, si in (ed.get("visibles") or {}).items():
        p.append(("engine.execute", {"command": "layer.setProps", "params": {"layer": int(lid), "visible": bool(si)}}))
    return p
