# Modelo 3D aproximado de la Waveshare RP2350-USB-A.
#
# Medidas del plano de Waveshare (RP2350-USB-A-details-9.jpg): placa de
# 17,50 x 33,00 mm, dos tiras de 9 agujeros con paso 2,54 mm a 1,13 mm de los
# bordes largos, el primero a 2,88 mm del extremo del USB-C, USB-C de 8,94 mm
# de ancho (4,30 mm a cada lado), USB-A de 13,12 mm (2,19 mm a cada lado).
# Lo demas (posicion de los integrados, alturas, espesor de la placa) es
# estimado de las fotos: sirve para los renders y para ver interferencias, no
# para fabricar nada que dependa de esas cotas.
#
# Correr con FreeCAD (flatpak):
#   flatpak run --command=FreeCADCmd org.freecad.FreeCAD \
#       -c "exec(open('tools/modelo_rp2350_usb_a.py').read())"
# desde hardware/carrier. Escribe lib/3d/Waveshare_RP2350-USB-A.{wrl,step}.
#
# Coordenadas: origen en el centro de la placa, cara inferior en z = 0. En el
# modelo (convencion de KiCad) X a la derecha, Y hacia el USB-C, Z hacia
# arriba. Las cotas se escriben como en el plano: u desde el borde izquierdo,
# v desde el extremo del USB-C hacia el USB-A.

import os
import FreeCAD
import Part
from FreeCAD import Vector as V

SALIDA = os.path.join(os.getcwd(), "lib", "3d", "Waveshare_RP2350-USB-A")

ANCHO, LARGO, ESPESOR = 17.5, 33.0, 1.0
PASO = 2.54
FILA = 1.13             # centro de los agujeros desde el borde largo
PRIMERO = 2.88          # primer agujero desde el extremo del USB-C
TOPE = ESPESOR          # cara superior


def X(u):
    return u - ANCHO / 2


def Y(v):
    return LARGO / 2 - v


def caja(u, v, du, dv, z, dz):
    """Caja con la esquina (u, v) del lado izquierdo / USB-C."""
    return Part.makeBox(du, dv, dz, V(X(u), Y(v + dv), z))


def cilindro(u, v, r, z, dz):
    return Part.makeCylinder(r, dz, V(X(u), Y(v), z))


def obround_y(u_c, v0, ancho, alto, largo, z0):
    """Prisma de seccion ovalada (como el USB-C), extruido en +v."""
    r = alto / 2
    recto = ancho - alto
    c = Part.makeBox(recto, largo, alto, V(X(u_c) - recto / 2, Y(v0 + largo), z0))
    for s in (-1, 1):
        cil = Part.makeCylinder(r, largo, V(X(u_c) + s * recto / 2, Y(v0 + largo), z0 + r),
                                V(0, 1, 0))
        c = c.fuse(cil)
    return c.removeSplitter()


partes = {}             # color -> lista de solidos


def agregar(color, solido):
    partes.setdefault(color, []).append(solido)


AZUL = (0.07, 0.20, 0.52)
ORO = (0.86, 0.68, 0.24)
METAL = (0.60, 0.61, 0.64)
NEGRO = (0.07, 0.07, 0.08)
GRIS = (0.30, 0.30, 0.32)
BLANCO = (0.93, 0.93, 0.88)
CERAMICA = (0.72, 0.58, 0.40)

# --- Placa, con esquinas redondeadas (R2 del lado del USB-A, R1 del USB-C)
pcb = Part.makeBox(ANCHO, LARGO, ESPESOR, V(-ANCHO / 2, -LARGO / 2, 0))
verticales = [e for e in pcb.Edges
              if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 0.5]
abajo = [e for e in verticales if e.Vertexes[0].Point.y < 0]
arriba = [e for e in verticales if e.Vertexes[0].Point.y > 0]
pcb = pcb.makeFillet(2.0, abajo)
verticales = [e for e in pcb.Edges
              if e.Curve.TypeId == 'Part::GeomLine'
              and abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 0.5
              and e.Vertexes[0].Point.y > LARGO / 2 - 0.01]
pcb = pcb.makeFillet(1.0, verticales)

agujeros = []
for i in range(9):
    v = PRIMERO + i * PASO
    for u in (FILA, ANCHO - FILA):
        agujeros.append((u, v))
for (u, v) in agujeros:
    pcb = pcb.cut(cilindro(u, v, 0.5, -1, ESPESOR + 2))
agregar(AZUL, pcb)

# Pads dorados arriba y abajo (del agujero al borde) y el metalizado del canto
for (u, v) in agujeros:
    izq = u < ANCHO / 2
    u0 = 0.0 if izq else u - 0.8
    du = u + 0.8 if izq else ANCHO - u0
    for z in (-0.03, ESPESOR):
        pad = caja(u0, v - 0.8, du, 1.6, z, 0.03)
        pad = pad.fuse(cilindro(u, v, 0.8, z, 0.03))
        pad = pad.cut(cilindro(u, v, 0.5, z - 1, 2))
        agregar(ORO, pad)
    canto = caja(-0.03 if izq else ANCHO, v - 0.6, 0.03, 1.2, -0.03, ESPESOR + 0.06)
    agregar(ORO, canto)

# --- USB-C (sale 1,8 mm del borde)
usbc = obround_y(ANCHO / 2, -1.8, 8.94, 3.26, 7.35, TOPE)
agregar(METAL, usbc)
agregar(NEGRO, obround_y(ANCHO / 2, -1.83, 8.2, 2.5, 0.05, TOPE + 0.38))
agregar(GRIS, caja(ANCHO / 2 - 3.3, -1.86, 6.6, 0.05, TOPE + 1.33, 0.6))

