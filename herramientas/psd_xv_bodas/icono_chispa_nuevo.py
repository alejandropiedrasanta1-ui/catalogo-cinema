"""Ícono nuevo de CHISPA FRÍA con el mismo estilo que los demás (blanco sólido + dorado, ancho completo).
Salida: iconos_higgsfield_dorado/chispa_v2.png (320x320, dibujado a 4x)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops

AQUI = Path(__file__).resolve().parent
DIR = AQUI.parents[1] / "PROPUESTAS" / "PROPUESTAS ACTIVIDADES" / "Original - INCLUYE alineado" / "iconos_higgsfield_dorado"
S = 4
N = 320 * S
BLANCO = (255, 255, 255, 255)
ORO1, ORO2 = (240, 212, 140), (196, 146, 58)


def oro(mask):
    """rellena la máscara con degradado dorado vertical (como los otros íconos)"""
    g = Image.new("RGBA", (N, N))
    d = ImageDraw.Draw(g)
    for y in range(N):
        t = y / N
        d.line([(0, y), (N, y)], fill=tuple(int(ORO1[i] + (ORO2[i] - ORO1[i]) * t) for i in range(3)) + (255,))
    g.putalpha(mask)
    return g


def estrella(d, cx, cy, r, fino=0.22):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * fino
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=255)


def rayo(d, x0, y0, ang, largo, ancho0, ancho1):
    """chorro de chispa: trapecio redondeado que se abre hacia arriba"""
    a = math.radians(ang - 90)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    x1, y1 = x0 + ux * largo, y0 + uy * largo
    d.polygon([(x0 + px * ancho0, y0 + py * ancho0), (x1 + px * ancho1, y1 + py * ancho1),
               (x1 - px * ancho1, y1 - py * ancho1), (x0 - px * ancho0, y0 - py * ancho0)], fill=255)
    d.ellipse([x1 - ancho1, y1 - ancho1, x1 + ancho1, y1 + ancho1], fill=255)


def main():
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    # máquina (blanco)
    m = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([170, 800, 1110, 1180], 90, fill=255)          # cuerpo
    d.rounded_rectangle([470, 700, 810, 840], 36, fill=255)            # boquilla
    d.rounded_rectangle([260, 1140, 420, 1250], 28, fill=255)          # patas
    d.rounded_rectangle([860, 1140, 1020, 1250], 28, fill=255)
    # rejillas (huecos) y botón
    h = Image.new("L", (N, N), 0)
    dh = ImageDraw.Draw(h)
    for i in range(4):
        x = 270 + i * 115
        dh.polygon([(x + 50, 890), (x + 100, 890), (x + 50, 1100), (x, 1100)], fill=255)
    m = ImageChops.subtract(m, h)
    img.alpha_composite(Image.merge("RGBA", (m, m, m, m)))
    # detalles dorados: panel/botón y chispas
    g = Image.new("L", (N, N), 0)
    dg = ImageDraw.Draw(g)
    dg.rounded_rectangle([770, 890, 1030, 990], 26, fill=255)          # pantalla
    dg.ellipse([790, 1030, 870, 1110], fill=255)                       # botones
    dg.ellipse([930, 1030, 1010, 1110], fill=255)
    base = (640, 700)
    for ang, largo, w1 in [(0, 640, 40), (-13, 620, 36), (13, 620, 36), (-26, 560, 32), (26, 560, 32), (-40, 470, 28), (40, 470, 28), (-54, 360, 24), (54, 360, 24)]:
        rayo(dg, base[0], base[1], ang, largo, 34, w1)
    for cx, cy, r in [(110, 260, 110), (1170, 260, 110), (330, 90, 70), (950, 90, 70), (90, 600, 70), (1190, 600, 70)]:
        estrella(dg, cx, cy, r)
    img.alpha_composite(oro(g))
    out = img.resize((320, 320), Image.LANCZOS)
    out.save(DIR / "chispa_v2.png")
    print(out.getbbox())


if __name__ == "__main__":
    main()
