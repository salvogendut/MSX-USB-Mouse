#!/usr/bin/env python3
# Huella de la Waveshare RP2350-USB-A para una placa base.
#
# Dos filas de 9 agujeros (paso 2,54 mm, filas a 15,24 mm) con los pads
# alargados hacia afuera: sirve para montar el modulo sobre tiras de pines
# (lo recomendado: deja lugar para el enchufe del USB-C) o para soldarlo plano
# por los medios agujeros del canto.
#
# Origen en el centro del modulo, USB-C hacia -Y (arriba en el editor).
# Numeracion como la tira P1 del esquematico de Waveshare (docs/placa-rp2350-usb-a.md):
#   1-9   GPIO0-8      lado derecho, del USB-C al USB-A
#   10-11 GPIO9-10     lado izquierdo, desde el USB-A
#   12-15 GPIO26-29
#   16 3V3, 17 GND, 18 VSYS (5V)
#
# Uso: python3 tools/huella_rp2350_usb_a.py  (desde hardware/carrier)

import os

NOMBRE = "Waveshare_RP2350-USB-A"
SALIDA = os.path.join("lib", "msx-usb-mouse.pretty", NOMBRE + ".kicad_mod")

ANCHO, LARGO = 17.5, 33.0
X_FILA = ANCHO / 2 - 1.13           # 7.62
Y_PRIMERO = -LARGO / 2 + 2.88       # -13.62
PASO = 2.54
ALTURA_TIRA = 2.54                  # plastico de la tira de pines: el modulo queda encima

PAD_LARGO, PAD_ANCHO, AGUJERO = 3.0, 1.7, 1.0
PAD_CORRIDO = 0.65                  # el cobre se corre hacia afuera del modulo

ETIQUETAS = {i + 1: str(i) for i in range(9)}
ETIQUETAS.update({10: "9", 11: "10", 12: "26", 13: "27", 14: "28", 15: "29",
                  16: "3V3", 17: "GND", 18: "5V"})


def posicion(n):
    if n <= 9:
        return X_FILA, Y_PRIMERO + (n - 1) * PASO
    return -X_FILA, Y_PRIMERO + (18 - n) * PASO


def linea(x0, y0, x1, y1, capa, ancho):
    return (f'\t(fp_line (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f})\n'
            f'\t\t(stroke (width {ancho}) (type solid)) (layer "{capa}"))\n')


def rect(x0, y0, x1, y1, capa, ancho):
    return (f'\t(fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f})\n'
            f'\t\t(stroke (width {ancho}) (type solid)) (fill no) (layer "{capa}"))\n')


def texto(t, x, y, capa, alto=0.8, grosor=0.12, just=None, extra=""):
    j = f" (justify {just})" if just else ""
    return (f'\t(fp_text user "{t}" (at {x:.3f} {y:.3f}) (layer "{capa}"){extra}\n'
            f'\t\t(effects (font (size {alto} {alto}) (thickness {grosor})){j}))\n')


def modelo(ruta, x=0.0, y=0.0, z=0.0):
    # En el bloque model, Y crece hacia arriba (al reves que la huella).
    return (f'\t(model "{ruta}"\n\t\t(offset (xyz {x:.3f} {-y:.3f} {z:.3f}))\n'
            f'\t\t(scale (xyz 1 1 1))\n\t\t(rotate (xyz 0 0 0)))\n')


s = []
s.append(f'(footprint "{NOMBRE}"\n\t(version 20260206)\n\t(generator "msx-usb-mouse")\n'
         f'\t(layer "F.Cu")\n')
s.append('\t(descr "Waveshare RP2350-USB-A (17.5x33 mm, 2x9 castellated/THT, pitch 2.54 mm, '
         'rows 15.24 mm apart), on 2.54 mm pin headers or soldered flat. '
         'https://www.waveshare.com/wiki/RP2350-USB-A")\n')
s.append('\t(tags "RP2350 Waveshare module castellated USB-A")\n')
s.append('\t(property "Reference" "REF**" (at 0 -20.0 0) (layer "F.SilkS")\n'
         '\t\t(effects (font (size 1 1) (thickness 0.15))))\n')
