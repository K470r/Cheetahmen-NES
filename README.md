# Cheetahmen-NES

*The Cheetahmen* es el juego 52 de *Action 52*, un cartucho de NES con 52 juegos. Salió con muchos errores. Este proyecto lo saca del cartucho, lo pone en su propia ROM y lo repara, para jugarlo en la misma consola: una NES con flashcart, MiSTer o un emulador.

**Aquí no hay ninguna ROM ni se dan enlaces a una.** Necesitas tu propio volcado de *Action 52*. El parche toma de él los datos del juego.

- [Qué se arregló](#qué-se-arregló)
- [Qué necesitas](#qué-necesitas)
- [Crear la ROM con el parche ya hecho](#crear-la-rom-con-el-parche-ya-hecho) (lo más fácil)
- [Generar el parche desde el código](#generar-el-parche-desde-el-código)
- [Problemas comunes](#problemas-comunes)

## Qué se arregló

Errores del juego original:

- **Diagonal:** los personajes no caminaban en diagonal. El juego solo atendía una dirección a la vez.
- **Música:** se callaba cada vez que golpeabas o te golpeaban. Ahora suenan la música y el golpe al tiempo.
- **Zonas de golpe:** no coincidían con los dibujos. Ahora el golpe llega hasta la punta del arma o del puño, y el cuerpo cubre al personaje.
- **Vida:** el juego ya ponía una marca por cada punto de vida, pero con un dibujo vacío. Ahora se ven cuatro corazones.
- **Vidas y puntaje:** solo salían en la tarjeta antes de cada nivel. Ahora se ven mientras juegas, también en los cuartos secretos.
- **Barreras invisibles (etapa 1):** ya se camina por toda la arena dibujada, y Aries no se queda atrapado en el muro junto a la escalera.
- **Salto infinito (etapas 2 y 3):** golpeando en el aire se podía volver a saltar sin tocar el piso, y pasarse etapas enteras por arriba. Ya no.
- **Jefes que no dejaban terminar (etapas 2, 4 y 6):** si el último golpe se lo dabas al tocarlo, el jefe moría y la etapa se quedaba ahí para siempre. Ahora termina.
- **El pozo de la etapa 5:** llevaba a un nivel que no existe, con el fondo roto. Ahora el cuarto secreto sigue a la etapa 6.
- **Etapa 4:** al empezar, el fondo parpadeaba en amarillo y otros colores hasta tres segundos. Ahora empieza con sus colores.
- **Número de etapa:** la tarjeta podía decir "LEVEL 3" en la 4 y "LEVEL 5" en la 6 después de un cuarto secreto.
- **Cambio de etapa:** se quedaba sonando una nota mientras cargaba, y se veía la pantalla a medio dibujar.
- **Caída de la etapa 2:** el fondo se ve completo, y Aries ya no se queda caminando en el aire al pasar bajo una roca.
- **Fondo:** ya no salta a media imagen.
- **Ataques a la izquierda:** Hércules (etapa 4) y Apolo (etapa 5) ya no se corren de lado al atacar.
- **Presentación de Apolo:** su texto salía sin letras y ahora se lee.

Cambios para jugar mejor:

- **Un final:** el original volvía al menú sin decir nada después del último jefe. Ahora cuenta qué pasó con el Dr. Morbis y los mutantes en ocho escenas, y el tema del juego cierra en tono mayor. A, B o Start pasan cada escena, y THE END espera a Start.
- **ROM propia:** arranca directo en la introducción de The Cheetahmen. En el menú, "MAIN MENU" pasa a ser "INTRO".
- **Botones:** B golpea o dispara y A salta, al revés que el original. La etapa 1 no tiene salto, tampoco en el original.
- **Start** omite la introducción y el texto que presenta a cada personaje.
- **Después de un golpe** hay un momento sin daño.

Lo que sigue como en el original: tocar a un enemigo lo elimina y te quita un corazón, y cada enemigo da 100 puntos (400 en la etapa 4). Los hoyos con cuarto secreto de las etapas 1, 3 y 5 siguen siendo atajos: dan una vida y pasan a la etapa siguiente.

En [`NOTAS.md`](NOTAS.md#fallos-conocidos-revisados) está la lista de los fallos conocidos del juego, uno por uno, con lo que se encontró en cada caso.

## Qué necesitas

1. **Tu volcado de Action 52** para NES. Las instrucciones lo llaman `action52.nes`.
2. **Este repositorio:** botón verde **Code**, luego **Download ZIP**, y descomprime la carpeta.
3. **Python 3** para Windows, desde [python.org](https://www.python.org/downloads/). No hay que instalar nada más. También puedes usar un programa de parches, sin Python (opción B).

### Comprobar tu volcado

Pon `action52.nes` en la carpeta del repositorio, junto a este README. Abre la carpeta en el Explorador, escribe `cmd` en la barra de la dirección y pulsa Enter. En esa ventana:

```
certutil -hashfile action52.nes SHA1
```

| Volcado | Tamaño | SHA-1 |
|---|---|---|
| con cabecera NES 2.0 | 2 097 168 bytes | `0b5da363f74c7d3753fcd4891e9041a892287842` |
| sin los 16 bytes de cabecera | 2 097 152 bytes | `1ab28d69739bdd50da544554c7da43dde5939777` |

Si te sale otro valor, puede que solo cambie la cabecera. La opción A sirve también en ese caso, porque mira únicamente los datos del juego y te avisa si no son los correctos.

## Crear la ROM con el parche ya hecho

El parche es **`parche/Cheetahmen-NES.bps`**.

### Opción A: con Python

En la misma ventana:

```
py fuente\parche.py action52.nes parche\Cheetahmen-NES.bps Cheetahmen.nes
```

Al terminar dice `Listo` y muestra el SHA-1 de la ROM. Tiene que ser el que está en [`parche/SHA1.txt`](parche/SHA1.txt).

En Linux o macOS:

```
python3 fuente/parche.py action52.nes parche/Cheetahmen-NES.bps Cheetahmen.nes
```

### Opción B: con un programa de parches

Sirve cualquiera que aplique BPS, como [Floating IPS](https://github.com/Alcaro/Flips) o [Rom Patcher JS](https://github.com/marcrobledo/RomPatcher.js), que funciona en el navegador. Elige `action52.nes` como ROM original y `parche/Cheetahmen-NES.bps` como parche, y guarda el resultado como `Cheetahmen.nes`.

Estos programas exigen el volcado con la cabecera exacta de la primera fila de la tabla. Si lo rechazan, usa la opción A.

### Jugar

Copia `Cheetahmen.nes` a tu flashcart, a la carpeta `games/NES` de MiSTer o ábrelo en tu emulador.

No le cambies el nombre al `.bps` para ponerle `.nes`: el parche no es el juego.

## Generar el parche desde el código

Esto crea la ROM y el parche otra vez a partir de tu volcado y del código de `fuente/`:

```
py fuente\construir.py action52.nes salida
```

En Linux o macOS: `python3 fuente/construir.py action52.nes salida`

En la carpeta `salida` quedan tres versiones, cada una con su ROM y su parche:

| Archivos | Contenido |
|---|---|
| `Cheetahmen-1-separado` `.nes` y `.bps` | solo el juego en su propia ROM, con la jugabilidad original |
| `Cheetahmen-2-diagonal-musica` `.nes` y `.bps` | lo anterior, con la diagonal, la música y los botones cambiados |
| `Cheetahmen-3-completo` `.nes` y `.bps` | todos los arreglos |

`Cheetahmen-3-completo.bps` es idéntico a `parche/Cheetahmen-NES.bps`. Para comprobarlo en Windows:

```
fc /b salida\Cheetahmen-3-completo.bps parche\Cheetahmen-NES.bps
```

Comparte solo el parche `.bps`, nunca los `.nes`.

## Problemas comunes

- **"Este volcado no sirve":** el archivo no tiene los mismos datos que el volcado de la tabla. Puede ser otra versión del cartucho o un volcado dañado.
- **`py` no se reconoce:** falta instalar Python, o hay que cerrar y volver a abrir la ventana después de instalarlo.
- **"No such file or directory":** la ventana no está en la carpeta del repositorio, o Windows esconde la extensión y el archivo se llama `action52.nes.nes`.
- **MiSTer avisa "NES header not found":** el archivo que cargaste no es la ROM. Casi siempre es el `.bps` con otro nombre.

## Datos técnicos

NES 2.0, mapper 1 (MMC1, SLROM), 256 KB PRG + 128 KB CHR, sin RAM extra ni batería. Probado en emulador y en un MiSTer real. Falta probarlo en una NES real.

- `fuente/`: el código de los arreglos y un ensamblador 6502 pequeño.
- `parche/`: el parche BPS y el SHA-1 de la ROM que produce. El parche lleva el código nuevo, los dibujos nuevos del final y unos 1 700 bytes de las voces de golpe, convertidas desde el sonido original a otro formato. Todo lo demás lo copia de tu volcado.
- `pruebas/`: herramientas de medición con jsnes 3.1.0 y una simulación del core de MiSTer.
- [`NOTAS.md`](NOTAS.md): cómo funciona el juego por dentro y cada arreglo en detalle.
