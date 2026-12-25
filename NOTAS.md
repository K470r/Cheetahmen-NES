# Cheetahmen (Action 52, juego 52): notas técnicas
Volcado: sha1 0b5da363f74c7d3753fcd4891e9041a892287842, 1,5 MB PRG + 512 KB CHR, mapper 228 (NES 2.0).
Direcciones de abajo: banco de la etapa 1 si no se dice otra cosa; en los demás bancos el código es casi igual, con otras direcciones (se buscan por patrón).

## Mapa
- Latch del mapper 228: A13 espejo, A12-11 chip, A10-6 página de 16 KB, A5 modo 16 KB, A3-0 + D1-0 banco CHR de 8 KB. El menú lanza el juego con $870D, dato 2.
- Pares de páginas (32 KB): 16 etapa 1 y menú, 18 etapa 2 (Aries); 20 y 22 etapas 3 y 4 (Hércules); 24 y 26 etapas 5 y 6 (Apolo); 28 introducción (su mitad alta no se usa). La 30 es Ninja Assault, otro juego.
- CHR usados: 0, 46-56 y 59.
- $8012 cambia de banco: escribe en ($FE) y salta a $801E. Todo cambio de CHR ocurre dentro de la NMI.

## ROM separada (MMC1, SLROM, 256K+128K, espejo vertical)
- 32 KB por banco: 0-5 etapas, 6 introducción, 7 arranque en frío ($C000). $FFD8 vector de reinicio en todos, $FFE1 cambia banco (A=banco*2), $FFC0 pone CHR.
- Zona sin uso en las seis etapas: $FEBA-$FFD7 (comprobado registrando lecturas).

## Motor
- Todo el juego corre en la NMI, por estado ($5E; 2 = jugando). El bucle principal solo lleva la música y las voces.
- Objetos: $0490 cantidad; $0491+8*i: sprite, cuadro, reloj, x, y, a, b, banderas (bits 0-2 = tipo: 0 disparo enemigo, 1 enemigo, 2 disparo propio, 3-4 premio, 6-7 muriendo; $FF jugador).
- Cabecera de etapa en ($C000). +$08 mandos (n, máscaras, rutinas), +$2A tabla de sprites, $C004/$C006 medias anchuras/alturas.
- Mando $0340: A80 B40 Sel20 Start10 U8 D4 L2 R1. $0673: bit0 atacando, bit2 saltando. $64 caída. $0334 vida, $0330 vidas.
- La etapa 1 es un plano libre; las demás tienen gravedad, y las 4 y 6 tienen escaleras (losa $12).

## Arreglos
- **Diagonal:** el bucle de mandos ($8B5C) se quedaba con la primera dirección. Ahora ($FEBA) atiende todas, sin opuestas, y anima una vez por paso.
- **Música:** al golpear ($06E9=1) o recibir ($06E9=2; también al disparar en 5 y 6), el bucle principal ponía $4015=0 y tocaba la voz de $F000 por $4011 en un lazo de espera.
  Medido con cada tipo de enemigo de las seis etapas (58): silencio de 13 a 40 cuadros al golpear y de 22 a 36 al recibir. Pasa con todos. Después del arreglo: 0.
  La voz va ahora por DMC: tasas $F al golpear y $C al recibir (Aries y Hércules), $E y $B (Apolo).
  $4015=$1F al quitar la pausa pasa a $0F para no repetir la voz. La lectura de mandos se repite hasta coincidir, porque el DMC roba bits en consola real.
- **Golpes:** $9E72 usaba una caja centrada (media anchura/altura) que también sirve para paredes. En la etapa 1 el jugador medía 12 píxeles de alto de 48.
  Atacar solo sumaba 8 píxeles a cada lado, sin llegar al arma ni al puño. Ahora hay cajas propias para cuerpo y arma, calculadas de los dibujos (fuente/golpes.py); las paredes no cambian.
  El disparo propio ya no se pierde por tocar al propio jugador. Tras un daño hay unos 40 cuadros sin daño.
