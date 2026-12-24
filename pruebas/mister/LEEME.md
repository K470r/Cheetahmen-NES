Simulación del core NES_MiSTer con Verilator 5.020 (probado con el commit ea77728).
1. Copiar `rtl/` del core aquí. Quitar los avisos `PROCASSINIT`, el parámetro por posición de `statemanager` en `nes.v`, y pasar a `localparam` las tres tablas `wire ... = '{` de FDS.sv y Sunsoft.sv.
2. `loader.sv`: el módulo GameLoader, recortado de NES.sv.
3. `savestates.v` y `statemanager.v`: `ghdl synth --out=verilog` sobre los VHDL del core.
4. `bash comp.sh rtl obj` y `./obj/Vtop juego.nes salida cuadros 00|ff|azar`. `ver.py` pasa las pantallas a PNG.
