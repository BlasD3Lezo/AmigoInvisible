# Amigo Invisible · 10 rutas facilitas fuera de Montorio (web para iPhone)

Una sola pantalla con las 10 rutas: casilla para marcar, distancia, desnivel, dificultad (1–5 ★),
botón **Ruta Wikiloc**, botón **GPX** (descarga) y, al completar, foto compartida con el amig@ invisible. Pestaña **Mapa** con cada ruta en su punto de salida.

## 1. Datos reales de las rutas
1. Los 10 GPX ya están en `gpx/` como `ruta-01.gpx` … `ruta-10.gpx` (mismo orden que la lista).
2. Ejecuta: `python3 -I tools/process_gpx.py`
   Calcula distancia, desnivel positivo y dificultad de cada track y reescribe `routes.js`.
   Las rutas sin GPX quedan como [Pendiente].
3. Dificultad = esfuerzo (km + desnivel/100) con cortes en 25 · 40 · 58 · 80. Para subir una ruta muy técnica,
   pon `"tech": 5` (o 10) en `tools/rutas.json` y vuelve a ejecutar el paso 2.

## 2. Publicar en GitHub Pages
1. Crea un repositorio público (p. ej. `reto-rutas`) y sube **el contenido de esta carpeta** (`index.html` debe quedar en la raíz).
2. Settings → Pages → Source: `main` / `/ (root)`.
3. Tu URL: `https://TU-USUARIO.github.io/reto-rutas/`
4. Cada vez que cambies algo (nuevos GPX, `routes.js`), vuelve a subirlo. La app se actualiza sola al abrirla con conexión.

## 3. Instalar en el iPhone (con Safari)
Abre la URL → botón Compartir → **Añadir a pantalla de inicio**. Se abre a pantalla completa, con icono, y funciona sin conexión.

## 4. Foto para el amig@ invisible
Al marcar una ruta se pide una foto (se reduce a ~1600 px) y se abre la hoja de compartir del iPhone para enviarla
al amig@ invisible (WhatsApp, Mensajes…). Al compartirla, la ruta queda marcada. Ya no se envía nada por correo.

## 5. Mapa
Usa Leaflet (incluido en `lib/`) con teselas de OpenStreetMap / OpenTopoMap: necesita internet para ver el fondo del mapa.
Los puntos de salida y los tracks salen de los GPX (`tools/process_gpx.py` los guarda en `routes.js`).
