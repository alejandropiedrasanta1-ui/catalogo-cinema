"""Compila «CATALOGO HD» igual que el botón «Pulir todo el catálogo» del programa, pero sin abrir la ventana.
Usa la configuración del programa (carpeta del catálogo, ocultos, calidad).   python compilar_hd.py"""
import os, sys, time
from pathlib import Path
PROG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROG))
import config, catalogo, photocraft, envio, rutas

cfg = config.cargar()
raiz = cfg["carpeta_catalogo"]
excluir = set(cfg.get("excluir") or [])
ed = config.Ediciones(raiz)          # la del catálogo y la de AppData (la más nueva)
indice = catalogo.Indice()
sesion = photocraft.Sesion()
sesion.configurar(cfg.get("photocraft_cli") or "", [raiz])
secciones_todas = catalogo.escanear(raiz)
secciones = {s: [d for d in ds if d.rel not in excluir] for s, ds in secciones_todas.items()}
secciones = {s: ds for s, ds in secciones.items() if ds}
docs = {d.rel: d for ds in secciones_todas.values() for d in ds}
nivel = "maxima"                      # igual que el programa: catálogo HD siempre en Máxima
t0 = time.time()
try:
    for s, ds in secciones.items():
        for d in ds:
            if not indice.vigente(d, ed.firma(d.rel)):
                print("indexando", d.rel, flush=True)
                indice.procesar(sesion, d, ed.de(d.rel), None)
    print("secciones:", {s: [d.rel for d in ds] for s, ds in secciones.items()}, flush=True)
    ultimo = [0]

    def avisar(h, t, txt):
        if time.time() - ultimo[0] > 20 or h >= t:
            ultimo[0] = time.time()
            print(f"{h}/{t} {txt}", flush=True)
    destino = str(rutas.carpeta_hd(raiz))   # …\CATAGOLO COMPLETO\CATALOGO HD (fuera de PROGRAMA)
    envio.catalogo_hd(sesion, indice, ed, docs, secciones, destino, nivel, 80, avisar)   # liviano (igual que el programa)
    print("ok", destino, f"{(time.time() - t0) / 60:.1f} min", flush=True)
finally:
    sesion.cerrar()