# --- Botones BOOT y RESET
for u in (4.24, 12.4):
    agregar(METAL, caja(u - 1.6, 8.5 - 1.35, 3.2, 2.7, TOPE, 1.2))
    agregar(NEGRO, cilindro(u, 8.5, 0.75, TOPE + 1.2, 0.35))

# --- RP2350A (QFN-60, 7 x 7) y demas integrados
agregar(NEGRO, caja(8.67 - 3.5, 14.85 - 3.5, 7.0, 7.0, TOPE, 0.85))
agregar(METAL, caja(3.2 - 1.0, 12.7 - 1.25, 2.0, 2.5, TOPE, 0.8))      # cristal
agregar(BLANCO, caja(14.2 - 0.75, 11.8 - 0.75, 1.5, 1.5, TOPE, 0.7))   # WS2812
agregar(NEGRO, caja(12.4 - 1.8, 20.6 - 1.35, 3.6, 2.7, TOPE, 0.6))     # flash
agregar(NEGRO, caja(3.3 - 1.5, 20.3 - 0.9, 3.0, 1.8, TOPE, 1.1))       # LDO
agregar(NEGRO, caja(7.3 - 1.0, 20.0 - 1.0, 2.0, 2.0, TOPE, 0.9))
# Pasivos 0402 sueltos, para que no se vea vacia
for (u, v, color) in [(2.4, 15.2, CERAMICA), (2.4, 16.6, CERAMICA), (2.4, 18.0, GRIS),
                      (4.0, 15.2, GRIS), (4.0, 16.6, CERAMICA), (4.0, 18.0, CERAMICA),
                      (13.4, 14.0, CERAMICA), (13.4, 15.4, GRIS), (13.4, 16.8, CERAMICA),
                      (13.4, 18.2, CERAMICA), (15.0, 9.8, CERAMICA), (2.6, 9.8, CERAMICA),
                      (9.0, 19.8, CERAMICA), (10.3, 22.4, GRIS), (5.6, 22.4, CERAMICA),
                      (8.0, 6.4, GRIS), (9.5, 6.4, GRIS)]:
    agregar(color, caja(u - 0.25, v - 0.5, 0.5, 1.0, TOPE, 0.4))

# --- USB-A (13,12 de ancho, sale 1,8 mm del extremo)
UA_U0, UA_V0, UA_V1 = 2.19, 24.2, LARGO + 1.8
UA_ANCHO, UA_ALTO = 13.12, 5.8
shell = caja(UA_U0, UA_V0, UA_ANCHO, UA_V1 - UA_V0, TOPE, UA_ALTO)
hueco = caja(UA_U0 + 0.3, UA_V0 + 1.0, UA_ANCHO - 0.6, UA_V1 - UA_V0, TOPE + 0.3, UA_ALTO - 0.6)
agregar(METAL, shell.cut(hueco))
agregar(GRIS, caja(UA_U0 + 0.3, UA_V0 + 0.95, UA_ANCHO - 0.6, 0.05, TOPE + 0.3, UA_ALTO - 0.6))
# Lengua de plastico, arriba, con los contactos por debajo
lengua_z = TOPE + UA_ALTO - 0.3 - 1.0 - 1.9
agregar(NEGRO, caja(UA_U0 + 1.06, UA_V0 + 1.0, 11.0, UA_V1 - UA_V0 - 1.6, lengua_z, 1.9))
for k in range(4):
    u = UA_U0 + UA_ANCHO / 2 + (k - 1.5) * 2.5
    agregar(ORO, caja(u - 0.5, UA_V0 + 4.0, 1.0, UA_V1 - UA_V0 - 5.0, lengua_z - 0.05, 0.05))

# --- Salida -----------------------------------------------------------------

def escribir_wrl(ruta):
    # KiCad: 1 unidad VRML = 0,1 pulgada
    k = 1 / 2.54
    with open(ruta, "w") as f:
        f.write("#VRML V2.0 utf8\n")
        f.write("# Waveshare RP2350-USB-A, modelo aproximado (MSX-USB-Mouse)\n")
        for color, solidos in partes.items():
            puntos, caras = [], []
            for s in solidos:
                pts, tris = s.tessellate(0.05)
                base = len(puntos)
                puntos += pts
                caras += [(a + base, b + base, c + base) for (a, b, c) in tris]
            brillo = 0.45 if color in (METAL, ORO) else 0.15
            f.write("Shape {\n  appearance Appearance { material Material {\n")
            f.write("    diffuseColor %.3f %.3f %.3f\n" % color)
            f.write("    specularColor %.2f %.2f %.2f\n" % ((brillo,) * 3))
            f.write("    ambientIntensity 0.3\n    shininess %.2f\n  } }\n" % brillo)
            f.write("  geometry IndexedFaceSet {\n    creaseAngle 0.5\n")
            f.write("    coord Coordinate { point [\n")
            f.write(",\n".join("      %.5f %.5f %.5f" % (p.x * k, p.y * k, p.z * k)
                               for p in puntos))
            f.write("\n    ] }\n    coordIndex [\n")
            f.write(",\n".join("      %d,%d,%d,-1" % c for c in caras))
            f.write("\n    ]\n  }\n}\n")


escribir_wrl(SALIDA + ".wrl")

todo = Part.makeCompound([s for solidos in partes.values() for s in solidos])
todo.exportStep(SALIDA + ".step")
print("ok:", SALIDA, sum(len(s) for s in partes.values()), "solidos")