- **Botones:** B golpea o dispara y A salta. Se intercambian los bits 7 y 6 al leer cada mando ($0340 y $0342), así que las tablas del juego no cambian. La etapa 1 no tiene salto (es un plano libre), y allí A no hace nada.
- **Start:** omite la introducción completa (banco 6, $F000). Pide verlo suelto antes y espera a que lo suelten, para que la misma pulsación no elija en el menú. También corta el texto que presenta a cada Cheetahman (bancos 0, 2 y 4, $FF53).
- **Barreras invisibles de la etapa 1:** el jugador se paraba antes del borde dibujado de la arena. Eran tres errores:
  1. La losa $2C (arena con la sombra del muro) y la $2D eran macizas. Ahora se pisan, y la que cierra es la línea del horizonte ($4A).
  2. En el tramo de la escalera los choques no contaban la fracción del desplazamiento vertical ($06E2 siempre en 0). Al subir con la cámara en marcha, Aries entraba en el muro y ninguna dirección lo sacaba. Pasa también en el original. Ahora $06E2 = (($0318-1) y 15)+1 (rutina en $F3A0).
  3. La primera pantalla de la tercera parte ($C996) tiene los datos una fila más arriba de como se ve, porque la dibuja el tramo vertical. El mapa $C067 usa ahora una copia corrida una fila ($F600).
  En las otras cinco etapas todas las losas macizas usadas en los mapas se ven macizas.
- **Vida en pantalla:** el juego ya pone una marca por punto de vida ($0334, y $0337 el jugador 2) en la tabla de sprites, pero usa la losa $F4, que está vacía (en la etapa 4 es un trozo de caballo). Ahora usa la $FE, sin uso en las seis etapas, con un corazón propio y la paleta del jugador, que es igual en todas. Posición en la cabecera de etapa (+$1D y +$20): de 20,20 a 24,24, por el borde de los CRT.
  Medido en las seis etapas: tantas marcas como vida en todos los cuadros de juego.
- **Vidas y puntaje:** $0330/$0331 vidas; $031B-$0320 y $0323-$0328 puntaje de seis cifras. El original solo los enseña en la tarjeta de nivel; la rutina para verlos jugando estaba apagada ($032B=0) y con las cifras vacías. En su lugar va una propia. Cada enemigo da 100 puntos, golpeado o tocado, y 400 en la etapa 4. No hay vida extra por puntos.
  Van en tres renglones (y 24, 33 y 42) para no pasar de 8 sprites por línea.
  En la etapa 4 no había losas libres: siete que llevan de 1 a 9 puntos se sustituyen por otras cuyo sobrante queda detrás del dibujo. Comprobado que los 238 dibujos se ven igual.
- **Caída de la etapa 2:** el juego usa una sola pantalla de memoria al bajar y no dibuja la fila 15, así que se veía una franja con colores ajenos que parecía un piso. Ahora la primera pantalla se carga en la página 1, se baja con espejo horizontal (control del MMC1) y al llegar se vuelve al vertical.
- **Reaparecer después de la escalera (etapas 1 y 4):** $0313 (1 = tramo vertical) solo se ponía al empezar la partida. Al morir en el tramo vertical, la etapa volvía al comienzo todavía en vertical. En el original eso no mataba, pero la corrección de $06E2 sí: el choque se leía una fila más abajo, en el hoyo de la salida, y se perdían todas las vidas seguidas. El juego ya lo corregía en las etapas 2 y 6; ahora también en la 1 y la 4 ($842C y $83FD, en lugar de una escritura repetida de $0373).
- **Parado en el aire al bajar (etapa 2):** antes de mover el fondo, el juego mira si hay roca encima, como si se subiera ($ABBD). Al pasar bajo la plataforma triangular o la pared derecha, la pantalla dejaba de bajar y el jugador quedaba andando en el aire. También en el original. Ahora esa comprobación no se hace mientras se baja.
  Además, en el borde derecho (x mayor de 239) se pisaban losas de la pantalla siguiente, que no se ven; el jugador ya no pasa de ahí en ese tramo ($917A y $B5FB).
