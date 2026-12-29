# Parche de Memories Off en español

Aquí solo está el parche. La ISO del juego no se incluye ni se comparte: cada quien usa su propia copia.

1. Ten tu ISO de **Memories Off japonesa (ULJM-05334)**.
2. Aplica `Memories_Off_ES.xdelta` con [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) o xdeltaUI. En Linux:
   ```bash
   xdelta3 -d -s "tu_juego.iso" Memories_Off_ES.xdelta Memories_Off_ES.iso
   ```
3. Abre la ISO nueva en PPSSPP, o cópiala a la carpeta `ISO` de una PSP con custom firmware.

Si el programa dice que el archivo no corresponde, tu ISO es distinta de la que usé. Para compararla:

| | Tamaño | SHA-1 |
|---|---|---|
| ISO de partida | 600571904 bytes | `3c80a005ffbd547dbde8187e0b39888ea5d9fb34` |
| ISO en español | | `e8d5ecf1564d723b7a1df064ee58b24d3dc9942a` |

## Rehacer el parche

Después de cambiar textos y crear la ISO:

```bash
xdelta3 -e -f -9 -S none -A= -B 1500000000 -s "juego_og/original.iso" salida/Memories_Off_ES.iso parche/Memories_Off_ES.xdelta
```
