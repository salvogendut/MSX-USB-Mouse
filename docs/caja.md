# Caja imprimible para la placa base

Caja de dos piezas para imprimir en 3D. Encierra la placa base con el modulo
montado (ver [placa-base.md](placa-base.md)) y se cierra con cuatro tornillos
M3. Los archivos estan en [`hardware/carrier/caja/`](../hardware/carrier/caja/).

Estado: **v1.0, sin imprimir.** Comprobada contra el modelo 3D de la placa
(ver "Comprobaciones").

| Cerrada | Por dentro |
|---|---|
| ![caja cerrada](../hardware/carrier/renders/caja-cerrada.png) | ![caja con la tapa transparente](../hardware/carrier/renders/caja-transparente.png) |

| Despiece | Frente |
|---|---|
| ![despiece](../hardware/carrier/renders/caja-explotada.png) | ![frente, con el DE-9](../hardware/carrier/renders/caja-frente.png) |

| Fondo (queda arriba con el adaptador enchufado) | Lado del USB-A |
|---|---|
| ![fondo con el nombre grabado](../hardware/carrier/renders/caja-abajo.png) | ![lado del USB-A](../hardware/carrier/renders/caja-usb-a.png) |

## Archivos

| Ruta (en `hardware/carrier/`) | Que es |
|---|---|
| `caja/msx-usb-mouse-caja-fondo.stl` | **Fondo**, lado del DE-9. Ya orientado para imprimir: piso sobre la cama |
| `caja/msx-usb-mouse-caja-tapa.stl` | **Tapa**, lado del modulo. Ya dada vuelta para imprimir: techo sobre la cama |
| `caja/msx-usb-mouse-caja.step` | Las dos piezas armadas, en las coordenadas del STEP de la placa, para modificarlas en otro programa |
| `tools/caja.py` | Genera la caja (FreeCAD). Las cotas estan al principio |
| `tools/caja.sh` | Corre `caja.py` y hace los renders |
| `tools/render_caja.py` | Copias de la placa con la caja como modelo 3D, solo para los renders |

## Medidas y forma

- Exterior de **38,0 x 50,9 x 27,4 mm** (ancho x largo x alto). Aristas
  verticales redondeadas (radio 3 mm); arriba y abajo, chaflan de 0,8 mm.
- Se separa en dos piezas 0,9 mm por debajo de la placa. El **fondo** lleva el
  DE-9 y la cara de abajo de la placa. La **tapa** lleva la placa, el modulo y
  el USB-A.
- **Frente:** un labio de 1,2 mm queda delante de la brida del DE-9, con una
  boca de 19 x 10,9 mm. El labio tapa las alas de la brida: al tirar del
  adaptador para sacarlo del MSX, el labio tira del conector. El trapecio del
  DE-9 sobresale 4,7 mm de la caja (sin caja sobresale 6,1 mm de la brida).
  La boca deja pasar la pollera del conector macho del MSX hasta la brida.
- **Atras:** el USB-A queda 0,4 mm adentro de la cara trasera. La ranura de la
  tapa esta abierta por abajo para que la tapa pueda bajar sobre el conector,
  y una lengueta del fondo la cierra por debajo.
- La placa se apoya adelante en el cuerpo del DE-9 y atras en apoyos del
  fondo; la tapa la sujeta desde arriba por los bordes. Al empujar el
  adaptador contra el MSX, la tapa empuja la placa por el borde trasero y por
  los chaflanes del contorno.
- Holguras: 0,25 mm alrededor de la placa, 0,15 mm delante de la brida,
  0,3 mm alrededor del USB-A, 0,5 mm alrededor del modulo.
- No hace falta cortar los pines del DE-9 ni los de las tiras: hay lugar para
  los pines sin cortar y para los clips de montaje del DE-9.
- **LED:** arriba del WS2812 hay un agujero de 1,9 mm con un tubito que baja
  hasta 0,6 mm del LED. Se le puede meter un trozo de 6,5 mm de filamento
  transparente de 1,75 mm como guia de luz. El LED esta del lado del modulo,
  que con el adaptador enchufado en un puerto normal mira hacia abajo.
