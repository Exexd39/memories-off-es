# Memories Off (PSP) en español

Traducción de fans del japonés al español, hecha con ayuda de IA.

## Jugar

El parche y los pasos están en [`parche/`](parche/LEEME.md). Hace falta tu propia ISO del juego: aquí no hay ninguna.
¿Encontraste un error? Abre un *issue* con una captura.

## Cambiar la traducción

La ISO y los archivos del juego no están aquí. Con la ISO japonesa (ULJM-05334) en `juego_og/`:

```bash
python3 herramientas/prepara.py      # una sola vez: saca del juego lo necesario
python3 herramientas/construye.py    # arma salida/Memories_Off_ES.iso
```

Hace falta Linux con `7z`, `gcc`, `python3`, `numpy` y `Pillow`.

## Abrir el editor

```bash
herramientas/editor/abrir.sh
```

Se abre en el navegador (`http://127.0.0.1:7709/`), pero todo funciona en este PC, sin internet. Para cerrarlo,
Ctrl+C en la terminal. La primera pantalla explica qué se puede tocar y qué no.

- **Sin spoilers**: difumina los textos hasta que abres uno. Viene activado.
- **Guardar**: Ctrl+Enter guarda y pasa al siguiente, Ctrl+S guarda, Esc cancela.
- **Avisos**: textos que no caben o tienen algo distinto del original. Si algo rompería el juego, no deja guardarlo.
- **Dibujos y letreros**: descarga el PNG, retócalo y súbelo con el mismo tamaño.
- **Deshacer**: quita el último guardado, y se puede repetir.
- **Crear ISO** y **Probar**: arma `salida/Memories_Off_ES.iso` y la abre en PPSSPP.

## En una PSP física

Copiar `salida/Memories_Off_ES.iso` a la carpeta `ISO` de la tarjeta. Hace falta custom firmware (el programa del
juego va sin cifrar).

## Archivos

- `texto/guion/ESCENA.txt`: guion y decisiones, `n|texto` (n = número de frase dentro de la escena).
- `texto/nombres.txt` quién habla · `titulos.txt` capítulos y finales · `menus.txt` menús, avisos, álbum, música y créditos · `atajos.txt` lista de atajos.
- `imagenes/es/*.png`: letreros y dibujos en español. `imagenes/rotulos.py` y `dibujos.py` los generan; `fuentes/` son letras libres (OFL).
- `herramientas/construye.py`: arma la ISO en unos segundos; los avisos quedan en `salida/avisos.txt`.
- `herramientas/verifica.py`: compara la ISO con la original (archivos, código de las escenas y punteros).
- `juego_og/`: ISO original, no se modifica. `trabajo/`: archivos sacados del juego. `salida/`: ISO en español. Ninguna está en git.

Quedan en japonés a propósito: voces, nombres del equipo en los créditos y letras de las canciones.

## Cómo se escribe el guion
- No se escriben ni el nombre, ni las comillas de fuera, ni los códigos finales (%K %P %N %O): los pone el constructor.
- Los códigos de en medio (%T30, %LC, %FS, %FE, %K) sí se copian. `%N` a mano solo si hace falta un salto fijo.
- Citas con `"..."` normales: salen como “ ” en la narración y ‘ ’ dentro de un diálogo.
- Las frases de solo puntos se ponen solas. Las repetidas (`=` en el volcado) se copian de la otra escena.
- El corte de línea es automático (452 px, 3 líneas); si no cabe, se parte en dos ventanas y sale en `salida/avisos.txt`.
- `『…』` y `（…）` llevan sus comillas o paréntesis solos si se cierran en la misma línea; si no, se escriben a mano. Una línea que cierra una cita abierta antes termina con una sola `"`; una que la abre para cerrarla después empieza con una sola `"`.
- Epílogos (AF01-AF06): texto a pantalla completa, 10 líneas por página; se centra y se parte solo.
- Un `%` suelto se escribe normal: el constructor lo cambia por el signo que admite el juego.

## Estilo
- Español neutro latinoamericano, tuteo. Honoríficos: -san, -chan, -kun, senpai, sensei. Narra Tomoya en primera persona y en pasado (presente cuando el original es inmediato).
- Mismos nombres en todo: Mikami Tomoya, Hizuki Ayaka, Imasaka Yue, Futami Shion, Ibuki Minamo, Kirishima Koyomi, Otowa Kaoru, Inaho Shin, Inami Ken, Shirakawa Hotaru, Shirakawa Shizuru, Tobise Tomoe, Suzuna Takano, Minami Tsubame, Soma Nozomi.
- 智ちゃん Tomo-chan · 彩ちゃん Aya-chan · 唯笑ちゃん Yue-chan · 三上さん/くん Mikami-san/-kun · 幼なじみ amigo/a de la infancia · 澄空学園 Instituto Sumisora · 購買 la cooperativa (tienda de la escuela) · 屋上 la azotea.

## Lo técnico
- Mismo motor que Never7. Programa sin cifrar y con dirección fija (0x8900000): los parches están en `herramientas/boot_es.py` y el BOOT parcheado va también como EBOOT (en PSP física hace falta custom firmware).
- Tildes: bytes A1-DF, cambiados en `CCC/JIS2UCS.BIN`; la fuente es la incluida (`JP8.PGF`), con anchos proporcionales.
- El japonés 「」（） se conserva en los datos (el juego lo usa para la placa del nombre) y se ve como “ ” ( ).
- Las escenas pueden pasar de 64 KB: zona nueva de 128 KB y byte alto en la instrucción de texto.
- Menús (`menus.py`): los textos se guardan compactos donde estaban los japoneses y al arrancar se despliegan en memoria nueva, detrás del programa (0x9B50000-0x9BA0000: escena, menús, historial, opciones y ancho de cada letra). Las listas, fichas y créditos avanzan con el ancho real de cada letra.
- Imágenes: en `ETC_MEM1` la imagen está en el `.T2P`; en `BG_M1` y `EV_M1`, en el `.BIP` (el `.T2P` es la miniatura). `python3 herramientas/imagenes.py sacar NOMBRE` extrae una.

## Para probar en PPSSPP
- `herramientas/reabre.sh [iso]`: la abre en el escritorio 9, sin sonido, y llega al menú. `herramientas/ve.sh circle s:1 @` pulsa, espera y captura en `trabajo/img/m.png`.
- `prueba_escena.py ESCENA`, `prueba_textos.py ESCENA:n,n-n` y `prueba_final.py ESCENA` ponen una escena, unas frases o unos créditos en lugar del prólogo de `trabajo/prueba.iso`.
- `resiste.py SEGUNDOS`: juega solo con salto forzado y avisa si algo se queda parado.
- `python3 herramientas/dump.py ESCENA [desde [hasta]]`: muestra el japonés.
