<p align="center">
  <img src="docs/banner.es.svg" alt="VideoFetch · Tus vídeos, en tu equipo" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Español</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/versi%C3%B3n-2.1.4-FF5A1F?style=flat-square&labelColor=121214" alt="Versión 2.1.4">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-FF5A1F?style=flat-square&labelColor=121214" alt="Windows 10 y 11">
  <img src="https://img.shields.io/badge/Python-3.13-FF5A1F?style=flat-square&labelColor=121214" alt="Python 3.13">
  <img src="https://img.shields.io/badge/licencia-GPL--3.0-FF5A1F?style=flat-square&labelColor=121214" alt="Licencia GPL-3.0">
</p>

<p align="center">
  <b>Descargador de vídeos de escritorio para Windows, con ventana propia.</b><br>
  Pega los enlaces, elige formato y calidad, y pulsa <b>Descargar</b>.<br>
  Sin anuncios y sin registros: los archivos se guardan directamente en tu equipo.
</p>

<p align="center">
  <img src="docs/captura.png" alt="Ventana de VideoFetch" width="420">
  <img src="docs/captura-reducir.png" alt="Pantalla Reducir peso de VideoFetch" width="420">
</p>

---

## Índice

- [Qué hace](#qué-hace)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Pruebas](#pruebas)
- [Cómo se usa](#cómo-se-usa)
- [Nombres de los archivos](#nombres-de-los-archivos)
- [Si una descarga falla](#si-una-descarga-falla)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Tecnologías](#tecnologías)
- [Diseño](#diseño)
- [Próximamente](#próximamente)
- [Uso responsable](#uso-responsable)
- [Autores](#autores)
- [Licencia](#licencia)

---

## Qué hace

| | |
|---|---|
| **Webs** | YouTube, TikTok, Instagram, X, Facebook, Vimeo, Twitch y todas las que admite [yt-dlp](https://github.com/yt-dlp/yt-dlp). |
| **Varios enlaces a la vez** | Un enlace por línea. Los repetidos se descargan una sola vez. |
| **Listas de reproducción** | Interruptor **Lista** junto a la calidad: descarga todos los vídeos de una lista. Apagado (por defecto), solo descarga el vídeo del enlace. |
| **Formato** | **MP4** (vídeo con audio) o **MP3** (solo audio, con la miniatura como carátula). |
| **Calidad** | **720p**, **1080p** o **Máxima** (4K si el vídeo lo tiene). Funciona igual con vídeos horizontales y verticales. |
| **Listo para editar** | Los MP4 salen siempre en **H.264 + AAC**, el formato que abren Sony Vegas, Premiere y DaVinci Resolve, y del que Windows muestra la miniatura. Si la web lo da en otro formato, se convierte al terminar (usa la tarjeta gráfica NVIDIA, Intel o AMD si la hay). |
| **Subtítulos (SRT)** | Con el botón **SRT** encendido, también te llevas `nombre.srt` en el idioma elegido con el pequeño selector **ES / EN** de al lado (por defecto, el de la ventana). El selector **Rápida / Normal / Precisa** elige el modelo de IA. Usa los subtítulos de la web si los hay (YouTube, incluida su traducción automática, y TikTok); si no (Instagram, X…), **los crea con IA (Whisper)** en tu equipo y los traduce si hace falta (la traducción usa Google Traductor: solo se envía por Internet el texto de los subtítulos). |
| **Reducir peso** | El botón *Reducir peso* comprime un vídeo que ya tienes para que ocupe menos y se vea igual. Lo arrastras o lo eliges, escoges **Compatible (H.264)** o **Máximo ahorro (H.265)**, la resolución (**Original**, **1080p** o **720p**) y ves el peso estimado antes de empezar. Guarda `nombre_reducido.mp4` a su lado y **nunca borra el original**. |
| **Una sola pista de audio** | Si el vídeo trae varias pistas, se queda solo la principal. |
| **Idioma** | Ventana en **español** o **inglés**: botones **ES / EN** arriba, junto a la versión. La primera vez usa el idioma de Windows y después recuerda tu elección. |
| **Temas** | **Claro**, **Oscuro** (el original) y **AMOLED** (negro puro). Se elige en **Ajustes** y se recuerda. |
| **Actividad** | El botón *Ver actividad* muestra el progreso, la velocidad, el tiempo restante, la resolución conseguida y los avisos. **Herramientas** escribe las versiones de yt-dlp, FFmpeg, ffprobe y Node. Se puede detener en cualquier momento. |
| **Actualizaciones** | Botones **Buscar actualizaciones** y **Actualizar yt-dlp** en la cabecera. La comprobación es manual y solo consulta la última versión publicada en GitHub; no envía datos del equipo. |
| **Carpeta de destino** | Por defecto `DOWNLOADS\`; con **Cambiar carpeta** eliges otra y se recuerda para la próxima vez. El interruptor **Abrir al terminar** abre la carpeta al acabar. |
| **Historial** | Botón **Historial** con las últimas 50 descargas: abre su carpeta o vuelve a poner el enlace en la lista. Se guarda solo en tu equipo. |

## Ejecutable portátil (Windows)

Descarga **`VideoFetch-2.1.4-windows-x64.zip`** desde [Releases](../../releases), descomprime la carpeta y ejecuta **`VideoFetch.exe`**.

Incluye Python, yt-dlp, FFmpeg/ffprobe y Node: no hace falta instalar Python ni ejecutar `02_ACTUALIZAR.cmd`. Los ajustes, historial y actividad se guardan en `APP\` junto al exe y las descargas van a `DOWNLOADS\`. El exe no está firmado, así que SmartScreen puede pedir confirmación (**Más información → Ejecutar de todas formas**).

## Requisitos

- **Windows 10 u 11**
- **[Python 3.13](https://www.python.org/downloads/)** (marca *Add Python to PATH* al instalarlo)
- **[FFmpeg](https://ffmpeg.org/download.html)** (con `ffprobe`) en el PATH
- **[Node.js](https://nodejs.org/)** en el PATH (lo usa yt-dlp para algunos vídeos de YouTube)
- Conexión a Internet
- *(Botón SRT)* `02_ACTUALIZAR.cmd` instala Whisper; el modelo de IA se descarga la primera vez que se usa: Rápida ~150 MB, Normal ~500 MB, Precisa ~1,5 GB. Con tarjeta NVIDIA va mucho más rápido, pero no es obligatoria.

## Instalación

1. Descarga el proyecto: botón verde **Code → Download ZIP**, o la última versión en **[Releases](../../releases)**.
2. Descomprímelo donde quieras. La carpeta se puede mover: todas las rutas son relativas.
3. Abre **`02_ACTUALIZAR.cmd`** una vez. Instala yt-dlp y sus piezas en la carpeta `SISTEMA\`.
4. Abre **`01_DESCARGAR.cmd`** y se abrirá la ventana.
5. *(Opcional)* Abre **`03_CREAR_ACCESO_DIRECTO.cmd`** para tener VideoFetch en el escritorio con su icono.

> [!TIP]
> Si te saltas el paso 3, `01_DESCARGAR.cmd` se da cuenta de que falta yt-dlp y te ofrece instalarlo.

## Pruebas

Las pruebas usan solo la biblioteca estándar de Python y necesitan `yt-dlp` instalado:

```bat
python -m pip install yt-dlp
python -m unittest discover -s tests -v
```

GitHub Actions las ejecuta en Windows y Linux con cada cambio.

## Cómo se usa

1. **01 · Enlaces**: pega un enlace por línea o pulsa **Cargar archivo** para leerlos de un `.txt`. Dentro del cuadro tienes los iconos de *pegar* y *limpiar*.
2. **02 · Formato**: MP4 o MP3.
3. **03 · Calidad**: 720p, 1080p o Máxima (solo en MP4). El botón pequeño **SRT** de al lado: en verde = guarda también los subtítulos en `.srt`; el selector **ES / EN** elige su idioma. El interruptor **Lista** descarga todos los vídeos de una lista.
4. **04 · Nombre del archivo** *(opcional)*: una casilla por enlace. Vacía = nombre automático.
5. **05 · Destino**: `DOWNLOADS\` por defecto; pulsa **Cambiar carpeta** para elegir otra. Se recuerda.
6. Pulsa **Descargar** (o `Ctrl + Enter`). Al terminar, **Abrir carpeta** te lleva a los archivos.
7. **ES / EN** (arriba a la derecha) cambia el idioma al momento, sin perder lo que hayas escrito. La ventana recuerda su tamaño y posición. Al final de la tarjeta eliges el tema **Claro / Oscuro / AMOLED**.
8. **Historial** (abajo) muestra las últimas descargas guardadas en tu equipo.

También funciona desde la consola:

```bat
python APP\descargador.py
python APP\descargador.py --lang en
python APP\descargador.py --srt --srt-lang en --whisper-model medium
python APP\descargador.py --playlist
python APP\descargador.py --output "D:\Vídeos"
```

Opciones útiles: `--output CARPETA` (destino), `--srt-lang es|en`, `--whisper-model base|small|medium` y `--playlist`.

## Nombres de los archivos

| Web | Nombre | Ejemplo |
|---|---|---|
| YouTube y otras | Título del vídeo | `Mi vídeo.mp4` |
| TikTok, Instagram, X, Facebook | Usuario con @ | `@usuario.mp4` |

- **Nunca sobrescribe**: si el nombre ya existe, el primero pasa a `_01` y los nuevos son `_02`, `_03`…
- El MP3 y el MP4 de un mismo vídeo pueden compartir nombre.
- Los subtítulos llevan el mismo nombre que el vídeo: `Mi vídeo.mp4` + `Mi vídeo.srt`.

## Si una descarga falla

VideoFetch lo reintenta solo, en este orden:

1. **Normal**, sin cookies.
2. **Modo incógnito** (redes sociales): sin datos guardados e imitando a Chrome con `curl_cffi`.
3. **Con tu sesión del navegador** (Firefox o Chrome, se elige en **Ajustes → Cookies**): para vídeos con edad, solo para miembros o directos recién terminados. Elige **No usar cookies** para saltarte este paso.

VideoFetch no guarda ni envía contraseñas: solo usa la sesión abierta en tu equipo. Si YouTube cambia algo y deja de funcionar, abre `02_ACTUALIZAR.cmd`.

Si en un lote falla algún enlace, los que ya se descargaron se quitan de la lista y quedan solo los fallidos para reintentarlos.

Si la ventana da algún error, queda apuntado en `APP\videofetch_errores.log`.

## Estructura del proyecto

```
VIDEOFETCH
├── 00_LEEME.txt                  Instrucciones rápidas
├── 00_README_EN.txt              Instrucciones rápidas en inglés
├── 01_DESCARGAR.cmd              Abre la ventana
├── 02_ACTUALIZAR.cmd             Instala / actualiza yt-dlp en SISTEMA\
├── 03_CREAR_ACCESO_DIRECTO.cmd   Acceso directo en el escritorio
├── APP\
│   ├── interfaz.py               Ventana (Tkinter)
│   ├── descargador.py            Lógica de descarga (también modo consola)
│   ├── idiomas.py                Todos los textos en español e inglés
│   └── videofetch.ico            Icono
├── DOWNLOADS\                    Aquí se guardan los vídeos
├── SISTEMA\                      yt-dlp, Whisper y dependencias (se crea con 02_ACTUALIZAR)
│   └── modelos_ia\               Modelo de IA de subtítulos (se descarga la primera vez)
├── docs\                         Imágenes del README
├── tests\                        Pruebas automáticas
├── .github\workflows\tests.yml   Pruebas en GitHub Actions
├── README.md / README.es.md     Este documento (inglés / español)
├── CHANGELOG.md / CHANGELOG.es.md
├── requirements.txt
└── LICENSE
```

## Android

App nativa en Kotlin + Jetpack Compose + Material 3 con `youtubedl-android` y FFmpeg incluidos (v2.1.4). Incluye compartir/pegar enlaces, MP4 listo para editar (H.264 + AAC), MP3, 720p/1080p/Máxima, listas, subtítulos SRT ES/EN, descarga en segundo plano, nombres sin sobrescribir, reintentar fallidos, actualizar yt-dlp y temas Claro/Oscuro/AMOLED/Dinámico (Material You) con rediseño Material 3 completo, navegación inferior flotante, Ajustes agrupados, importación de cookies.txt, fuentes Outfit/Roboto Mono de Google, actualización automática de yt-dlp al abrir e historial. En cada release hay un APK firmado por arquitectura (`arm64-v8a` para casi todos los móviles, `x86_64` para emuladores y equipos Intel/AMD) y un APK debug. Sin Whisper IA local todavía.

Código, estado y compilación: [`android/README.md`](android/README.md).

## Tecnologías

| | |
|---|---|
| **Python 3.13** | Lenguaje del programa |
| **Tkinter** | Ventana de escritorio, con diseño propio |
| **yt-dlp** | Descarga desde cientos de webs |
| **FFmpeg** | Unir, convertir y reducir vídeo y audio |
| **curl_cffi** | "Modo incógnito" que imita a Chrome |
| **faster-whisper** | IA que pasa la voz a texto (Whisper) para los subtítulos |
| **deep-translator** | Traducción de los subtítulos |

## Diseño

Windows sigue las directrices de **Microsoft Fluent 2** dentro de Tkinter: barra lateral NavigationView, cabeceras con Segoe UI Variable, tarjetas de 8 px, interruptores Fluent, diálogos de elección y anillo de foco visible. Android usa Material 3 con Outfit.

Tres temas: **Oscuro** (grafito original), **Claro** y **AMOLED** (negro puro), con un solo color de señal, el naranja `#FF5A1F` (variante oscura accesible en textos del tema claro). Contraste AA en textos y foco visible.

| Color | Uso |
|---|---|
| ![#0B0B0C](https://img.shields.io/badge/%20-0B0B0C-0B0B0C?style=flat-square) `#0B0B0C` | Fondo |
| ![#121214](https://img.shields.io/badge/%20-121214-121214?style=flat-square) `#121214` | Tarjetas |
| ![#F4F4F5](https://img.shields.io/badge/%20-F4F4F5-F4F4F5?style=flat-square) `#F4F4F5` | Texto |
| ![#A1A1AA](https://img.shields.io/badge/%20-A1A1AA-A1A1AA?style=flat-square) `#A1A1AA` | Texto secundario |
| ![#FF5A1F](https://img.shields.io/badge/%20-FF5A1F-FF5A1F?style=flat-square) `#FF5A1F` | Acento: botón *Descargar* y opciones elegidas |

## Próximamente

- [x] Ventana y README en inglés (v1.1.0)
- [x] Comentarios del código en inglés
- [x] Subtítulos SRT, con IA (Whisper) si la web no los da (v1.2.0)
- [x] *Reducir peso*: comprimir vídeos que ya tienes (v1.3.0)
- [x] Actualizaciones, historial, listas, subtítulos configurables y opciones de consola (v1.4.0)
- [x] App nativa Android, temas Claro/Oscuro/AMOLED y mejoras Material 3 / Fluent (v2.1.4)
- [ ] GIF de la aplicación en marcha
- [ ] Versión `.exe` que no necesite Python instalado
- [x] Pruebas automáticas (nombres de archivo, repetidos, elección de calidad)
- [x] Aviso de nuevas versiones y actualizar yt-dlp desde la ventana
- [x] Listas de reproducción (interruptor Lista)

## Uso responsable

VideoFetch es una herramienta para guardar **vídeos propios o con permiso de su autor**.
Respeta los derechos de autor y las normas de cada web. El proyecto **no se salta
protecciones DRM** ni restricciones de acceso: si un vídeo está protegido, lo avisa y no lo descarga.

## Autores

| | Papel | GitHub |
|---|---|---|
| **Juan Bautista Galisteo Marqués** | Autor y responsable del proyecto | [@juangalisteo](https://github.com/juangalisteo) |
| **Juan Manuel Casado Triguero** | Colaborador | [@juanmacasado](https://github.com/juanmacasado) |

## Licencia

Distribuido bajo la **Licencia Pública General de GNU v3.0** (GPL-3.0 o posterior). Consulta el archivo [LICENSE](LICENSE).

Puedes usar, estudiar, compartir y modificar VideoFetch. Si repartes una versión modificada,
también tiene que publicarse bajo la GPL y con su código fuente.

Copyright © 2026 Juan Bautista Galisteo Marqués y Juan Manuel Casado Triguero.
Las versiones 1.0.0 y 1.1.0 se publicaron con licencia MIT.

<p align="center"><sub>VideoFetch v2.1.4 · Juan Bautista Galisteo Marqués y Juan Manuel Casado Triguero</sub></p>