- **Escrituras a la pantalla:** el original volvía a escribir $2000 y $2005 después de calcular el desplazamiento, muchas veces con la imagen ya saliendo (hasta 11 % de los cuadros en la etapa 3). Ahora se escriben una vez al principio del cuadro ($FF78). También se dejan pasar los intervalos ya empezados, y al cargar un nivel la pantalla se enciende dentro del intervalo vertical.
- **Salto infinito (etapas 2 y 3):** un golpe en el aire pone $64 a 0, y la rutina de salto solo miraba $64 para saber si hay piso. En el original se llegó a 39 saltos seguidos sin apoyarse, y así se pasa por encima del borde superior. Ahora, si hay un golpe en marcha, se comprueba el piso de verdad antes de saltar.
- **Jefe rematado al tocarlo:** la vida del jefe ($06C4+i, bit 7 = jefe) bajaba a 0 por contacto sin pasar por la rutina que termina la etapa. Jugando al azar contra el jefe, en el original quedaron bloqueadas 13 de 20 peleas en la etapa 2 y 18 de 20 en la 4; ahora ninguna.
- **Cuartos secretos y número de etapa:** hay tres: etapa 1 (losa $F1), etapa 3 (hoyo, columnas $60 a $7F) y etapa 5 (hoyo, desde la columna $49). El cuarto es el nivel 9 ($0338/$0339 = 8), con una vida extra y un portal. El portal sumaba uno al número: la etapa 4 decía 3, y desde la 5 se pasaba a un nivel 9 o 10 que no existe, con datos de otra cosa. Ahora los bancos 3, 4 y 5 ponen su propio número al arrancar.
- **Colores del principio (etapas 3, 4 y 5):** el contador $06E9 no se ponía a cero y solo volvía a 0 si pasaba justo por su tope. Si empezaba más arriba leía colores de cualquier sitio, entre 90 y 170 cuadros. Ahora vuelve a 0 desde cualquier valor mayor. La pantalla está apagada mientras se carga. La animación de la etapa 4 sigue: tres paletas cada 4 cuadros que hacen parpadear en amarillo la pared de la primera sala (losa $FE). Comprobado cuadro por cuadro: el cartucho completo, la ROM separada y la versión 9 tienen ahí el mismo mapa, las mismas losas y las mismas tres paletas; en la 9 no hay ningún cuadro con otros colores, tampoco en la simulación del core de MiSTer.
- **Notas colgadas:** se calla el sonido ($4015=0) antes de cada cambio de banco; antes una nota quedaba fija de 8 a 12 cuadros.
- **Dibujos corridos:** el ataque a la izquierda de la etapa 4 (sprite 16) y la 5 (sprite 13) se dibujaba 16 y 12 píxeles a la derecha.

## El final
- Está en el banco 7 (el del arranque), en `fuente/final.py`. Al vencer al último jefe, la etapa 6 saltaba a $A942 y de ahí al menú; ahora $ABDA pasa por $F010 al banco 7, y al terminar se vuelve al banco 0 como antes.
- `fuente/escenas.json` lleva solo dibujos y textos propios. Los personajes, las letras y la música se copian del volcado al construir. En la escena 8 y en THE END las letras son propias, porque ahí el fondo negro es otro número de color.
- Los personajes que van en el fondo (escenas 3, 5 y 8) están en la cuadrícula de 8x8 y con el orden de colores de su paleta, así que sus losas son las del volcado sin retocar y el parche las copia en vez de llevarlas.
- Gráficos: cinco páginas de 4 KB en los bancos CHR 13 a 15, con el MMC1 en modo de 4 KB ($8000 = $12) durante el final y de vuelta a 8 KB al salir. Entre 60 y 178 losas de fondo por escena, hasta 64 sprites y 8 por línea.
- Pantallas de 1 KB sin comprimir en $8400 a $A3FF. Se cargan con la imagen apagada; la paleta sube y baja en cuatro pasos.
- Música: el motor ($B7A0 a $BEC5) y la canción ($DFB0 a $E84E) del banco 1, en las mismas direcciones. En las escenas 1 a 7 suena igual que en el juego. En la 8 empieza en la melodía (768 pasos adelantados en silencio) con otra tabla de notas que sube medio tono la b, re b, mi b y sol b: la canción queda en fa mayor. El triángulo, que ahí estaba callado, lleva un bajo nuevo.
- Cada escena dura 480 cuadros. A, B o Start la pasan; la última solo termina con Start.
- Probado: ocho escenas iguales al guion punto por punto; el jefe vencido jugando (4 veces) lleva al final y Start al menú; 40 000 cuadros en THE END sin colgarse; las ocho escenas se ven bien en la simulación del core de MiSTer. El 24 de diciembre de 2026 se vio también fuera de las pruebas, con una ROM que entra directo al final.

