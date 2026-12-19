# MSX-USB-Mouse

*[English below](#english)*

Adaptador para usar un mouse USB en el puerto de joystick de un MSX, con una
**Waveshare RP2350-USB-A** (RP2350A).

Estado: **firmware 0.3**. La version 0.1 se probo en un MSX con el programa de
prueba y funciona; la escala del movimiento y el LED (0.2 y 0.3) estan grabados
en la placa y falta probarlos a fondo ([docs/firmware.md](docs/firmware.md)).

## Uso

- **Boton del medio (rueda):** cambia la escala del movimiento (1/1, 1/2, 1/3,
  1/4; arranca en 1/2). Un mouse USB tiene mucha mas resolucion que uno MSX, y
  con la escala se recupera la precision.
- **LED de la placa:** el color indica la escala (rojo 1/1, verde 1/2, azul
  1/3, violeta 1/4) y parpadea mientras el mouse se usa. En blanco tenue, no
  hay mouse conectado.

## Idea

```
mouse USB ──> USB-A (PIO-USB host, GP12/GP13) ──> RP2350 ──> puerto joystick MSX (DE-9)
                                                     │        GPIO0-5 → pines 1-4, 6, 7 (open-drain)
                                                     └──────  GPIO6  ← pin 8 (strobe)

Waveshare menciona que para usarla como host podria hacer falta sacar R13
(pull-up de 1,5 k en D+). En nuestra prueba no fue necesario.
```

1. El RP2350 hace de **host USB** en el conector USB-A usando
   [Pico-PIO-USB](https://github.com/sekigon-gonnoc/Pico-PIO-USB) + TinyUSB
   (es lo que trae la demo de Waveshare).
2. Acumula los desplazamientos de los reportes HID del mouse (boot protocol).
3. Del lado MSX emula un **mouse MSX** (protocolo de nibbles con pin 8 como
   reloj): una maquina PIO o una interrupcion de GPIO sigue los flancos del
   pin 8 y pone el nibble que corresponde en los pines 1-4.

## Placa base

Placa de 2 capas para el modulo, con el DE-9 hembra en la cara inferior para
enchufar el adaptador directo al puerto del MSX. Proyecto de KiCad 10 en
[`hardware/carrier/`](hardware/carrier/) y gerbers en
[`hardware/carrier/fab/`](hardware/carrier/fab/); circuito, lista de
materiales y armado en [docs/placa-base.md](docs/placa-base.md). Version 1.0,
todavia sin fabricar.

| Arriba | Abajo |
|---|---|
| ![placa base, vista superior](hardware/carrier/renders/iso-arriba.png) | ![placa base, vista inferior](hardware/carrier/renders/iso-abajo.png) |

Mas renders: [desde arriba](hardware/carrier/renders/arriba.png),
[desde abajo](hardware/carrier/renders/abajo.png),
[cara del DE-9](hardware/carrier/renders/cara-db9.png),
[lado del USB-A](hardware/carrier/renders/lado-usb-a.png).

Caja para imprimir en 3D, de dos piezas con cuatro tornillos M3: STL en
[`hardware/carrier/caja/`](hardware/carrier/caja/), detalles en
[docs/caja.md](docs/caja.md). Todavia sin imprimir.

| Caja | Por dentro |
|---|---|
| ![caja cerrada](hardware/carrier/renders/caja-cerrada.png) | ![caja con la tapa transparente](hardware/carrier/renders/caja-transparente.png) |

Mas renders de la caja: [despiece](hardware/carrier/renders/caja-explotada.png),
[frente](hardware/carrier/renders/caja-frente.png),
[fondo](hardware/carrier/renders/caja-abajo.png),
[lado del USB-A](hardware/carrier/renders/caja-usb-a.png).

## Documentos

- [docs/placa-rp2350-usb-a.md](docs/placa-rp2350-usb-a.md) — lo que se sabe de la placa y lo que falta verificar
- [docs/protocolo-mouse-msx.md](docs/protocolo-mouse-msx.md) — puerto de joystick y protocolo del mouse MSX
- [docs/plan.md](docs/plan.md) — pasos de la investigacion y preguntas abiertas
- [docs/firmware.md](docs/firmware.md) — como compilar y como esta armado el firmware
- [docs/placa-base.md](docs/placa-base.md) — placa base (KiCad) con el DE-9 en la cara inferior: gerbers, renders, armado
- [docs/caja.md](docs/caja.md) — caja imprimible para la placa base: STL, impresion, armado

## Compilar y grabar

```
cd firmware
.\build.ps1
python grabar.py
```

pico-sdk 2.3.0 en C (mismo esquema que `MSX-SDF-Pico`), TinyUSB host sobre
Pico-PIO-USB 0.7.3 (copia en `firmware/lib`). `grabar.py` (requiere pyserial)
reinicia la placa en BOOTSEL por el USB-C y copia el `.uf2`, sin tocar los
botones. La primera vez, con un firmware anterior a la 0.2, se graba a mano:
BOOT apretado, RESET, y copiar el `.uf2` a la unidad RP2350.

## Programa de prueba para el MSX

[msx/mousetst.asm](msx/mousetst.asm) → `MOUSETST.COM`, para correr desde MSX-DOS
(MSX1 o MSX2). Entra en SCREEN 2, lee el mouse directo por el PSG, mueve un
cursor y dibuja (boton izquierdo) o borra (derecho). Abajo muestra el puerto,
los bytes crudos X/Y en hex (FF FF = no hay mouse), los botones y la posicion.
Teclas: ESC sale, C borra, P cambia de puerto, I invierte los ejes, 1-9 color.

```
cd msx
C:\workspace\bin\sjasmplus\sjasmplus.exe mousetst.asm
```

---

## English

Adapter for using a USB mouse on the joystick port of an MSX, with a
**Waveshare RP2350-USB-A** (RP2350A).

Status: **firmware 0.3**. Version 0.1 was tested on an MSX with the test
program and works; the movement scaling and the LED (0.2 and 0.3) are flashed
on the board but still need thorough testing ([docs/firmware.md](docs/firmware.md)).

### Usage

- **Middle button (wheel):** changes the movement scale (1/1, 1/2, 1/3, 1/4;
  starts at 1/2). A USB mouse has much more resolution than an MSX one, and
  the scale brings the precision back.
- **Board LED:** the color shows the scale (red 1/1, green 1/2, blue 1/3,
  violet 1/4) and it blinks while the mouse is in use. Dim white means no
  mouse is connected.

### How it works

```
USB mouse ──> USB-A (PIO-USB host, GP12/GP13) ──> RP2350 ──> MSX joystick port (DE-9)
                                                     │        GPIO0-5 → pins 1-4, 6, 7 (open-drain)
                                                     └──────  GPIO6  ← pin 8 (strobe)

Waveshare mentions that using the board as a host might require removing R13
(1.5 k pull-up on D+). In our test it was not necessary.
```

1. The RP2350 acts as a **USB host** on the USB-A connector using
   [Pico-PIO-USB](https://github.com/sekigon-gonnoc/Pico-PIO-USB) + TinyUSB
   (this is what Waveshare's demo uses).
2. It accumulates the movement from the mouse's HID reports (boot protocol).
3. On the MSX side it emulates an **MSX mouse** (nibble protocol with pin 8 as
   the clock): a PIO state machine or a GPIO interrupt follows the edges of
   pin 8 and puts the matching nibble on pins 1-4.

### Carrier board

Two-layer board for the module, with the female DE-9 on the bottom side so
the adapter plugs straight into the MSX port. KiCad 10 project in
[`hardware/carrier/`](hardware/carrier/) and gerbers in
[`hardware/carrier/fab/`](hardware/carrier/fab/); circuit, bill of materials
and assembly in [docs/placa-base.md](docs/placa-base.md). Version 1.0, not
yet manufactured.

| Top | Bottom |
|---|---|
| ![carrier board, top view](hardware/carrier/renders/iso-arriba.png) | ![carrier board, bottom view](hardware/carrier/renders/iso-abajo.png) |

More renders: [from above](hardware/carrier/renders/arriba.png),
[from below](hardware/carrier/renders/abajo.png),
[DE-9 face](hardware/carrier/renders/cara-db9.png),
[USB-A side](hardware/carrier/renders/lado-usb-a.png).

3D-printable case, two parts held by four M3 screws: STL files in
[`hardware/carrier/caja/`](hardware/carrier/caja/), details in
[docs/caja.md](docs/caja.md). Not printed yet.

| Case | Inside |
|---|---|
| ![closed case](hardware/carrier/renders/caja-cerrada.png) | ![case with a transparent lid](hardware/carrier/renders/caja-transparente.png) |

More case renders: [exploded](hardware/carrier/renders/caja-explotada.png),
[front](hardware/carrier/renders/caja-frente.png),
[bottom](hardware/carrier/renders/caja-abajo.png),
[USB-A side](hardware/carrier/renders/caja-usb-a.png).

### Documents

The documents are in Spanish.

- [docs/placa-rp2350-usb-a.md](docs/placa-rp2350-usb-a.md) — what is known about the board and what still needs checking
- [docs/protocolo-mouse-msx.md](docs/protocolo-mouse-msx.md) — the joystick port and the MSX mouse protocol
- [docs/plan.md](docs/plan.md) — research steps and open questions
- [docs/firmware.md](docs/firmware.md) — how to build the firmware and how it is put together
- [docs/placa-base.md](docs/placa-base.md) — carrier board (KiCad) with the DE-9 on the bottom side: gerbers, renders, assembly
- [docs/caja.md](docs/caja.md) — 3D-printable case for the carrier board: STL files, printing, assembly

### Build and flash

```
cd firmware
.\build.ps1
python grabar.py
```

pico-sdk 2.3.0 in C (same structure as `MSX-SDF-Pico`), TinyUSB host on top
of Pico-PIO-USB 0.7.3 (copy in `firmware/lib`). `grabar.py` (needs pyserial)
reboots the board into BOOTSEL over the USB-C and copies the `.uf2`, without
touching the buttons. The first time, with firmware older than 0.2, flash it
by hand: hold BOOT, press RESET, and copy the `.uf2` to the RP2350 drive.

### MSX test program

[msx/mousetst.asm](msx/mousetst.asm) → `MOUSETST.COM`, to run from MSX-DOS
(MSX1 or MSX2). It switches to SCREEN 2, reads the mouse directly through the
PSG, moves a cursor and draws (left button) or erases (right button). At the
bottom it shows the port, the raw X/Y bytes in hex (FF FF = no mouse), the
buttons and the position. Keys: ESC quits, C clears, P switches port, I
inverts the axes, 1-9 color.

```
cd msx
C:\workspace\bin\sjasmplus\sjasmplus.exe mousetst.asm
```
