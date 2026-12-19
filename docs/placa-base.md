# Placa base (carrier) para la RP2350-USB-A

Placa de 2 capas que lleva la Waveshare RP2350-USB-A y un **DE-9 hembra en
angulo montado en la cara inferior**, para enchufar el adaptador directo al
puerto de joystick del MSX. Proyecto de KiCad 10 en
[`hardware/carrier/`](../hardware/carrier/).

Estado: **v1.0, sin fabricar.** ERC y DRC sin errores ni advertencias (DRC con
paridad contra el esquematico).

Hay una caja para imprimir en 3D: [caja.md](caja.md).

| Arriba | Abajo |
|---|---|
| ![arriba](../hardware/carrier/renders/iso-arriba.png) | ![abajo](../hardware/carrier/renders/iso-abajo.png) |
| ![vista superior](../hardware/carrier/renders/arriba.png) | ![vista inferior](../hardware/carrier/renders/abajo.png) |

Cara del DE-9 y lado del USB-A:

| DE-9 | USB-A |
|---|---|
| ![cara del DE-9](../hardware/carrier/renders/cara-db9.png) | ![lado del USB-A](../hardware/carrier/renders/lado-usb-a.png) |

## Archivos

| Ruta (en `hardware/carrier/`) | Que es |
|---|---|
| `msx-usb-mouse-carrier.kicad_pro/.kicad_sch/.kicad_pcb` | Proyecto de KiCad 10 |
| `lib/msx-usb-mouse.kicad_sym` | Simbolo del modulo (18 pines, numerados como la tira P1) |
| `lib/msx-usb-mouse.pretty/` | Huella del modulo |
| `lib/3d/Waveshare_RP2350-USB-A.{wrl,step}` | Modelo 3D aproximado del modulo (WRL con colores para los renders, STEP para exportar) |
| `fab/msx-usb-mouse-carrier-gerbers.zip` | **Gerbers y taladros para mandar a fabricar** |
| `fab/gerbers/` | Los mismos archivos sueltos, mas los mapas de taladros |
| `fab/*-bom.csv`, `fab/*-pos.csv` | Lista de materiales y posiciones (para armado) |
| `fab/*-esquematico.pdf` | Esquematico |
| `fab/msx-usb-mouse-carrier.step` | Placa armada en STEP (para una caja) |
| `renders/` | Renders 3D (los `caja-*` son de la caja) |
| `caja/` | Caja imprimible: STL de las dos piezas y STEP ([caja.md](caja.md)) |
| `tools/` | Los scripts que generan todo lo anterior |

## Circuito

El de [placa-rp2350-usb-a.md](placa-rp2350-usb-a.md) y `firmware/src/pines.h`:

| DE-9 | Red | Modulo |
|---|---|---|
| 1-4 | D0-D3 | GP0-3 (P1 1-4) |
| 6 | BTN_L | GP4 (P1 5) |
| 7 | BTN_R | GP5 (P1 6) |
| 8 | STROBE_MSX, R1 1 kΩ, STROBE | GP6 (P1 7) |
| 5 | +5V_MSX, D1 B5819W, VSYS | VSYS / 5V (P1 18) |
| 9 y carcasa | GND | GND (P1 17) |

- **D1 (Schottky)**: el VSYS del modulo es el VBUS del USB-C sin proteccion; el
  diodo evita unir los 5 V del MSX con los de la PC al grabar con el adaptador
  enchufado. El mouse queda con unos 4,6 V (caida del B5819W a 100 mA).
- **R1**: protege el pin 8 si la placa queda sin alimentar con el MSX prendido.
- **C1 10 µF + C2 100 nF** en VSYS, para el pico de corriente al enchufar el
  mouse. 10 µF y no mas: VSYS tambien es el VBUS del USB-C, y un dispositivo
  USB no deberia pasar de 10 µF.
- **JP1** (puente de soldadura, abierto): GP7 a GND. Reservado para elegir modo
  mouse/joystick; el firmware 0.3 no lo lee.
- GP8-10, GP26-29 y 3V3 quedan sin conectar.

## Mecanica

- Placa de **33 x 47 mm**, 1,6 mm, 2 capas. Adelante tiene el ancho del DE-9
  (33 mm) y despues se angosta a 26 mm.
- El DE-9 va al frente, en la **cara inferior**. Su huella es
  `DSUB-9_Socket_Horizontal_P2.77x2.84mm_EdgePinOffset7.70mm_Housed_MountingHolesOffset9.12mm`:
  conector en angulo con soporte metalico, fila delantera de pines a 7,70 mm
  del borde, agujeros de fijacion de 3,2 mm a 25 mm entre si y a 9,12 mm del
  borde. **Hay variantes con otras cotas (9,40 / 9,90 mm): confirmar que el
  conector que se compre coincide antes de mandar a fabricar.**
- El modulo va arriba, con el USB-C hacia el DE-9 y el **USB-A al ras del
  borde trasero** (el conector sobresale unos 1,8 mm). Las piezas SMD van
  abajo, detras del cuerpo del DE-9.