s.append(f'\t(property "Value" "{NOMBRE}" (at 0 20.0 0) (layer "F.Fab")\n'
         '\t\t(effects (font (size 1 1) (thickness 0.15))))\n')
s.append('\t(attr through_hole)\n')

# Contorno del modulo y de lo que sobresale (fab)
s.append(rect(-ANCHO / 2, -LARGO / 2, ANCHO / 2, LARGO / 2, "F.Fab", 0.1))
s.append(rect(-4.47, -LARGO / 2 - 1.8, 4.47, -LARGO / 2 + 5.55, "F.Fab", 0.1))       # USB-C
s.append(rect(-6.56, LARGO / 2 - 8.8, 6.56, LARGO / 2 + 1.8, "F.Fab", 0.1))          # USB-A
s.append(texto("USB-C", 0, -LARGO / 2 + 2.0, "F.Fab", 0.8))
s.append(texto("USB-A", 0, LARGO / 2 - 3.0, "F.Fab", 0.8))
s.append(texto("${REFERENCE}", 0, 0, "F.Fab", 1.0, 0.15))

# Serigrafia: contorno por fuera de los pads, extremos y marca del pin 1
xs = X_FILA + PAD_CORRIDO + PAD_LARGO / 2 + 0.25     # 10.02
ys0, ys1 = -LARGO / 2, LARGO / 2
for lado in (-1, 1):
    s.append(linea(lado * xs, ys0, lado * xs, Y_PRIMERO - 1.2, "F.SilkS", 0.12))
    # En el extremo del USB-A no hay linea: suele quedar al ras del borde de la placa.
    s.append(linea(lado * xs, Y_PRIMERO + 8 * PASO + 1.2, lado * xs, ys1 - 0.8, "F.SilkS", 0.12))
s.append(linea(-xs, ys0, -4.6, ys0, "F.SilkS", 0.12))
s.append(linea(4.6, ys0, xs, ys0, "F.SilkS", 0.12))
x1, y1 = posicion(1)
s.append(f'\t(fp_poly (pts (xy {xs + 0.15:.3f} {y1:.3f}) (xy {xs + 0.85:.3f} {y1 - 0.5:.3f}) '
         f'(xy {xs + 0.85:.3f} {y1 + 0.5:.3f}))\n\t\t(stroke (width 0.1) (type solid)) (fill yes) '
         f'(layer "F.SilkS"))\n')
for n, t in ETIQUETAS.items():
    x, y = posicion(n)
    if x > 0:
        s.append(texto(t, xs + 1.05, y, "F.SilkS", 0.8, 0.13, "left"))
    else:
        s.append(texto(t, -xs - 0.3, y, "F.SilkS", 0.8, 0.13, "right"))

# Patio: modulo, pads y lo que sobresalen los conectores
cx = X_FILA + PAD_CORRIDO + PAD_LARGO / 2 + 0.25
s.append(rect(-cx, -LARGO / 2 - 1.8 - 0.25, cx, LARGO / 2 + 1.8 + 0.25, "F.CrtYd", 0.05))

# Pads
for n in range(1, 19):
    x, y = posicion(n)
    forma = "roundrect" if n == 1 else "oval"
    corrido = PAD_CORRIDO if x > 0 else -PAD_CORRIDO
    rr = " (roundrect_rratio 0.15)" if n == 1 else ""
    s.append(f'\t(pad "{n}" thru_hole {forma} (at {x:.3f} {y:.3f}) '
             f'(size {PAD_LARGO} {PAD_ANCHO}) (drill {AGUJERO} (offset {corrido} 0)) '
             f'(layers "*.Cu" "*.Mask"){rr} (remove_unused_layers no))\n')

# Modelos 3D: el modulo encima de dos tiras macho de 1x9
s.append(modelo("${KIPRJMOD}/lib/3d/Waveshare_RP2350-USB-A.wrl", 0, 0, ALTURA_TIRA))
tira = "${KICAD10_3DMODEL_DIR}/Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x09_P2.54mm_Vertical.step"
s.append(modelo(tira, X_FILA, Y_PRIMERO))
s.append(modelo(tira, -X_FILA, Y_PRIMERO))
s.append(')\n')

os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
with open(SALIDA, "w") as f:
    f.write("".join(s))
print("ok:", SALIDA)