- "MSX-USB-Mouse" va grabado en el piso del fondo, que con el adaptador
  enchufado queda arriba. Se lee del DE-9 hacia el USB-A.
- **Lugar alrededor del puerto:** enchufada en un puerto de MSX con la fila
  ancha arriba, la caja ocupa 8,2 mm por encima del centro del conector,
  19,2 mm por debajo y 19 mm a cada lado. Fijarse que no choque con la mesa
  ni con lo que haya al lado del puerto.

## Impresion

- **Sin soportes.** Cada pieza como viene en el STL: el fondo con el piso
  sobre la cama, la tapa con el techo sobre la cama.
- Capas de 0,2 mm, 3 perimetros o mas (algunas paredes tienen 1 mm), 15-20 %
  de relleno. PLA o PETG.
- Los unicos puentes son el techo de las letras grabadas y el fondo de los
  cuatro alojamientos de las cabezas de los tornillos (6 mm de diametro). No
  hay otros voladizos de mas de 45°.
- Volumen: 13,7 cm³ el fondo y 13,9 cm³ la tapa, macizos.

## Armado

1. Placa base armada como dice [placa-base.md](placa-base.md), con el modulo
   sobre las tiras de pines.
2. Apoyar la placa en el fondo: el cuerpo del DE-9 entra en el hueco del
   frente y el trapecio sale por la boca.
3. Si se quiere ver el LED, meter el trozo de filamento en su agujero de la
   tapa.
4. Poner la tapa: la ranura de atras pasa sobre el USB-A.
5. Cuatro tornillos **M3 x 16** desde la tapa, de cabeza cilindrica (DIN 912)
   o alomada, de hasta 6 mm de diametro. Roscan directo en los agujeros de
   2,5 mm del fondo; con M3 x 12 entran 5 mm de rosca, que tambien alcanza.
   No apretar de mas: es rosca en plastico.
6. El USB-C queda adentro: **para grabar el firmware hay que sacar la tapa.**

| Cant | Pieza |
|---|---|
| 1 | Fondo impreso |
| 1 | Tapa impresa |
| 4 | Tornillo M3 x 16 (o x 12), cabeza de hasta 6 mm |
| — | Opcional: 6,5 mm de filamento transparente de 1,75 mm |

## Comprobaciones

`caja.py` las hace cada vez que corre, y falla si alguna no da:

- Contra el STEP de la placa (`fab/msx-usb-mouse-carrier.step`): ninguna pieza
  toca la placa armada. Tampoco al armar: se prueba cada 0,5 mm la placa
  bajando sobre el fondo y la tapa bajando sobre la placa.
- El fondo y la tapa no se superponen.
- Las mallas de los STL son cerradas, sin aristas sueltas ni triangulos que se
  corten.

## A verificar

- Las cotas del DE-9 salen del modelo de KiCad: brida de 30,8 x 12,5 mm con
  la cara 0,34 mm delante del borde de la placa, cuerpo de 12,7 mm de
  profundidad, clips que salen 3,7 mm por arriba de la placa. Medir el
  conector real. Si cambia, ajustar las constantes del principio de
  `tools/caja.py` y correr `tools/caja.sh`.
- La caja supone el modulo sobre tiras de pines (2,5 mm de plastico), como
  recomienda [placa-base.md](placa-base.md). El modelo del modulo es
  aproximado; la caja le deja 0,5 mm alrededor.
- Las holguras dependen de la impresora. Si la placa no entra, subir
  `HOLGURA` en `tools/caja.py`.
- No se imprimio todavia.

## Regenerar

```
cd hardware/carrier
tools/caja.sh                 # caja y renders (usa fab/msx-usb-mouse-carrier.step)
tools/caja.sh --sin-renders
```

`tools/fabricar.sh` tambien la rehace al final, salvo con `--sin-caja`.