## Parche y página
- El .bps no lleva las voces de golpe: su sitio va en ceros y `con_voces` (parche.py) las convierte desde el volcado. Con ceros, el canal DMC se queda en su nivel más bajo y no suena nada; tarda lo mismo, así que el juego corre igual cuadro por cuadro.
- Medido con los mismos botones en las seis etapas (6 000 cuadros cada una): memoria y registros de música idénticos con voces y sin ellas (`pruebas/muda.mjs`).
- `aplicar.html` repite en JavaScript lo de parche.py y voz.py, sin red (su propia regla de seguridad la bloquea). Al final compara el SHA-1 y no entrega nada si no coincide.
- La conversión usa tanh, que puede variar en la última cifra de un navegador a otro; por eso se redondea a 20 bits antes de seguir. Probado cambiando esa cifra a propósito: sale la misma ROM.
- `pruebas/pagina.mjs` abre la página desde el disco con jsdom y le da volcados buenos y malos.
- Probada también en un navegador real, en Windows (24 de diciembre de 2026): la página funciona.

## Pruebas
- pruebas/: copiar mapper1.js y mapper228.js a jsnes 3.1.0 y registrarlos; hace falta una llamada a TRACE por instrucción en cpu.js.
- El espejo horizontal de jsnes guarda la página 1 en $2800. Para probar cambios de espejo hay que llevar $2800 y $2C00 a $2400 en setMirroring, como en la consola.
- reaparece.mjs mata al jugador en muchos puntos y compara la memoria al volver con la del comienzo; techo.mjs y barre.mjs buscan sitios donde la caída de la etapa 2 se detiene.
- atasco.mjs busca posiciones de las que no se puede salir; hud.mjs compara el marcador con la memoria; vb.mjs cuenta escrituras a la pantalla fuera del intervalo vertical.
- choque.mjs compara la rutina de golpes con un modelo; golpear.mjs mide el silencio; explora.mjs busca una ruta hasta el final de cada etapa.
- **Texto de Apolo:** a su banco CHR (53) le faltaban las losas $E0-$FF en las dos mitades; se copian del 52.
- **Voz DMC:** 913, 545 y 689 bytes (Aries, Hércules, Apolo). Empieza y termina en 0, porque un DMC alto atenúa el ruido y el triángulo.
  Volumen medido con la mezcla del 2A03: queda a menos de 1 dB del original (la primera versión estaba 7 dB por debajo en Aries y Hércules).
  Pierde algo de brillo por encima de 2,4 kHz. Dura menos que antes, porque la NMI interrumpía el lazo original y lo alargaba (abeja, etapa 1: 13 cuadros contra unos 20).
- **Música:** mismas notas y mismo volumen que el original (comparada nota por nota). El motor es el mismo en todos los bancos; los efectos del juego son solo esas voces.

## MiSTer
- La cabecera es NES 2.0. Con iNES 1.0 el core avisa "No NES 2.0 header found, Defaulting to NTSC", pero carga igual.
- Un .bps renombrado a .nes da ese mismo aviso y el core se queda en reinicio (visto en simulación).
- pruebas/mister/: simulación con Verilator del core NES_MiSTer (ea77728): GameLoader, CPU, PPU, APU y MMC1 reales, memoria ideal. La ROM llega a la introducción con RAM en 00, FF y al azar.
- En la simulación, la etapa 1 se ve igual que en el emulador durante unos 450 cuadros de juego, con enemigos.
- Arranca en un MiSTer real (24 de diciembre de 2026).
- Confirmado en un MiSTer real (24 de diciembre de 2026): imagen limpia con la versión 6; con la 7, sin muertes seguidas al reaparecer y sin quedarse en el aire en la caída de la etapa 2. Falta probarla en una NES real con flashcart.

