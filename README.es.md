<p align="center">
  <img src="docs/banner.es.svg" alt="VideoFetch · Tus vídeos, en tu equipo" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Español</b>
</p>

<p align="center">
  <a href="../../releases/latest"><img src="https://img.shields.io/badge/versi%C3%B3n-2.1.4-FF5A1F?style=flat-square&labelColor=121214" alt="Versión 2.1.4"></a>
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-FF5A1F?style=flat-square&labelColor=121214" alt="Windows 10 y 11">
  <img src="https://img.shields.io/badge/Android-7%20o%20posterior-FF5A1F?style=flat-square&labelColor=121214" alt="Android 7 o posterior">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencia-GPL--3.0-FF5A1F?style=flat-square&labelColor=121214" alt="Licencia GPL-3.0"></a>
</p>

<p align="center">
  <b>Descargador de vídeos para Windows y Android.</b><br>
  Pega los enlaces, elige formato y calidad, y pulsa <b>Descargar</b>.<br>
  Gratis, sin anuncios y sin registros: los archivos se guardan directamente en tu equipo.
</p>

<p align="center">
  <a href="../../releases/download/v2.1.4/VideoFetch-2.1.4-windows-x64.zip"><img src="https://img.shields.io/badge/Descargar%20para-Windows-FF5A1F?style=for-the-badge&labelColor=121214" alt="Descargar para Windows"></a>
  <a href="../../releases/download/v2.1.4/VideoFetch-2.1.4-android-arm64-v8a-release.apk"><img src="https://img.shields.io/badge/Descargar%20para-Android-FF5A1F?style=for-the-badge&labelColor=121214" alt="Descargar para Android"></a>
</p>

<p align="center">
  <img src="docs/captura.png" alt="Página Descargar de VideoFetch" width="48%">&nbsp;
  <img src="docs/captura-reducir.png" alt="Página Reducir peso de VideoFetch" width="48%">
</p>

## Índice

