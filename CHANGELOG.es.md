# Historial de versiones

[English](CHANGELOG.md) · **Español**

Todos los cambios importantes de VideoFetch se apuntan aquí.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/)
y versiones según [Semantic Versioning](https://semver.org/lang/es/).

## [2.1.5] · 29-12-2026

### Cambiado
- Windows: el código está repartido en archivos pequeños, con la configuración y los textos aparte. El programa se usa igual que antes.
- Windows: cada versión se crea siempre con las mismas piezas (FFmpeg y paquetes de Python), para que una actualización ajena no la estropee. yt-dlp se sigue pudiendo actualizar desde **Ajustes**.
- Las guías `00_LEEME.txt` y `00_README_EN.txt` y la página del proyecto explican cómo usar el programa ya preparado, sin instalar nada más.
- Versión 2.1.5 en escritorio, Android y documentación; `versionCode` Android 8. La app de Android no tiene más cambios.

### Corregido
- Windows: la rueda del ratón ya solo mueve la página que ves. Antes movía también las demás, y Ajustes podía aparecer ya bajado.
- Windows: con varios enlaces, la lista de nombres avanza de línea en línea con la rueda, en vez de saltarse varias.
- Windows: **Ctrl+Enter** ya no empieza una descarga mientras se reduce un vídeo.
- Windows: con varios enlaces se ven hasta cuatro casillas de nombre a la vez. Antes solo se veía una. La ventana crece para que **Descargar** siga a la vista.
- Windows: en **Historial** y **Reducir peso**, los nombres largos se acortan por el medio y ya no tapan los botones. Las frases que no caben siguen en otra línea.

## [2.1.4] · 29-12-2026

Incluye también todo lo de la 2.1.3, que solo salió como versión de prueba.

### Añadido
- Windows: opción **No usar cookies** en **Ajustes → Cookies**, para que VideoFetch no use nunca la sesión de tu navegador. Firefox sigue siendo la opción inicial.
- Windows y Android: si YouTube limita las descargas o pide comprobar que no eres un robot, VideoFetch lo reintenta solo de otra manera y te avisa.
- Android: si una descarga llega al límite de 6 horas al día que pone Android 15 o posterior con la app cerrada, queda en pausa y te avisa. Al abrir la app sigue por donde iba.

### Cambiado
- Android: el APK pesa menos de la mitad (de 119 a 57 MB). Ahora hay uno por arquitectura: `arm64-v8a` para casi todos los móviles y `x86_64` para emuladores y equipos Intel/AMD.
- Android: trae yt-dlp 2026.12.12 y, al actualizar la app, sustituye el del móvil si es más antiguo.
- Android: la primera apertura ya no se queda bloqueada unos 13 segundos. El motor de descarga se prepara en segundo plano.
- Android: los ajustes y las listas se desplazan con más fluidez.
- Windows y Android: más comprobaciones de seguridad en las actualizaciones, los enlaces, los archivos temporales y las páginas web que abre la app.
- Versión 2.1.4 en escritorio, Android y documentación; `versionCode` Android 7.

### Corregido
- Android: cerrar y volver a abrir la app durante una descarga ya no la empieza por duplicado.
- Android: la app ya no se cierra con un error al llegar a ese límite de 6 horas.
- Android: si YouTube bloquea la conexión, la app lo explica y dice qué hacer, en vez de mostrar un error técnico cortado.
- Android: el botón de desenfoque aparece desactivado, y explica por qué, cuando no tiene efecto (tema AMOLED o Android 11 y anteriores).
- Windows: el historial encuentra los archivos que cambian de nombre al descargar otro vídeo que se llama igual.
- Windows: la ventana ya no se congela al cargar un vídeo en **Reducir peso**.
- Windows: el texto en inglés de 720p decía que ocupaba mucho más espacio, y es al revés.

## [2.1.3] · 28-12-2026

### Añadido
- Página **Buscar** en Windows dentro del sidebar Fluent 2: búsqueda en YouTube con yt-dlp (`ytsearch12`), tarjetas con miniatura, título, canal y duración, y botón **Añadir** a la cola de descarga.
- La búsqueda TikTok experimental con WebView en Android detecta ahora **captcha** e **inicio de sesión**, muestra un aviso claro, persiste cookies/almacenamiento DOM y hace `flush` de cookies al cargar la página.

### Cambiado
- Windows necesita `pillow` para las miniaturas de búsqueda (añadido a `requirements.txt` y a la lista de paquetes de `02_ACTUALIZAR.cmd`).
- Versión 2.1.3 en escritorio, Android y documentación; `versionCode` Android 6.

## [2.1.2] · 28-12-2026

### Añadido
- Android: **deslizar entre pestañas** con `HorizontalPager` (Descargar, Buscar, Listas, Historial, Ajustes), sincronizado con la navegación inferior y la barra superior.
- **Animaciones predictivas de vuelta**: `enableOnBackInvokedCallback` y `PredictiveBackHandler` para volver de pestaña y cerrar el reproductor, con escala/alfa progresivas; la vuelta al inicio usa el gesto predictivo del sistema Android.
- **Abrir con VideoFetch** para enlaces de YouTube y TikTok: YouTube abre la vista previa de Buscar; TikTok muestra título, autor y miniatura con oEmbed y reproduce dentro con yt-dlp/ExoPlayer.
- **Búsqueda TikTok experimental con WebView** en Ajustes → Experimental (desactivada por defecto): selector YouTube/TikTok en Buscar, WebView visible para captcha/login, extracción JS de vídeos, vista previa interna y añadir a descarga.
- **Reproductor interno de YouTube más rápido**: prefetch del primer resultado, caché de URLs por vídeo y calidad, espera al prefetch en curso, caché de yt-dlp y `--no-check-formats`, y uso de cookies de YT.
- **Acerca de mejorado**: línea GPL-3.0-or-later, enlace al código fuente y autores; eliminado “sin cuentas/sin anuncios/sin telemetría” en Android y pie de Windows cambiado a GPL-3.0-or-later.

### Cambiado
- Versión 2.1.2 en escritorio, Android y documentación; `versionCode` Android 5.
- Release unificada: ejecutable portable de Windows y APK de Android salen juntos.

### Corregido
- Intent filters de Abrir con para YouTube/TikTok y vista previa con la app ya abierta mediante `onNewIntent`.
- Errores y reinicio de estado en la vista previa de Buscar al abrir enlaces externos.

## [2.1.1] · 28-12-2026

### Añadido
- **Buscar** en Android reconoce enlaces de YouTube (`watch?v=`, `youtu.be`, `/shorts/`, `/live/`, `/embed/`): muestra título, canal y miniatura mediante oEmbed en una tarjeta para previsualizar antes de descargar o añadir a la lista de descarga.
- El placeholder y el estado vacío de Buscar indican que se puede pegar un enlace de YouTube.

### Cambiado
- Línea de release unificada: el ejecutable portable de Windows y los APK de Android salen juntos en una sola release `v2.1.1`.
- `versionCode` Android 4 y versión 2.1.1 en escritorio, Android y documentación.

## [2.1.0] · 28-12-2026

### Añadido
- **Nuevo logo de VideoFetch** (Play → Download): `.ico` de Windows, icono de ventana, iconos Android normales/adaptativos/monochrome, marca en la app y banners del README.
- Pestaña Android **Buscar en YouTube**: búsqueda rápida directa por InnerTube con fallback automático a yt-dlp, miniaturas, título, canal, duración y botón **Añadir** a la lista de descarga.
- **Reproductor interno Android** con ExoPlayer/Media3: sin WebView ni app de YouTube; overlay centrado a pantalla completa, rotación, pantalla siempre encendida, controles propios, doble toque lateral −10 s / +10 s, toque central play/pausa y selector de calidad (Auto 480p / 480p / 720p / 1080p), más **Añadir a descarga** desde el reproductor.
- **Descargas seguras en segundo plano**: la cola activa se guarda y se reanuda tras un cierre inesperado, los archivos parciales continúan y Atrás durante la descarga minimiza en vez de cerrar.
- **Progreso de descarga Android**: barra real y porcentaje en la notificación y en la tarjeta Descargar.
- **Blur Android**: barra superior difuminada sobre el contenido al hacer scroll y navegación inferior flotante (Haze), con interruptor **Desenfoque** en Ajustes activado por defecto; fallback sólido en Android < 12.
- **Rendimiento de Buscar**: campo local, modelo inmutable, peticiones Coil de tamaño fijo, tarjetas planas, tipos de contenido lazy y menor coste de blur.
- **Ajustes Android**: nuevo interruptor de desenfoque; títulos duplicados corregidos en `Historial`/`Listas` y textos de ayuda más claros.

### Cambiado
- Versión 2.1.0 en escritorio, Android y documentación; `versionCode` Android 3.
- Navegación y reproductor Android con controles propios e iconos Outfit/Roboto Mono.

### Corregido
- Colores y sombra de la navegación cristal en modo claro.
- Los toques del reproductor ya no se cuelan a los resultados de búsqueda.
- Placeholder de enlaces duplicado y puntos `·` entre frases.
- Títulos duplicados `Historial`/`Listas` dentro de las tarjetas.
- Atrás vuelve a la pestaña anterior; en el reproductor cierra primero la reproducción.

## [2.0.0] · 28-12-2026

### Añadido
- **App nativa Android** en `android/`: Kotlin, Jetpack Compose y Material 3 con `youtubedl-android`
  y FFmpeg incluidos. Compartir/pegar enlaces, MP4 listo para editar (H.264 + AAC), MP3,
  720p/1080p/Máxima, listas, subtítulos SRT ES/EN, descarga en segundo plano con notificación,
  guardado en MediaStore sin sobrescribir, reintentar fallidos y actualizar yt-dlp.
- Las releases Android incluyen **APK debug (debuggable)** y **APK release firmada no debuggable**.
- **Selector de tema: Claro / Oscuro (el original) / AMOLED** en Windows y Android, guardado en ajustes; Android añade **Dinámico** (colores del fondo de pantalla de Material You en Android 12+).
- Interfaz Android reimaginada con Material 3: navegación inferior flotante con Descargar, Listas, Historial y Ajustes; pantalla principal centrada en enlaces, resumen y botón de descarga; tarjetas tonales y tipografía/roles Material.
- **Importar cookies en Android**: elige un archivo Netscape `cookies.txt`, actívalo o desactívalo y elimínalo desde Ajustes; yt-dlp lo usa para vídeos privados o con restricciones.
- Android incluye **Outfit** (fuente geométrica moderna de Google Fonts, estilo Google Sans) para toda la tipografía Material y **Roboto Mono** para el registro, funcionando sin conexión; licencias en `android/licenses/`.
- Ajustes Android rehecho como lista Material agrupada con selectores en hoja inferior para formato, calidad, idioma de subtítulos y tema; sección Motor con actualización automática silenciosa al abrir (activada por defecto) y actualización manual de yt-dlp; historial de actividad persistente.
- Android: pestaña **Buscar en YouTube** con búsqueda plana de yt-dlp (actualizado al abrir), tarjetas de resultados y vista previa interna con ExoPlayer sin abrir YouTube ni WebView.
- Windows: **ejecutable portátil** `VideoFetch.exe` (`VideoFetch-2.0.0-windows-x64.zip`): paquete PyInstaller con Python, yt-dlp, FFmpeg/ffprobe y Node incluidos; no hace falta instalar Python. Compilado en GitHub Actions.
- Windows: **rediseño completo Fluent 2 en Tkinter** con barra de navegación lateral (Descargar, Reducir peso, Historial, Ajustes), cabeceras de página, tarjetas de 8 px, tipografía Segoe UI Variable, interruptores Fluent y anillos de foco.
- Ajustes de Windows rehechos desde cero: tarjetas agrupadas con filas seleccionables y diálogos de elección Fluent para formato, calidad, idioma de subtítulos, modelo de IA, tema, idioma y cookies; acciones de mantenimiento en su propia tarjeta.
- Windows: **Historial** ahora es una página dentro de la app; la página Descargar se centra en enlaces, nombres, destino y la acción principal.
- Windows: foco de teclado al estilo Fluent y anillo de foco visible en botones, selectores y toggles;
  mejor contraste del texto secundario.
- Android: `SegmentedButton` y `FilterChip` Material 3, objetivos táctiles de 48 dp, estado accesible,
  ancho máximo centrado para tablets/plegables e iconos de barras según el tema.
- Listas en Android, recibir otro enlace compartido con la app abierta y emparejar SRT por vídeo.
- Aviso **Toast** al pulsar **Actualizar yt-dlp** en Android (y diálogo en Windows) indicando si se ha instalado una versión nueva o si ya estaba al día; Android además actualiza yt-dlp automáticamente al abrir, en silencio y por defecto.

### Cambiado
- Versión 2.0.0 en escritorio, Android y documentación.
- El tema claro usa un naranja más oscuro accesible para texto/foco; el naranja de marca queda para rellenos.
- El layout Android sustituye los botones personalizados que se estiraban por `FilterChip` Material,
  corrigiendo el botón **Lista** gigante en pantallas pequeñas.

### Corregido
- El botón **Lista** de Android ya no se estira por todo el ancho dentro del scroll.
- Menos ruido visual y mejor accesibilidad táctil en Android.
- `versionCode` de Android sube a 2 para la nueva línea de releases.

## [1.4.0] · 28-12-2026

### Añadido
- Botones **Buscar actualizaciones** y **Actualizar yt-dlp** en la cabecera. La comprobación es
  manual y solo consulta la última versión publicada en GitHub; sin telemetría.
- **Carpeta de destino** configurable con **Cambiar carpeta**, se recuerda, e interruptor
  **Abrir al terminar**.
- Botón **Historial** con las últimas 50 descargas: abrir carpeta/archivo, reutilizar enlace,
  quitar una entrada o borrar el historial. Se guarda solo en el equipo.
- Descarga opcional de **listas de reproducción** con el interruptor **Lista** (o `--playlist` en consola).
- Subtítulos en español o inglés independientes del idioma de la ventana y modelo Whisper a elegir:
  **Rápida** (`base`), **Normal** (`small`) o **Precisa** (`medium`).
- Reducir peso: resolución de salida **Original**, **1080p** o **720p**.
- Si un lote termina con fallos, se quitan de la lista los enlaces descargados y quedan solo los fallidos.
- Velocidad y tiempo restante en la barra de estado; progreso en el título de la ventana.
- Botón **Herramientas** y `--check` muestran versiones/rutas de yt-dlp, FFmpeg, ffprobe y Node.
- Consola: `--output`/`--destino`, `--srt-lang` y `--whisper-model`; acepta esquemas en mayúsculas
  y enlaces separados por comas o punto y coma.
- Botón **Cargar archivo** y `Ctrl+O` para leer enlaces de un `.txt`; `Ctrl+A` selecciona todos.
- La ventana recuerda su tamaño/posición y el último formato (MP4/MP3).
- Botones **Abrir archivo** en el historial y en el resultado de Reducir peso.

### Cambiado
- El registro de actividad ya no añade una línea en blanco al cambiar de idioma.
- `02_ACTUALIZAR.cmd` sigue para actualizar todo; la ventana puede actualizar solo yt-dlp.

### Corregido
- `--lang=en` se ignoraba en la consola.
- Detener y Ctrl+C ahora detienen FFmpeg durante la conversión para editores y otros pasos largos.
- Reducir peso: ya no aparece una estimación antigua al cambiar de vídeo o modo; las pruebas se
  escriben en un archivo temporal y se cancelan antes.
- Al renombrar un vídeo a `_01` ya no se sobrescribe un `.srt` existente.
- El contador y las casillas de nombre tratan los enlaces duplicados normalizados como uno solo.
- Limpieza más robusta de procesos FFmpeg, modelos Whisper inválidos y archivos de enlaces UTF-16.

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
