# Historial de versiones

[English](CHANGELOG.md) · **Español**

Todos los cambios importantes de VideoFetch se apuntan aquí.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y versiones según [Semantic Versioning](https://semver.org/lang/es/).

## [1.3.0] · 05-12-2026

### Añadido
- **Botón «Reducir peso»**, junto a «Ver actividad». Abre una pantalla para comprimir un vídeo
  que ya está en el equipo:
  - se arrastra el vídeo o se elige con «Elegir vídeo»; se ven su foto, peso, tamaño, duración y formato;
  - dos modos: **Compatible (H.264)**, que se abre en cualquier programa, y **Máximo ahorro (H.265)**,
    que ocupa menos pero algunos programas no lo abren. Se recuerda el último elegido;
  - antes de empezar muestra el peso estimado según lo comprimido que venga el vídeo, y avisa si el
    ahorro va a ser pequeño;
  - usa la tarjeta gráfica NVIDIA, Intel o AMD si la hay; si no, el procesador. Se puede cancelar;
  - guarda `nombre_reducido.mp4` en la misma carpeta y **nunca borra el original**. Si la copia
    pesa casi lo mismo, no la guarda y lo avisa;
  - en Máximo ahorro mete una foto del vídeo como portada, para que Windows la enseñe sin la
    extensión HEVC de pago;
  - al terminar compara antes, ahora y lo ahorrado.
- `02_ACTUALIZAR.cmd` instala también `tkinterdnd2`, necesario para arrastrar vídeos. Sin él,
  la pantalla funciona igual con el botón «Elegir vídeo».

### Cambiado
- Al pegar enlaces (icono de pegar o Ctrl+V) se quedan solo los enlaces, uno por línea: sirve para
  textos copiados de Telegram con fecha y nombre delante.

## [1.2.0] · 31-10-2026

### Añadido
- **Botón SRT de subtítulos** al lado de la calidad (pequeño; rojo apagado, verde encendido,
  se recuerda). Guarda `nombre.srt` junto al vídeo, en el idioma de la ventana:
  - primero, los subtítulos de la propia web (YouTube, incluida su traducción automática, y TikTok);
  - si la web no los tiene (Instagram, X, TikTok sin subtítulos…), se **crean con IA
    (Whisper)** en tu equipo, con la tarjeta NVIDIA si la hay, y se traducen si hace falta.
- Modo consola: `--srt`.
- `02_ACTUALIZAR.cmd` instala también las piezas de IA (faster-whisper, deep-translator) y
  guarda lo que muestra en `APP/videofetch_actualizar.log`.

### Cambiado
- **Licencia cambiada de MIT a GPL-3.0 o posterior**, de acuerdo los dos autores.
  Las versiones 1.0.0 y 1.1.0 siguen disponibles con licencia MIT.
- `01_DESCARGAR.cmd` detecta la primera vez sin yt-dlp y ofrece instalarlo
  (antes la ventana no se abría y no avisaba hasta abrir `02_ACTUALIZAR.cmd`).
- Mensajes más claros cuando no hay enlaces o uno no es válido (dice cuál).
- El cuadro de enlaces mide siempre 5 líneas; si hay más, se baja dentro de él y siempre
  se ve la línea en la que escribes. Al ocultar la actividad, la ventana vuelve a su tamaño.
- Se recuerda la última calidad elegida (720p / 1080p / Máxima) para la próxima vez.
- Se aceptan enlaces pegados sin `https://` (`youtube.com/...`, `youtu.be/...`).

## [1.1.0] · 30-10-2026

### Añadido
- **Selector de idioma ES / EN** arriba, a la izquierda de la versión. Cambia toda la
  ventana al momento sin perder lo escrito (enlaces, formato, calidad, nombres y actividad).
- La primera vez usa el idioma de Windows; después recuerda la elección.
- Todos los textos (ventana, avisos, actividad y modo consola) en `APP/idiomas.py`.
- Modo consola en inglés con `--lang en` (y `--name` como alias de `--nombre`).
- Registro de errores de la ventana en `APP/videofetch_errores.log`.
- README, historial de versiones y guía rápida (`00_README_EN.txt`) en inglés.

### Cambiado
- Comentarios y descripciones del código traducidos al inglés (sin cambios en el código).

## [1.0.0] · 30-10-2026

Primera versión publicada.

### Añadido
- Ventana de escritorio (Tkinter) con diseño grafito y naranja `#FF5A1F`.
- Descarga de varios enlaces a la vez (uno por línea, sin repetidos).
- Formatos **MP4** y **MP3** (con carátula).
- Calidades **720p**, **1080p** y **Máxima**, también para vídeos verticales.
- MP4 siempre en **H.264 + AAC**, compatible con editores de vídeo; conversión
  con tarjeta gráfica (NVIDIA, Intel o AMD) cuando la hay.
- Nombres automáticos (título o `@usuario`), sin sobrescribir nunca (`_01`, `_02`…).
- Nombre propio opcional para cada enlace.
- Reintentos automáticos: modo incógnito y cookies de Firefox o Chrome.
- Avisos claros de DRM y webs no compatibles.
- Panel *Ver actividad* con progreso, resolución conseguida y botón *Detener*.
- Modo consola (`APP\descargador.py`).
- Accesos `01_DESCARGAR`, `02_ACTUALIZAR` y `03_CREAR_ACCESO_DIRECTO`.