[Instalación](#instalación) · [Qué hace](#qué-hace) · [Cómo se usa](#cómo-se-usa) · [Nombres de los archivos](#nombres-de-los-archivos) · [Si una descarga falla](#si-una-descarga-falla) · [Actualizar](#actualizar) · [Para desarrolladores](#para-desarrolladores) · [Próximamente](#próximamente) · [Uso responsable](#uso-responsable) · [Autores](#autores) · [Licencia](#licencia)

## Instalación

No hay que instalar nada más: Python, yt-dlp y FFmpeg ya vienen incluidos.

### Windows

1. Descarga [`VideoFetch-2.1.4-windows-x64.zip`](../../releases/download/v2.1.4/VideoFetch-2.1.4-windows-x64.zip) (248 MB).
2. Descomprímelo donde quieras.
3. Abre **`VideoFetch.exe`**.

Necesitas Windows 10 u 11 de 64 bits y unos 650 MB libres.

> [!NOTE]
> El programa no está firmado, así que Windows puede avisarte la primera vez. Pulsa **Más información → Ejecutar de todas formas**.

### Android

1. Descarga [`VideoFetch-2.1.4-android-arm64-v8a-release.apk`](../../releases/download/v2.1.4/VideoFetch-2.1.4-android-arm64-v8a-release.apk) (57 MB) en el móvil.
2. Ábrelo y, si Android lo pide, permite instalar aplicaciones de ese origen.

Necesitas Android 7 o posterior y un procesador de 64 bits, como casi todos los móviles. Para emuladores y equipos Intel o AMD hay un APK `x86_64` en [la última versión](../../releases/latest).

## Qué hace

### En Windows y Android

| | |
|---|---|
| **Webs** | YouTube, TikTok, Instagram, X, Facebook, Vimeo, Twitch y las demás que admite [yt-dlp](https://github.com/yt-dlp/yt-dlp). |
| **Varios enlaces a la vez** | Un enlace por línea. Los repetidos se descargan una sola vez. |
| **Listas de reproducción** | Descarga todos los vídeos de una lista o solo el del enlace. |
| **Formato y calidad** | **MP4** en 720p, 1080p o Máxima (4K si el vídeo lo tiene), o **MP3** solo con el audio. |
| **Buscar** | Encuentra vídeos de YouTube sin salir de VideoFetch y añádelos a la descarga. |
| **Subtítulos** | Guarda los subtítulos de la web en un archivo `.srt`, en español o inglés. |
| **Historial** | Lo que has descargado, guardado solo en tu equipo. |
| **Aspecto** | En español o inglés, con temas Claro, Oscuro y AMOLED. |

### Solo en Windows

| | |
|---|---|
| **Listo para editar** | Los MP4 salen siempre en **H.264 + AAC**, el formato que abren Sony Vegas, Premiere y DaVinci Resolve. Si la web lo da en otro, VideoFetch lo convierte, con la tarjeta gráfica si es compatible. |
| **Subtítulos con IA** | Si la web no tiene subtítulos, los crea en tu equipo con Whisper y los traduce si hace falta. |
| **Reducir peso** | Comprime un vídeo que ya tienes para que ocupe menos y se vea igual. Ves el peso estimado antes de empezar y **nunca borra el original**. |
| **Nombre propio** | Una casilla por enlace para elegir el nombre de cada archivo. |

### Solo en Android

| | |
|---|---|
| **Compartir** | Envía un enlace a VideoFetch desde YouTube, TikTok u otra app con el botón Compartir. |
| **Reproductor** | Mira el vídeo antes de descargarlo. |
| **Segundo plano** | La descarga sigue aunque cierres la app, con su progreso en una notificación. |
| **Tema dinámico** | Usa los colores de tu fondo de pantalla en Android 12 o posterior. |

> [!NOTE]
> El modelo de IA de los subtítulos se descarga la primera vez que se usa: Rápida, unos 150 MB; Normal, unos 500 MB; Precisa, unos 1,5 GB. El vídeo no sale de tu equipo. Si hay que traducir, solo se envía el texto a Google Traductor.

## Cómo se usa

### Windows

1. En **Descargar**, pega un enlace por línea o pulsa **Cargar archivo** para leerlos de un `.txt`.
2. En **Ajustes**, elige el formato, la calidad y los subtítulos. Se recuerdan para la próxima vez.
3. Pulsa **Descargar** o `Ctrl + Enter`.
4. Al terminar, **Abrir carpeta** te lleva a los archivos. Están en `DOWNLOADS`, junto al programa, salvo que elijas otra carpeta.

**Ver actividad** muestra el progreso con detalle, y **Detener** para la descarga cuando quieras.

### Android

1. Comparte un enlace con VideoFetch, pégalo en **Descargar** o búscalo en **Buscar**.
2. En **Ajustes**, elige el formato, la calidad y los subtítulos.
3. Pulsa **Descargar**.

Los vídeos se guardan en `Movies/VideoFetch`, la música en `Music/VideoFetch` y los subtítulos en `Download/VideoFetch`.

## Nombres de los archivos

En Android, el archivo lleva el título del vídeo. En Windows depende de la web, salvo que escribas tú el nombre:

| Web | Nombre | Ejemplo |
|---|---|---|
| YouTube y otras | Título del vídeo | `Mi vídeo.mp4` |
| TikTok, Instagram, X, Facebook | Usuario con @ | `@usuario.mp4` |

VideoFetch **nunca sobrescribe** un archivo. En Windows, si el nombre ya existe, el primero pasa a `_01` y los nuevos son `_02`, `_03`… Los subtítulos llevan el mismo nombre que el vídeo.

## Si una descarga falla

VideoFetch lo reintenta solo de otras maneras. Si aun así no puede, prueba esto:

- **YouTube limita la conexión o pide confirmar que no eres un robot:** suele pasar con una VPN. Desconéctala o espera un rato.
- **El vídeo tiene restricción de edad o es solo para miembros:** hace falta tu sesión.
  - En Windows, VideoFetch usa la que tengas abierta en Firefox o Chrome. Lo eliges en **Ajustes → Cookies**, y con **No usar cookies** no la usa nunca.
  - En Android, importa un archivo `cookies.txt` en **Ajustes**.
- **Una web ha dejado de funcionar:** pulsa **Actualizar yt-dlp** en **Ajustes**.

VideoFetch no guarda ni envía contraseñas. Si algunos enlaces de un grupo fallan, solo esos se quedan en la lista para reintentarlos.

¿Sigue sin funcionar? [Cuéntanoslo](../../issues) con el enlace y el mensaje que aparece.

## Actualizar

- **Windows:** en **Ajustes**, **Buscar actualizaciones** te dice si hay una versión nueva. Descomprímela en otra carpeta y copia en ella las carpetas `APP` y `DOWNLOADS` de la anterior para conservar tus ajustes y tus vídeos.
- **Android:** instala el APK nuevo encima. Se conservan los ajustes y el historial.

Los cambios de cada versión están en el [CHANGELOG](CHANGELOG.es.md).

## Para desarrolladores

<details>
<summary><b>Ejecutar el programa de Windows desde el código</b></summary>

<br>

Solo en este caso necesitas [Python 3.13](https://www.python.org/downloads/), [FFmpeg](https://ffmpeg.org/download.html) (con `ffprobe`) y [Node.js](https://nodejs.org/), los tres en el PATH.

1. Descarga el código: **Code → Download ZIP** o `git clone`.
2. Abre **`02_ACTUALIZAR.cmd`** una vez. Instala yt-dlp, Whisper y las demás piezas en `SISTEMA\`.
3. Abre **`01_DESCARGAR.cmd`**.
4. *(Opcional)* **`03_CREAR_ACCESO_DIRECTO.cmd`** crea un acceso directo en el escritorio.

</details>

<details>
<summary><b>Usarlo desde la consola</b></summary>

<br>

```bat
python APP\descargador.py
python APP\descargador.py --quality 1080 --output "D:\Vídeos" ENLACE
python APP\descargador.py --mp3 ENLACE
python APP\descargador.py --srt --srt-lang es --whisper-model medium ENLACE
python APP\descargador.py --playlist ENLACE
python APP\descargador.py --help
```

</details>

<details>
<summary><b>Pruebas</b></summary>

<br>

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install yt-dlp -c windows/constraints.txt
python -m unittest discover -s tests -v
```

GitHub Actions las ejecuta en Windows y Linux con cada cambio, y también las de Android cuando cambia la app.

</details>

<details>
<summary><b>Estructura del proyecto</b></summary>

<br>

```
VIDEOFETCH
├── APP\                          Programa de Windows
│   ├── interfaz.py               Ventana
│   ├── descargador.py            Descargas y modo consola
│   └── idiomas.py                Textos en español e inglés
├── android\                      App de Android
├── windows\                      Preparación del ZIP de Windows
├── tests\                        Pruebas del programa de Windows
├── docs\                         Imágenes de esta página
├── .github\workflows\            Pruebas y creación de las versiones
├── 01_DESCARGAR.cmd              Abre la ventana desde el código
├── 02_ACTUALIZAR.cmd             Instala o actualiza las piezas en SISTEMA\
├── 03_CREAR_ACCESO_DIRECTO.cmd   Acceso directo en el escritorio
└── 00_LEEME.txt                  Guía rápida
```

</details>

<details>
<summary><b>Tecnologías y diseño</b></summary>

<br>

| | Windows | Android |
|---|---|---|
| **Lenguaje** | Python 3.13 | Kotlin |
| **Ventana** | Tkinter, con las pautas de Fluent 2 | Jetpack Compose, con Material 3 |
| **Descarga** | yt-dlp y curl_cffi | yt-dlp con `youtubedl-android` |
| **Vídeo y audio** | FFmpeg | FFmpeg |
| **Subtítulos con IA** | faster-whisper y deep-translator | — |

Un solo color de señal, el naranja `#FF5A1F`, sobre fondo grafito `#0B0B0C`.

</details>

Para compilar la app de Android, consulta [`android/README.md`](android/README.md).

## Próximamente

- [ ] Subtítulos con IA en Android
- [ ] *Reducir peso* en Android
- [ ] GIF de la aplicación en marcha

## Uso responsable

VideoFetch es una herramienta para guardar **vídeos propios o con permiso de su autor**.
Respeta los derechos de autor y las normas de cada web. El proyecto **no se salta
protecciones DRM** ni restricciones de acceso: si un vídeo está protegido, no lo descarga.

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