- Las cotas del modulo salen del plano de Waveshare: 17,5 x 33 mm, filas a
  15,24 mm, paso 2,54 mm, primer pin a 2,88 mm del extremo del USB-C.

### Orientacion del DE-9: importante

Con el conector en la cara inferior la cara del DE-9 queda **con la fila ancha
(pines 1-5) abajo**, del lado opuesto a la placa (ver `renders/cara-db9.png`).
En un puerto de MSX con la fila ancha arriba, que es lo habitual, el adaptador
entra **con la placa por debajo del conector y el modulo mirando hacia abajo**.
Asi se pidio, sabiendolo. Para tener la placa arriba con el modulo a la vista
habria que montar el DE-9 en la cara superior (en `tools/placa.py`,
`mover_a(j1, ..., abajo=False)`). En ese caso tambien hay que correr el modulo
unos 2 mm hacia atras, porque el USB-C chocaria con el cuerpo del DE-9.

## Armado

1. Piezas SMD en la cara inferior: D1, C1, C2, R1. JP1 queda abierto.
2. DE-9 desde la cara inferior, soldado arriba. **Cortar al ras los pines del
   DE-9 en la cara superior**: el enchufe del USB-C pasa por encima.
3. Dos **tiras macho 1x9 de 2,54 mm** soldadas en la placa base, y el modulo
   encima. Es la forma recomendada: el plastico de las tiras levanta el modulo
   2,5 mm. Sin esa altura el enchufe del USB-C muy probablemente choca con la
   placa base (cuenta hecha con las medidas tipicas de un enchufe; no
   probado), y las patas del USB-A y del USB-C que asoman por abajo del
   modulo podrian no dejarlo apoyar plano. Los pads estan alargados hacia afuera y tambien permiten soldarlo
   plano por los medios agujeros, si no hace falta el USB-C.
4. El USB-C solo se puede usar (para grabar con `grabar.py`) con el adaptador
   desenchufado del MSX: mira hacia el DE-9.

### Lista de materiales

| Ref | Cant | Pieza | Huella |
|---|---|---|---|
| U1 | 1 | Waveshare RP2350-USB-A | propia |
| J1 | 1 | DE-9 hembra, en angulo, para impreso, con soporte (ver cotas arriba) | `Connector_Dsub:DSUB-9_Socket_Horizontal_...7.70mm...9.12mm` |
| D1 | 1 | B5819W (Schottky 40 V 1 A) | SOD-123 |
| R1 | 1 | 1 kΩ | 0805 |
| C1 | 1 | 10 µF 10 V X5R/X7R | 0805 |
| C2 | 1 | 100 nF | 0805 |
| — | 2 | Tira macho 1x9, paso 2,54 mm | (no figura en el esquematico) |
| JP1 | — | Puente de soldadura, no lleva pieza | — |

## Fabricacion

Mandar `fab/msx-usb-mouse-carrier-gerbers.zip`: 2 capas, 1,6 mm, terminacion
HASL o ENIG. Reglas usadas: pistas de 0,3 mm (0,6 mm las de alimentacion),
separacion de 0,2 mm, vias de 0,6/0,3 mm, cobre a 0,3 mm del borde. Entran
en las reglas estandar de JLCPCB y PCBWay. Planos de GND en las dos caras.

## Regenerar

Todo sale de los scripts de `tools/` (KiCad 10 y FreeCAD, ambos flatpak):

```
cd hardware/carrier
tools/fabricar.sh                # todo
tools/fabricar.sh --sin-modelo   # sin rehacer el modelo 3D del modulo (FreeCAD)
tools/fabricar.sh --sin-caja     # sin rehacer la caja
tools/caja.sh                    # solo la caja y sus renders
```

| Script | Que hace |
|---|---|
| `tools/modelo_rp2350_usb_a.py` | Modelo 3D del modulo (FreeCAD) |
| `tools/huella_rp2350_usb_a.py` | Huella del modulo |
| `tools/esquematico.py` | Simbolo, tablas de bibliotecas y esquematico |
| `tools/placa.py` | Placa: ubicacion, contorno, ruteo, planos, serigrafia (Python de KiCad) |
| `tools/fabricar.sh` | Corre todo, mas ERC/DRC, gerbers, taladros, BOM, posiciones, PDF, STEP y renders |
| `tools/caja.py`, `tools/caja.sh`, `tools/render_caja.py` | Caja imprimible y sus renders ([caja.md](caja.md)) |

**Ojo:** `placa.py` rehace la placa desde cero. Si se edita la placa a mano en
KiCad, no volver a correrlo (o pasar los cambios al script).

## A verificar

- Que el DE-9 comprado coincida con la huella (cotas de arriba).
- El modelo 3D del modulo es aproximado: posiciones y alturas de los
  componentes estan estimadas de las fotos; solo sirven para los renders.
- La posicion exacta de las patas del USB-A y del USB-C debajo del modulo no
  se conoce (por eso las tiras de pines).
- Nada de esto esta probado todavia en una placa real.