## Otros errores vistos (sin tocar)
- Tocar a un enemigo lo mata y quita uno de los cuatro puntos de vida ($0334); al cuarto se pierde una vida. Es igual en el original.
- El premio que da una vida extra (tipos 3 y 4) está en los cuartos secretos de las etapas 1, 3 y 5.
- El original no tiene final: al terminar la etapa 6 vuelve al menú. Ver "El final".

## Fallos conocidos revisados
Lista que circula de fallos del juego, comprobada en el original y en la versión 8. "Azar" quiere decir partidas jugadas por el emulador con botones al azar.

| # | Fallo | En el original | Versión 8 |
|---|---|---|---|
| 1 | Salto infinito | Cierto, solo en las etapas 2 y 3 | Corregido |
| 2 | Salir por el borde superior | Cierto, consecuencia del 1 | Corregido |
| 3 | El pozo de la etapa 5 lleva a un nivel roto | Cierto | Corregido: sigue a la etapa 6 |
| 4 | El jefe final aparece en ese nivel roto | No se reprodujo aparte; dependía del 3 | Ya no se puede llegar |
| 5 | La etapa 4 dice "LEVEL 3" | Cierto, viniendo del cuarto secreto de la 3 | Corregido |
| 6 | La etapa 6 dice "LEVEL 5" | Cierto solo si se arrastra el 5 | Corregido |
| 7 | Parpadeo al entrar a la etapa 4 | Cierto, también entrando normal: la pantalla entera pasa por azul, rosa y gris | Corregido |
| 8 | Fondo amarillo al empezar la etapa 4 | Es del juego: la pared de la primera sala alterna tres amarillos ($18, $28 y $38), uno cada 4 cuadros, con una tabla de la propia etapa | Igual que el original |
| 9 | Texto de Apolo ilegible | Cierto | Corregido desde la versión 4 |
| 10 | Fallo compartido con Billy Bob | Es otro juego del cartucho | No aplica: la ROM no lo trae |
| 11 | Carga niveles 9 y 10 | Cierto, igual que el 3 | Corregido |
| 12 | La cámara se bloquea | Cierto en la escalera de la 1 y la caída de la 2 | Corregido en las versiones 6 y 7; 0 casos nuevos en 640 partidas al azar |
| 13 | Jefe muerto y la etapa no termina | Cierto, etapas 2, 4 y 6 | Corregido |
| 14 | El contacto con el jefe quita toda la vida de golpe | Cierto: un punto cada 2 cuadros | Corregido: unos 20 cuadros sin daño entre golpes |
| 15 | Zonas de golpe | Cierto | Corregido desde la versión 4; 0 fallos en 24 000 casos |
| 16 | Enemigos que se atraviesan sin daño | Cierto, misma causa que el 15 | Corregido |
| 17 | Golpear en el aire cancela la caída | No se reproduce: la caída sigue después del golpe (170 golpes) | Igual |
| 18 | Retroceso errático | El juego no tiene retroceso | No aplica |
| 19 | Se pierden vidas o puntaje entre etapas | No se reproduce en los cinco cambios, con 1 y 2 jugadores | Igual; los corazones se rellenan, por diseño |
| 20 | Depende del menú de Action 52 | Cierto | Corregido: arranca solo |
| 21 | Música en las transiciones | Cierto en parte: una nota fija de 8 a 12 cuadros al cambiar de etapa | Corregido |

## Recorrido completo
- explora.mjs (vida infinita; caer a un hoyo sí cuenta) llegó al final de las seis etapas con la ROM completa, incluido el jefe final. Cada etapa se probó por separado, entrando con el salto de banco normal.
- Repetido con los botones nuevos y la etapa 1 sin barreras: las seis etapas se terminan otra vez.
- Versión 7: las seis etapas completas desde el comienzo; 380 muertes repartidas por las seis y 70 durante la caída de la etapa 2, sin muertes solas al volver; 3 450 caídas en la etapa 2 sin quedarse en el aire; 116 golpes sin cortar la música.
- Versión 8: las seis etapas completas otra vez, cada una desde su comienzo; 70 muertes repartidas por las seis sin muertes solas al volver; 0 saltos desde el aire en las etapas 2 y 3; marcador igual a la memoria en las seis.
- Los saltos más justos están en la etapa 5, columnas 132 a 143, y son iguales que en el original.
