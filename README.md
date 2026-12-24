# Cheetahmen-NES

Arreglos para *The Cheetahmen* (The Action Gamemaster), el juego 52 de *Action 52* para NES. Un solo parche saca el juego del cartucho a su propia ROM y lo corrige.

**Aquí no hay ninguna ROM.** Hace falta tu propio volcado de *Action 52*.

## Qué cambia

- **ROM propia:** arranca directo en la introducción. En el menú, "MAIN MENU" pasa a ser "INTRO" y vuelve al principio de este juego.
- **Botones:** B golpea o dispara y A salta (al revés que el original).
- **Start** omite la introducción y el texto que presenta a cada Cheetahman.
- **Vida, vidas y puntaje en pantalla:** arriba a la izquierda. El original solo enseñaba las vidas y el puntaje en la tarjeta de nivel, y la vida nunca.
- **Etapa 1:** Aries ya no queda atrapado en el muro junto a la escalera.
- **Etapa 2:** al caer se ve el fondo completo, sin la franja de dibujos rotos.
- **Reaparecer:** morir en la escalera de la etapa 1 ya no hace perder todas las vidas seguidas.
- **Caída de la etapa 2:** Aries ya no se queda andando en el aire bajo las rocas.
- **Fondo estable:** el desplazamiento ya no cambia a media imagen.
- **Barreras invisibles:** en la etapa 1 ya se camina por toda la arena dibujada, hasta el muro y hasta el horizonte.
- **Diagonal:** el control atiende dos direcciones a la vez.
- **Música:** ya no se calla al golpear o al recibir un golpe. El original tocaba la voz del golpe con la CPU, con la música apagada entre 13 y 40 cuadros. Ahora la voz va por el canal DMC, al mismo volumen que antes.
- **Zonas de golpe:** salen de medir cada dibujo. El golpe llega hasta la punta del arma o el puño, y el cuerpo cubre al personaje.
- **Tras recibir un golpe** hay un momento sin daño, para que un jefe no quite toda la vida de una vez.
- **Dibujos corridos:** Hércules (etapa 4) y Apolo (etapa 5) ya no saltan de lado al atacar a la izquierda.
- **Texto de Apolo:** su presentación salía sin letras y ahora se lee.

## Aplicar el parche

Volcado de entrada, con cabecera, 2 097 168 bytes:

| | SHA-1 |
|---|---|
| `action52.nes` | `0b5da363f74c7d3753fcd4891e9041a892287842` |
| sin los 16 bytes de cabecera | `1ab28d69739bdd50da544554c7da43dde5939777` |
| ROM resultante | ver `parche/SHA1.txt` |

Con Python 3, sin instalar nada más:

```
python3 fuente/parche.py action52.nes parche/Cheetahmen-NES.bps Cheetahmen.nes
```

También sirve cualquier programa que aplique BPS, como Floating IPS.

## Generarla desde el código

```
python3 fuente/construir.py action52.nes salida
```

Escribe tres ROM con sus parches: solo separada, con diagonal y música, y completa.

## Formato

NES 2.0, mapper 1 (MMC1, SLROM), 256 KB PRG + 128 KB CHR, sin RAM extra ni batería. Es una placa real y la leen los flashcarts, MiSTer y los emuladores.

## Carpetas

- `fuente/`: el código de los arreglos y un ensamblador 6502 pequeño.
- `parche/`: el parche BPS. Copia del volcado lo que ya existe en él. Lleva dentro el código nuevo.
  **Ojo antes de hacer público el repositorio:** también lleva unos 2 100 bytes de las tres voces de golpe, recodificadas a DMC desde el sonido original. Los programas de `fuente/` no las llevan: las sacan de tu volcado.
- `pruebas/`: herramientas de medición con jsnes 3.1.0.
- `NOTAS.md`: notas técnicas.
