# MAPA DEL CÓDIGO — Catálogo Cinema 1.2.9

Generado por `DOCUMENTACION/generar_mapa.py` el 2026-12-17 19:54 (83 archivos). Rutas desde `PROGRAMA/`. Si cambiaste código: `python DOCUMENTACION/generar_mapa.py --si-cambio` (solo relee lo que cambió).

**Cómo usarlo (ahorra tokens):** no leas archivos enteros ni recorras carpetas. Ubica aquí el archivo, o Grep el nombre en `DOCUMENTACION/MAPA_SIMBOLOS.txt` (`archivo:inicio-fin  tipo  nombre  resumen`) y lee solo ese rango con Read.

## Carpetas

- `(raíz) *.py` · el programa: app.py arranca; ui_*.py pantallas; catalogo/config/envio/estado/photocraft/rutas lógica
- `CATALOGO/` · los PSD por sección (ACTIVIDADES, ALBUM, AUDIOVISUALES, BODAS, EXTRAS, QUINCEAÑOS, Logo Final); XV y Bodas versión vigente en <sección>/VERSION 4/
- `herramientas/` · compilar_hd.py (CATALOGO HD), preparar_hd_instalador.py, corregir_textos.py (+ informe)
- `herramientas/psd_xv_bodas/` · scripts que YA modificaron XV-PAQUETES.psd y BODAS-PAQUETES.psd (prueba sin argumentos, --aplicar respalda en ARCHIVO/RESPALDOS); su _trabajo/ guarda vistas
- `PROPUESTAS/` · solo propuestas e imágenes para elegir (no tocan el catálogo): BODAS, ACTIVIDADES (íconos dorados en Original - INCLUYE alineado/iconos_higgsfield_dorado), ALBUM, LOGO (logo definitivo: no rediseñar), etc.
- `ARCHIVO/` · RESPALDOS (PSD antes de cada cambio) y VERSIONES ANTERIORES
- `empaquetar/` · catalogo.spec (PyInstaller), CREAR INSTALADOR WINDOWS.bat, windows/ (instalador C#), mac/
- `recursos/` · íconos, ilustraciones y realesrgan (motor IA de ampliación)
- `DOCUMENTACION/` · este mapa y su generador
- `../CATALOGO HD/` · JPG + PDF listos para enviar (fuera de PROGRAMA), lo hace herramientas/compilar_hd.py
- `../INSTALADOR/` · solo los instaladores vigentes (Windows .exe, Mac .dmg)

## Cómo se hace cada cosa

- **Abrir el programa:** python app.py   (o ABRIR CATALOGO.bat); pruebas: python catalogo_cinema.py --verificar | --captura | --ver | --editor
- **Regenerar CATALOGO HD:** python herramientas/compilar_hd.py   (~4 min, IA en GPU, caché en %APPDATA%/Catalogo Cinema Productions/hd)
- **Instalador Windows:** subir VERSION en rutas.py → empaquetar/CREAR INSTALADOR WINDOWS.bat /sinpausa → ../INSTALADOR (~2 min); borrar el viejo
- **Instalador Mac:** lo arma GitHub (.github/workflows) al subir; hoy 1.2.5
- **Cambiar un PSD de XV/Bodas:** copiar un script de herramientas/psd_xv_bodas (patrón: abrir, comandos, vista en _trabajo, --aplicar con respaldo); luego compilar_hd.py
- **PhotoCraft:** photocraft.Sesion(): configurar('', [CATALOGO]), abrir(psd) → info capas, lote([cmd(...)]), _pedir('doc.place'|'doc.inspect'), guardar(); solo escribe en %APPDATA%/…/trabajo; al mover una capa a otra mesa de trabajo se desplaza: moverla antes de transformar

## Archivos


### (raíz)
- `ABRIR CATALOGO.bat` (4 l.) 
- `ampliar.py` (72 l.) Ampliación con IA (súper-resolución) para que las páginas no se pixeleen al hacer zoom. · ejecutable, disponible, _lanczos, ampliar
- `app.py` (130 l.) Ventana principal: barra lateral (Catálogo, Editor, Enviar, Ajustes) con el mismo estilo que Comprobantes. · _Marca, Ventana, main
- `catalogo.py` (215 l.) El catálogo: secciones (carpetas de primer nivel), documentos PSD y sus páginas (mesas de trabajo), · Doc, escanear, _orden_natural, paginas_de, capas_de_pagina, _clave_archivo, _carpeta_mini, Indice
- `catalogo_cinema.py` (88 l.) Catálogo · Cinema Productions — punto de entrada. · _verificar, _captura
- `config.py` (179 l.) Ajustes del usuario (config.json) y ediciones guardadas de cada PSD (ediciones.json). · _leer, _escribir, cargar, guardar, Ediciones, vacia, firma, reemplazos, ajustar_ids, pasos

### DOCUMENTACION
- `DOCUMENTACION/generar_mapa.py` (132 l.) Mapa del código de Catálogo Cinema (para que Claude no relea todo). · lineas_fin, primera, analizar, archivos, main

### empaquetar
- `empaquetar/catalogo.spec` (80 l.) Receta de PyInstaller para Windows (carpeta con .exe) y Mac (.app).
- `empaquetar/CREAR APP MAC.command` (40 l.) Crea en CATAGOLO COMPLETO/INSTALADOR el instalador de Mac (ventana nativa, un clic):
- `empaquetar/CREAR INSTALADOR WINDOWS.bat` (29 l.) Crea en CATAGOLO COMPLETO\INSTALADOR:
- `empaquetar/crear_instalador_mac.sh` (78 l.) Arma el instalador de Mac del Catálogo (mismo método que Comprobantes / CineSlide) a partir de la app ya compi

### empaquetar/mac
- `empaquetar/mac/crear_fondo_dmg.py` (126 l.) Dibuja el fondo de la ventana del .dmg de Mac («Doble clic para instalar»), como el de CineSlide. · fuente, centrado, linea_mixta, fondo
- `empaquetar/mac/descargar_realesrgan_mac.sh` (18 l.) Descarga el ejecutable oficial de Real-ESRGAN ncnn Vulkan para macOS (BSD-3, xinntao/Real-ESRGAN, v0.2.5.0)
- `empaquetar/mac/dmg_ajustes.py` (38 l.) 

### empaquetar/windows
- `empaquetar/windows/construir_instalador.ps1` (77 l.) .NET Framework (viene con Windows) y le pega al final el programa comprimido en .zip.
- `empaquetar/windows/crear_ico.py` (55 l.) Rehace recursos/icono.ico: 64-256 px desde icono.png; 16-48 px desde una versión simplificada (una sola hoja, · render_svg, main
- `empaquetar/windows/instalador_windows.cs` (1198 l.) Instalador de Windows de Catalogo Cinema Productions, con el mismo método que el de CineSlide: un .exe propio

### (raíz)
- `envio.py` (309 l.) Exporta las páginas elegidas para el cliente en alta calidad: imágenes (JPG o PNG) y/o un solo PDF. · limpio, carpeta_envio, factor, tamano_final, archivo_hd, en_cache, segundos_estimados, _escribir, pagina_hd, guardar_pagina, _poner_dpi, exportar …
- `estado.py` (251 l.) Estado compartido por todas las pantallas: catálogo, índice, ediciones, selección para el envío y el · Trabajador, Estado
- `estilo.py` (450 l.) Sistema de diseño (2026): colores, superficies, píldoras, montos e íconos comunes a todas las pantallas. · degradado, c, alfa, tinta, boton_principal, mezclar, animar, salto, fuente_numeros, pixmap_icono, icono, Icono …

### herramientas
- `herramientas/actividades_franja.py` (69 l.) ACTIVIDADES (VERSION 3): en el borde de abajo de las páginas quedó una franja de 3 rectángulos planos · franja, procesar
- `herramientas/album_marco.py` (67 l.) ÁLBUM (PAGINA 1; en la 2 la foto llena la capa y no hay marco): la capa «Fotos sin marca de agua» (foto que ta · procesar
- `herramientas/alinear_servicios.py` (67 l.) Servicios de AUDIOVISUALES (Cafetería, Hoteles, Restaurante, Salón de belleza): misma plantilla, mismas posici · procesar
- `herramientas/auditar_editable.py` (112 l.) ¿Se puede editar todo el catálogo con el programa? Revisa cada página de cada PSD (no cambia nada): · visible, capas_visibles, main
- `herramientas/compilar_hd.py` (40 l.) Compila «CATALOGO HD» igual que el botón «Pulir todo el catálogo» del programa, pero sin abrir la ventana.
- `herramientas/corregir_textos.py` (161 l.) Correcciones de ortografía seguras para TODOS los PSD del catálogo (revisión del 20-11-2026). · _caso, corregir, _caja, _diferencia, _render, main
- `herramientas/fondos_medida.py` (54 l.) ACTIVIDADES · Fondos: la medida «2.20mts x 2.20mts» se corrigió (ediciones) a «2.20 m x 2.20 m», que es más co · main
- `herramientas/fondos_tilde.py` (79 l.) ACTIVIDADES · Fondos: el título dorado 3D dice «Diseño a eleccion» (es un objeto inteligente vectorial, no tex · main
- `herramientas/medir_alineacion.py` (99 l.) Alineación y simetría del catálogo (solo mide, no cambia nada). · medir, informe
- `herramientas/portafolio_ortografia.py` (89 l.) Portafolio de video (AUDIOVISUALES): faltas de ortografía corregidas DIRECTO en el PSD (siguen siendo texto ed · bounds, main
- `herramientas/preparar_hd_instalador.py` (42 l.) Copia liviana del catálogo HD para el instalador: solo las páginas en JPG (calidad 85, color completo 4:4:4, · main

### herramientas/psd_xv_bodas
- `herramientas/psd_xv_bodas/agrandar_lista.py` (136 l.) Agranda la lista «El paquete incluye» (íconos + títulos + detalles naranjas) en las 4 páginas de los catálogos · caja, filas_de, bbox, procesar, main
- `herramientas/psd_xv_bodas/agregar_detonadores.py` (114 l.) Paquete COMPLETO (Bodas y XV, VERSION 4): «BUZÓN DE AUDIO ★ O DETONADORES» y · buscar, caja, procesar, main
- `herramientas/psd_xv_bodas/aplicar_letrero.py` (116 l.) Propuesta 97 «Letrero colgante · crema» en el precio de los 4 paquetes de Bodas y XV años (VERSION 4). · svg_letrero, medidas, procesar, main
- `herramientas/psd_xv_bodas/chispa_icono_pulido.py` (76 l.) Cambia el ícono de CHISPA FRÍA (Completo pág. 4 y Exclusivo pág. 5, XV y Bodas) por chispa_v2.png: · medir, procesar
- `herramientas/psd_xv_bodas/completo_chispa.py` (128 l.) COMPLETO (Bodas y XV): la última fila pasa de «BUZÓN DE AUDIO ★ O DETONADORES» a «CHISPA FRÍA ★ / · caja, inc, capa, info_txt, cerca, procesar, main
- `herramientas/psd_xv_bodas/exclusivo_bodas_360_telefono.py` (99 l.) EXCLUSIVO de BODAS: en lugar de las 2 fotos de boda de abajo, las mismas tarjetas que XV (cabina 360 y teléfon · hojas, main
- `herramientas/psd_xv_bodas/fondo_negro.py` (81 l.) Ornamento (damasco) del fondo negro de la tarjeta en Bodas y XV: grupo «<Group>» dentro de la máscara de la ta · grupos_ornamento, comparar, aplicar
- `herramientas/psd_xv_bodas/icono_chispa_nuevo.py` (82 l.) Ícono nuevo de CHISPA FRÍA con el mismo estilo que los demás (blanco sólido + dorado, ancho completo). · oro, estrella, rayo, main

### herramientas
- `herramientas/reserva_cuenta.py` (59 l.) RESERVA TU FECHA: número de cuenta de PROMERICA corregido (dato del usuario, 17-12-2026): · capa, main
- `herramientas/reserva_pasos.py` (66 l.) RESERVA TU FECHA: la «p» de «en 4 pasos» caía encima del corazoncito dorado del fondo (entre los pasos 02 y 03 · caja, main

### (raíz)
- `photocraft.py` (237 l.) PhotoCraft (ArtCraft) en segundo plano: «photocraft-cli serve» abre los PSD, aplica los cambios, recorta · ErrorPhotoCraft, buscar_photocraft, Sesion

### PROPUESTAS/PROPUESTA BODAS
- `PROPUESTAS/PROPUESTA BODAS/construir_bodas.py` (403 l.) Propuesta Bodas: el PSD original + lo aprobado en Actividades (capas editables). · ruta_fuente, medidas, B, lista, boleto_svg, golden_svg, titulo, sin_limite, mono, sello_svg, rasgado_svg, precio …
- `PROPUESTAS/PROPUESTA BODAS/crear_bodas_fotos.py` (120 l.) Catálogo de BODAS = el diseño nuevo de XV (CATALOGO/QUINCEAÑOS/VERSION 4) con las fotos de boda · render, fotos_de, main

### PROPUESTAS/PROPUESTA BODAS/Propuestas cubrimos
- `PROPUESTAS/PROPUESTA BODAS/Propuestas cubrimos/generar_cubrimos.py` (122 l.) Propuestas para «CUBRIMOS TODO TU EVENTO / (SIN LÍMITE DE HORAS)».  python generar_cubrimos.py · render, main

### PROPUESTAS/PROPUESTA BODAS/Propuestas mono
- `PROPUESTAS/PROPUESTA BODAS/Propuestas mono/generar_monos.py` (113 l.) Recorta los 6 moños de Higgsfield (fondo blanco), les agrega la cinta horizontal y vertical y los monta en la  · recortar, nudo, montar, main
- `PROPUESTAS/PROPUESTA BODAS/Propuestas mono/mono_final.py` (102 l.) Moño 4 (negro con filo dorado) en alta: Real-ESRGAN ×4, sin fondo, con cinta horizontal y vertical. · celda, sin_fondo, banda, satin_negro, main

### PROPUESTAS/PROPUESTA BODAS/Propuestas precio
- `PROPUESTAS/PROPUESTA BODAS/Propuestas precio/cien_propuestas.py` (422 l.) 100 propuestas de precio, distintas del ticket rasgado: 35 formas × 3 acabados (oro, crema, negro), dibujadas · lienzo, fin, poly, f_circulo, f_roseta, f_estallido, f_poligono, f_hexagono, f_octagono, f_escudo, f_rombo, f_arco …
- `PROPUESTAS/PROPUESTA BODAS/Propuestas precio/generar.py` (143 l.) 6 propuestas para el bloque de precio de Bodas (INVERSIÓN · precio · Reserva con Q600), montadas sobre la pági · render, main
- `PROPUESTAS/PROPUESTA BODAS/Propuestas precio/generar20.py` (136 l.) 20 propuestas más (7 a 26) para el bloque de precio de Bodas, montadas sobre la página del paquete Completo. · laurel, main
- `PROPUESTAS/PROPUESTA BODAS/Propuestas precio/generar_blanco.py` (165 l.) Variantes en BLANCO del 5 (Boleto VIP).   python generar_blanco.py · hueco, boleto, g_talon, solo_g, main
- `PROPUESTAS/PROPUESTA BODAS/Propuestas precio/generar_ref.py` (171 l.) Boletos de precio inspirados en las 4 referencias del usuario (Black Friday, Golden ticket, flecha, party). · contorno, fila, barras, svg, golden, flecha, main
- `PROPUESTAS/PROPUESTA BODAS/Propuestas precio/ticket_variantes.py` (256 l.) Variantes pulidas del ticket rasgado del precio (página INTERMEDIO de XV), dibujadas sobre la página real. · fondo_sin_precio, degradado, mordidas, sombra, texto_c, texto_oro, papel, v0_actual, v1_borde_dorado, v2_talon, v3_negro_oro, v4_sello …

### PROPUESTAS/PROPUESTA BODAS/Propuestas titulo
- `PROPUESTAS/PROPUESTA BODAS/Propuestas titulo/generar_titulo.py` (116 l.) Propuestas para el título del paquete («COMPLETO») y la etiqueta «EL PAQUETE INCLUYE:».  python generar_titulo · render, main

### PROPUESTAS/PROPUESTA EXTRAS
- `PROPUESTAS/PROPUESTA EXTRAS/hora_extra.py` (68 l.) HORA EXTRA: el PSB original (E:/X/HORAS EXTRAS/PSD) pasado a PSD con mejoras pequeñas: · main
- `PROPUESTAS/PROPUESTA EXTRAS/reserva.py` (188 l.) RESERVA TU FECHA: la imagen plana (1536×1024) pasada a PSD editable en HD (3072×2048). · ampliar, limpiar, quitar_titulo, ajustar, Hoja, main

### PROPUESTAS/PROPUESTA RESOLUCION
- `PROPUESTAS/PROPUESTA RESOLUCION/subir_resolucion.py` (53 l.) Duplica la resolución de los PSD de menor tamaño del catálogo (textos y formas se vuelven a dibujar nítidos; · render, main

### PROPUESTAS/PROPUESTAS ACTIVIDADES
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/fondo.py` (48 l.) Fondo satinado claro (como el del catálogo) + confeti dorado tomado del original. · campo
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/generar.py` (281 l.) Propuestas del catálogo de ACTIVIDADES (muestra: portada, Cabina 360, Espejo mágico). · icono, fit_js, t3d, marco, pagina_mismo, portada_mismo, pagina_r4, portada_r4, bokeh, pagina_r5, portada_r5, html …

### PROPUESTAS/PROPUESTAS ACTIVIDADES/Original - INCLUYE alineado
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/Original - INCLUYE alineado/incluye.py` (291 l.) Catálogo de Actividades ORIGINAL: solo se rehace la lista «INCLUYE» (lado izquierdo). · zona, centrar_titulo, poner_titulo_limpio, quitar_sombra_cabezones, borrar, lista_png, main

### PROPUESTAS/PROPUESTAS ACTIVIDADES/Original - INCLUYE alineado/titulo_cabezones
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/Original - INCLUYE alineado/titulo_cabezones/alinear.py` (42 l.) Alinea el título limpio de Higgsfield con el original y deja solo las letras (PNG con transparencia).

### PROPUESTAS/PROPUESTAS ACTIVIDADES/Precios opcion 7
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/Precios opcion 7/aplicar_7.py` (192 l.) Aplica la barra de precios opción 7 (Higgsfield: negra festiva con cronómetro) a todas las actividades. · sacar, iconos, zona, limpiar, destello, barra_png, main

### PROPUESTAS/PROPUESTAS ACTIVIDADES/Propuestas precios (Higgsfield)
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/Propuestas precios (Higgsfield)/probar_en_pagina.py` (64 l.) Prueba rápida: pone cada propuesta de precios (Higgsfield) sobre la página de Espejo mágico · recorte, limpiar, main

### PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable/construir.py` (254 l.) Crea los PSD editables del catálogo de Actividades (VERSION 3) a partir de los originales (VERSION 2): · f, fuente, Constructor, ocultar, precios, lista, construir, main
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable/miniaturas_programa.py` (21 l.) Prepara en el PROGRAMA las miniaturas de los PSD de ACTIVIDADES › VERSION 3 (como hace al abrir).
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable/pc.py` (43 l.) Puente mínimo con «photocraft-cli serve» (JSON por línea). · PC
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable/prueba.py` (30 l.) 
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable/prueba2.py` (15 l.) 
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable/prueba3.py` (30 l.) 
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable/prueba4.py` (26 l.)  · p
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable/svgs.py` (80 l.) Piezas vectoriales (SVG) de la barra de precios opción 7. Medidas en px de la página HD (3400x4400). · barra_fondo, crono, destello, serpentina, boton
- `PROPUESTAS/PROPUESTAS ACTIVIDADES/PSD editable/verificar_programa.py` (45 l.) Verifica con el código del PROGRAMA del catálogo: capas editables, una edición de precio y exportación en Máxi

### PROPUESTAS/PROPUESTAS ALBUM
- `PROPUESTAS/PROPUESTAS ALBUM/maqueta_album.py` (290 l.) Maqueta de propuesta para el catálogo de Álbumes (Cinema Productions). · f, oro, texto, redondeado, fondo, logo, foto, album_abierto, estrella, sello, check, pagina_paquete …

### PROPUESTAS/PROPUESTAS ALBUM/Original con ajustes
- `PROPUESTAS/PROPUESTAS ALBUM/Original con ajustes/ajustar.py` (199 l.) Catálogo de Álbum original con ajustes pequeños (no rediseño). · foto, grow, pegar_foto, quitar_pbf, titulo_paquete01, precio_por_foto, main

### PROPUESTAS/PROPUESTAS ALBUM/Propuestas nuevas
- `PROPUESTAS/PROPUESTAS ALBUM/Propuestas nuevas/generar.py` (223 l.) Propuestas nuevas del catálogo de Álbumes (Cinema Productions). · book, p1_cover, p1, p2_cover, p2, pols, p3_cover, p3, html, main

### PROPUESTAS/PROPUESTAS ICONO PROGRAMA
- `PROPUESTAS/PROPUESTAS ICONO PROGRAMA/generar.py` (136 l.) Propuestas de ícono para el programa «Catálogo · Cinema Productions» (SVG 1024, vectorial). · base, foto, main

### PROPUESTAS/PROPUESTAS LOGO
- `PROPUESTAS/PROPUESTAS LOGO/_generador.py` (265 l.)  · find_font, font, glyph, text_width, text, text_arc, circ, masked, logo_a, logo_b, logo_c, logo_d …
- `PROPUESTAS/PROPUESTAS LOGO/_hoja.py` (67 l.)  · write_sheet

### (raíz)
- `rutas.py` (140 l.) Ubicaciones del programa: recursos incluidos (solo lectura), datos del usuario y salida. · _tiene_psd, buscar_catalogo, abrir, recurso, carpeta_hd, armar_pdfs_catalogo_hd, copiar_catalogo_hd, preparar_carpetas
- `ui_ajustes.py` (207 l.) Pantalla Ajustes: carpetas, PhotoCraft, calidad, tema y qué PSD se muestran en el catálogo. · aplicar_tema, Fila, AjustesInterface
- `ui_catalogo.py` (772 l.) Pantalla Catálogo (diseño 2026, tema vino): saludo y buscador arriba, secciones en píldoras, un banner · transparente, letra, escalada, dibujar_pix, Boton, Chip, Heroe, Miniatura, Encabezado, Anillo, FilaEnvio, PanelEnvio …
- `ui_editor.py` (577 l.) Pantalla Editor: abre un PSD del catálogo, muestra las capas de la página elegida (textos editables, fotos · ajustar_foto, FilaCapa, EditorInterface
- `ui_envio.py` (388 l.) Pantalla Enviar: las páginas elegidas (se ordenan arrastrándolas), nombre del cliente y formato · Delegado, EnvioInterface
