# Face to Face · Daft Punk con Todd Edwards

Desglose musical en español de dos compases de Discovery (2001). Dura 1 min 45 s y se exporta en formato 4:5 a 1080 × 1350, 30 fps, con audio estéreo. El análisis se concentra en once canciones de este pasaje.

[Ver en GitHub Pages](https://sharellano-rgb.github.io/daft-punk-face-to-face/) · [Descargar el proyecto editable](https://github.com/sharellano-rgb/daft-punk-face-to-face/archive/refs/heads/main.zip) · [Ver el MP4](face-to-face.mp4)

Elige una portada en el reproductor para saltar a la canción de origen. En 01:33 se alternan la reconstrucción y la grabación de Daft Punk. El video termina con la portada de Discovery.

## Cómo generar el video

Usa Python 3.11 o posterior y FFmpeg con libx264 y AAC en el PATH. Abre una terminal en la carpeta que contiene este archivo y ejecuta en orden los siguientes comandos.

```sh
python -m pip install -r requirements.txt
python build.py
python draw.py
python draw.py render
python generar_capitulos.py
```

El primer script prepara el audio, las formas de onda y plan.json. El segundo crea proof.jpg para revisar la composición de las 26 escenas. El render genera face-to-face.mp4 y reemplaza cualquier exportación anterior con ese nombre.

El último comando actualiza los capítulos, la guía sonora y el índice del sitio. El archivo audio.zip se lee directamente. Para probar el reproductor en tu equipo, ejecuta `python -m http.server 8000 --bind 127.0.0.1` y abre [localhost](http://localhost:8000/).

## Edición

- Ajusta los puntos de entrada, las duraciones y los cambios de tono en la tabla cuts de build.py. Cada fila guarda inicio de escena, duración de escena, inicio del corte y duración del corte en segundos, seguidos del ajuste en semitonos.
- Cambia el guion en las llamadas cover, grid, pair y mosaic de build.py. Los tiempos de layer se expresan en pulsos a 117.88 BPM. La función pitch de tune.py cambia la velocidad y la altura juntas.
- Modifica las portadas, los colores y los créditos musicales en songs. Las imágenes están junto al código. El diseño y las animaciones están en draw.py.
- Si solo quieres retocar un texto, puedes editar plan.json después de ejecutar build.py y volver a ejecutar draw.py render. Una nueva ejecución de build.py regenerará ese archivo.
- El código sintetiza bombo, caja y hi-hat. La reconstrucción es ilustrativa. Las notas y los tiempos son aproximaciones al pasaje y no provienen de una sesión de estudio de Daft Punk.

## Fuentes y créditos

- [Análisis de @Nostroah en X](https://x.com/Nostroah/status/2131796004521603208). Referencia para la selección de temas y origen de los fragmentos de las once grabaciones que se recortan, afinan y reordenan. ref.wav dentro de audio.zip contiene esos extractos en WAV con silencio fuera de las ventanas usadas para conservar los tiempos de referencia.
- [Daft Punk, Face to Face](https://www.deezer.com/search/Daft%20Punk%20Face%20to%20Face). Extracto de la vista previa de Deezer para la comparación con la mezcla publicada, en 1d.wav dentro de audio.zip.
- [Historia de la grabación y del título](https://en.wikipedia.org/wiki/Face_to_Face_(Daft_Punk_song)). El motivo de «Christopher Robin» se escucha en House at Pooh Corner, de Loggins & Messina.
- Las portadas provienen de las fichas de Apple Music y Deezer. Las grabaciones y las imágenes pertenecen a sus respectivos titulares. El proyecto no incluye licencias para su redistribución.
- DM Sans se incluye con su licencia en OFL.txt.

## Índice de escenas

- 00:00 · Face to Face
- 00:04 · House at Pooh Corner · Loggins & Messina
- 00:09 · ¿Qué dice la voz?
- 00:15 · All Along the Watchtower · Dave Mason
- 00:18 · Faith in the Families · Poco
- 00:22 · El final del loop
- 00:26 · Evil Woman · Electric Light Orchestra
- 00:30 · Un acorde, dos cortes
- 00:34 · Body and Soul · Firefall
- 00:38 · Una nota, cuatro alturas
- 00:42 · Sometimes a Love Goes Wrong · Carrie Lucas
- 00:45 · Tres guitarras
- 00:49 · Jisco Dazz · Herbie Mann
- 00:52 · Un poco más lento
- 00:56 · La batería crece
- 01:00 · Todavía falta algo
- 01:04 · Silence and I · The Alan Parsons Project
- 01:07 · It Keeps You Runnin’ · The Doobie Brothers
- 01:10 · Everybody’s Next One · Steppenwolf
- 01:13 · Tres en un solo golpe
- 01:17 · Old and Wise · The Alan Parsons Project
- 01:21 · Pregunta y respuesta
- 01:25 · Sin batería
- 01:29 · Las 11 canciones
- 01:33 · ¿Qué cambia?
- 01:41 · Face to Face

