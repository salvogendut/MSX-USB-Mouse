# Caja imprimible (dos piezas) para la placa base con el modulo montado.
#
# Correr con FreeCAD (flatpak) desde hardware/carrier, despues de exportar
# el STEP de la placa (fab/msx-usb-mouse-carrier.step):
#   flatpak run --command=FreeCADCmd org.freecad.FreeCAD \
#       -c "exec(open('tools/caja.py').read())"
#
# Escribe:
#   caja/msx-usb-mouse-caja-fondo.stl   lado del DE-9, en posicion de impresion
#   caja/msx-usb-mouse-caja-tapa.stl    lado del modulo, dada vuelta para imprimir
#   caja/msx-usb-mouse-caja.step        las dos piezas armadas, en las
#                                       coordenadas del STEP de la placa
#   build/caja-fondo.wrl, build/caja-tapa.wrl   para los renders de KiCad
# y comprueba contra el STEP de la placa que no haya interferencias, ni
# armada ni al bajar la tapa o al apoyar la placa en el fondo.
#
# Coordenadas: x e y como en la placa de KiCad (y crece hacia el USB-A), z = 0
# en la cara inferior de la placa. Las piezas se construyen en las del STEP
# (y_step = -y), que es lo que usa KiCad para los modelos 3D.
#
# Cotas del DE-9 sacadas del modelo de KiCad (DSUB-9_Socket_Horizontal_
# P2.77x2.84mm_EdgePinOffset7.70mm_Housed_MountingHolesOffset9.12mm): brida
# de 30,8 x 12,5 con la cara en y = 79,66 y el borde de arriba al ras de la
# cara inferior de la placa; cuerpo hasta y = 92,34; los clips de los agujeros
# de montaje salen 3,7 mm por arriba de la placa.

import os
import sys
import FreeCAD
import Part
import Mesh
import MeshPart
from FreeCAD import Vector as V

AQUI = os.getcwd()
STEP_PLACA = os.path.join(AQUI, "fab", "msx-usb-mouse-carrier.step")
DIR_CAJA = os.path.join(AQUI, "caja")
DIR_BUILD = os.path.join(AQUI, "build")
FUENTE = "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"
EPS = 0.01



def falla(mensaje):
    print("ERROR:", mensaje, flush=True)
    raise SystemExit(1)


# --- Placa y lo que lleva (de placa.py, del modelo del modulo y del DE-9)
X0 = 100.0
PLACA = [(83.5, 80.0), (116.5, 80.0), (116.5, 93.0), (113.0, 96.5), (113.0, 127.0),
         (87.0, 127.0), (87.0, 96.5), (83.5, 93.0)]
ESP_PLACA = 1.6
BRIDA_Y = 79.66                       # cara de la brida del DE-9
BRIDA_X = (84.6, 115.4)
DB9_FONDO_Y = 92.34                   # fin del cuerpo del DE-9
DB9_ABAJO_Z = -12.59                  # borde inferior de la brida
CLIPS_Z = 5.32                        # clips de montaje del DE-9, por arriba
MOD_X = (91.11, 108.89)               # modulo con las tiras de pines
MOD_Y0 = 92.14                        # punta del USB-C
USBA_X = (93.44, 106.56)              # USB-A: 13,12 de ancho
USBA_Z = (5.14, 10.94)                # sobre la cara superior del modulo
USBA_CARA_Y = 128.80
LED = (105.45, 105.8)                 # WS2812 del modulo
LED_TOPE_Z = 5.84

# --- Caja
HOLGURA = 0.25                        # alrededor de la placa
LABIO = 1.2                           # chapa delante de la brida
Y_FRENTE = BRIDA_Y - 0.15 - LABIO     # cara delantera de la caja
Y_LABIO = BRIDA_Y - 0.15              # cara interior del labio
Y_ATRAS_IN = 127.0 + HOLGURA          # cara interior de la pared trasera
Y_ATRAS = USBA_CARA_Y + 0.4           # cara trasera: el USB-A queda 0,4 adentro
X_IZQ, X_DER = 81.0, 119.0            # 38 mm de ancho
Z_ABAJO = DB9_ABAJO_Z - 0.31 - 1.6    # piso de 1,6
Z_TECHO_IN = USBA_Z[1] + 0.3
Z_ARRIBA = Z_TECHO_IN + 1.66          # techo de 1,66
Z_CORTE = -0.9                        # union de las dos piezas
R_VERT, CHAFLAN = 3.0, 0.8            # aristas exteriores: verticales y cama

VENTANA = (X0 - 9.5, X0 + 9.5, -11.8)  # boca del DE-9: abierta hasta el corte
TORNILLOS = [(x, y) for x in (85.0, 115.0) for y in (99.0, 122.0)]
D_PASO, D_CABEZA, D_GUIA = 3.4, 6.0, 2.5   # M3: pasante, cabeza, guia para roscar
Z_CABEZA = Z_CORTE + 7.0              # apoyo de la cabeza: M3x16 rosca 9 mm
Z_GUIA = Z_CORTE - 11.0
MOD_CAV_X = (MOD_X[0] - 0.5, MOD_X[1] + 0.5)


def caja(x0, x1, y0, y1, z0, z1):
    """Prisma con x, y de KiCad y z; lo pasa a coordenadas del STEP."""
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, -y1, z0))


def cilindro(x, y, r, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(x, -y, z0))


def poligono(puntos, z0, z1):
    w = Part.makePolygon([V(x, -y, z0) for x, y in puntos] + [V(puntos[0][0], -puntos[0][1], z0)])
    return Part.Face(w).extrude(V(0, 0, z1 - z0))


def contorno_placa(holgura):
    w = Part.makePolygon([V(x, -y, 0) for x, y in PLACA] + [V(PLACA[0][0], -PLACA[0][1], 0)])
    return Part.Face(w).makeOffset2D(holgura, join=2)


def exterior():
    s = caja(X_IZQ, X_DER, Y_FRENTE, Y_ATRAS, Z_ABAJO, Z_ARRIBA)
    verticales = [e for e in s.Edges
                  if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1]
    s = s.makeFillet(R_VERT, verticales)
    horizontales = [e for e in s.Edges
                    if all(abs(v.Point.z - Z_ABAJO) < 1e-6 or abs(v.Point.z - Z_ARRIBA) < 1e-6
                           for v in e.Vertexes)]
    # Chaflan y no redondeo: arriba y abajo son las caras que van sobre la
    # cama de la impresora, y un redondeo ahi es un voladizo casi horizontal.
    return s.makeChamfer(CHAFLAN, horizontales)


def texto_abajo(texto, largo, profundidad):
    """Texto grabado en el piso del fondo, de `largo` mm. Se lee con el
    adaptador enchufado (el fondo queda arriba), del DE-9 hacia el USB-A."""
    prueba = Part.makeWireString(texto, FUENTE, 10.0, 0)
    medida = Part.makeCompound([w for ws in prueba for w in ws]).BoundBox.XLength
    letras = Part.makeWireString(texto, FUENTE, 10.0 * largo / medida, 0)
    caras = [Part.makeFace(ws, "Part::FaceMakerBullseye") for ws in letras if ws]
    t = Part.makeCompound(caras)
    b = t.BoundBox
    t.translate(V(-(b.XMin + b.XMax) / 2, -(b.YMin + b.YMax) / 2, 0))
    m = FreeCAD.Matrix(0, -1, 0, 0,
                       -1, 0, 0, 0,
                       0, 0, -1, 0,
                       0, 0, 0, 1)
    t = t.transformGeometry(m)
    yc = (Y_FRENTE + Y_ATRAS) / 2
    t.translate(V(X0, -yc, Z_ABAJO - EPS))
    return t.extrude(V(0, 0, profundidad + EPS))


# --- Las dos piezas -----------------------------------------------------------

ext = exterior()
abajo_del_corte = caja(X_IZQ - 5, X_DER + 5, Y_FRENTE - 5, Y_ATRAS + 5, Z_ABAJO - 5, Z_CORTE)
arriba_del_corte = caja(X_IZQ - 5, X_DER + 5, Y_FRENTE - 5, Y_ATRAS + 5, Z_CORTE, Z_ARRIBA + 5)

# Fondo: el DE-9 y la cara inferior de la placa.
fondo = ext.common(abajo_del_corte)
z_piso = Z_ABAJO + 1.6
huecos = [
    # cuerpo del DE-9
    caja(BRIDA_X[0] - 0.15, BRIDA_X[1] + 0.15, Y_LABIO, DB9_FONDO_Y + 0.26, z_piso, Z_CORTE + EPS),
    # debajo del modulo: puntas de las tiras de pines y los SMD de abajo
    caja(MOD_CAV_X[0], MOD_CAV_X[1], DB9_FONDO_Y, 125.4, z_piso, Z_CORTE + EPS),
]
# boca del DE-9, abierta hacia arriba para que el conector entre de arriba
x0, x1, zb = VENTANA
boca = caja(x0, x1, Y_FRENTE - 1, Y_LABIO + EPS, zb + 1.5, Z_CORTE + EPS)
boca = boca.fuse(caja(x0 + 1.5, x1 - 1.5, Y_FRENTE - 1, Y_LABIO + EPS, zb, Z_CORTE + EPS))
for xc in (x0 + 1.5, x1 - 1.5):
    boca = boca.fuse(Part.makeCylinder(1.5, Y_LABIO - Y_FRENTE + 1 + EPS,
                                       V(xc, -(Y_LABIO + EPS), zb + 1.5), V(0, 1, 0)))
huecos.append(boca)
for x, y in TORNILLOS:
    huecos.append(cilindro(x, y, D_GUIA / 2, Z_GUIA, Z_CORTE + EPS))
huecos.append(texto_abajo("MSX-USB-Mouse", 38.0, 0.5))
for h in huecos:
    fondo = fondo.cut(h)
# apoyos de la placa (suben hasta la cara inferior de la placa) y lengueta
# que tapa la ranura del USB-A por debajo del conector
apoyos = [
    caja(87.0 + HOLGURA, MOD_CAV_X[0], 96.5 + 0.4, 126.9, Z_CORTE - EPS, 0.0),
    caja(MOD_CAV_X[1], 113.0 - HOLGURA, 96.5 + 0.4, 126.9, Z_CORTE - EPS, 0.0),
    caja(87.0 + HOLGURA, 113.0 - HOLGURA, 125.4, 126.9, Z_CORTE - EPS, 0.0),
    caja(USBA_X[0] - 0.3 + 0.15, USBA_X[1] + 0.3 - 0.15, Y_ATRAS_IN, Y_ATRAS,
         Z_CORTE - EPS, USBA_Z[0] - 0.3),
]
for a in apoyos:
    fondo = fondo.fuse(a)
fondo = fondo.removeSplitter()

# Tapa: la placa, el modulo y el USB-A.
tapa = ext.common(arriba_del_corte)
huecos = [
    # la placa, y el borde de arriba de la brida (llega hasta z = -0,08)
    contorno_placa(HOLGURA).extrude(V(0, 0, ESP_PLACA + 0.1 - Z_CORTE + EPS))
    .translated(V(0, 0, Z_CORTE - EPS)),
    caja(BRIDA_X[0] - 0.15, BRIDA_X[1] + 0.15, Y_LABIO, DB9_FONDO_Y + 0.26, Z_CORTE - EPS, 0.0),
    # zona delantera: pines y clips del DE-9
    caja(85.9, 114.1, 80.3, DB9_FONDO_Y + 0.26, ESP_PLACA, CLIPS_Z + 0.6),
    # modulo
    caja(MOD_CAV_X[0], MOD_CAV_X[1], MOD_Y0 - 0.35, Y_ATRAS_IN, ESP_PLACA, Z_TECHO_IN),
    # ranura del USB-A, abierta por abajo
    caja(USBA_X[0] - 0.3, USBA_X[1] + 0.3, Y_ATRAS_IN - EPS, Y_ATRAS + 1, Z_CORTE - EPS, Z_TECHO_IN),
]
for x, y in TORNILLOS:
    huecos.append(cilindro(x, y, D_PASO / 2, Z_CORTE - EPS, Z_ARRIBA + 1))
    huecos.append(cilindro(x, y, D_CABEZA / 2, Z_CABEZA, Z_ARRIBA + 1))
for h in huecos:
    tapa = tapa.cut(h)
# tubito para un trozo de filamento transparente de 1,75 sobre el LED
tubo_z = LED_TOPE_Z + 0.6
tapa = tapa.fuse(cilindro(LED[0], LED[1], 1.6, tubo_z, Z_TECHO_IN + EPS))
tapa = tapa.cut(cilindro(LED[0], LED[1], 0.95, tubo_z - 1, Z_ARRIBA + 1))
tapa = tapa.removeSplitter()

for nombre, s in (("fondo", fondo), ("tapa", tapa)):
    if not s.isValid() or len(s.Solids) != 1:
        falla(f"{nombre}: solido invalido ({len(s.Solids)} solidos)")

# --- Comprobaciones contra la placa ------------------------------------------

placa = Part.read(STEP_PLACA)
solidos = placa.Solids


def interferencia(pieza, dz=0.0):
    p = pieza.translated(V(0, 0, dz))
    bp = p.BoundBox
    cerca = [s for s in solidos if s.BoundBox.intersect(bp)]
    return p.common(Part.makeCompound(cerca)).Volume if cerca else 0.0


for nombre, pieza in (("fondo", fondo), ("tapa", tapa)):
    v = interferencia(pieza)
    if v > 0.01:
        falla(f"{nombre}: choca con la placa armada ({v:.3f} mm3)")
v = fondo.common(tapa).Volume
if v > 0.01:
    falla(f"fondo y tapa se superponen ({v:.3f} mm3)")
# armado: la placa baja sobre el fondo y la tapa baja sobre la placa. Se
# prueba cada 0,5 mm hasta que la pieza queda del todo afuera.
for nombre, pieza, signo, hasta in (("fondo", fondo, -1, 18.0), ("tapa", tapa, 1, 12.5)):
    for i in range(1, int(hasta / 0.5) + 1):
        v = interferencia(pieza, signo * 0.5 * i)
        if v > 0.01:
            falla(f"{nombre}: no se puede armar, choca a {0.5 * i} mm ({v:.3f} mm3)")
print("ok: sin interferencias con la placa, armada ni al armar", flush=True)

# --- Salida -------------------------------------------------------------------

os.makedirs(DIR_CAJA, exist_ok=True)
os.makedirs(DIR_BUILD, exist_ok=True)
Part.makeCompound([fondo, tapa]).exportStep(os.path.join(DIR_CAJA, "msx-usb-mouse-caja.step"))


def para_imprimir(s, dar_vuelta):
    s = s.copy()
    if dar_vuelta:
        s.rotate(V(0, 0, 0), V(0, 1, 0), 180)
    b = s.BoundBox
    s.translate(V(-(b.XMin + b.XMax) / 2, -(b.YMin + b.YMax) / 2, -b.ZMin))
    return s


for nombre, s, vuelta in (("fondo", fondo, False), ("tapa", tapa, True)):
    # Con AngularDeflection < 0,2 las curvas de las letras dan triangulos
    # astilla que se cortan entre si; 0,01 de desvio lineal ya afina los
    # redondeos.
    m = MeshPart.meshFromShape(Shape=para_imprimir(s, vuelta), LinearDeflection=0.01,
                               AngularDeflection=0.2, Relative=False)
    if not m.isSolid() or m.hasNonManifolds() or m.hasSelfIntersections():
        falla(f"{nombre}: la malla no es cerrada o se corta a si misma")
    ruta = os.path.join(DIR_CAJA, f"msx-usb-mouse-caja-{nombre}.stl")
    m.write(ruta)
    b = m.BoundBox
    print(f"ok: {ruta} {b.XLength:.1f} x {b.YLength:.1f} x {b.ZLength:.1f} mm, "
          f"{m.CountFacets} triangulos, {s.Volume / 1000:.1f} cm3", flush=True)


def escribir_wrl(ruta, s, color):
    """Una malla por cara, con las normales de la superficie en cada vertice:
    si no, KiCad las promedia entre triangulos astilla y las caras planas
    salen con manchas oscuras."""
    k = 1 / 2.54                       # KiCad: 1 unidad VRML = 0,1 pulgada
    pts, normales, tris = [], [], []
    for cara in s.Faces:
        p, t = cara.tessellate(0.03)
        base = len(pts)
        for q in p:
            n = cara.normalAt(*cara.Surface.parameter(q))
            normales.append(n.normalize() if n.Length > 0 else n)
        pts += p
        tris += [(a + base, b + base, c + base) for (a, b, c) in t]
    with open(ruta, "w") as f:
        f.write("#VRML V2.0 utf8\n# Caja MSX-USB-Mouse (para los renders)\n")
        f.write("Shape {\n  appearance Appearance { material Material {\n")
        f.write("    diffuseColor %.3f %.3f %.3f\n" % color)
        f.write("    specularColor 0 0 0\n    ambientIntensity 0.3\n")  # mate: con brillo,
        # el raytracing de KiCad refleja el entorno en las caras planas
        f.write("    shininess 0\n  } }\n")
        f.write("  geometry IndexedFaceSet {\n    creaseAngle 0.6\n")
        f.write("    coord Coordinate { point [\n")
        f.write(",\n".join("      %.5f %.5f %.5f" % (q.x * k, q.y * k, q.z * k) for q in pts))
        f.write("\n    ] }\n    normal Normal { vector [\n")
        f.write(",\n".join("      %.4f %.4f %.4f" % (n.x, n.y, n.z) for n in normales))
        f.write("\n    ] }\n    normalPerVertex TRUE\n    coordIndex [\n")
        f.write(",\n".join("      %d,%d,%d,-1" % t for t in tris))
        f.write("\n    ]\n  }\n}\n")


COLOR = (0.36, 0.37, 0.40)
escribir_wrl(os.path.join(DIR_BUILD, "caja-fondo.wrl"), fondo, COLOR)
escribir_wrl(os.path.join(DIR_BUILD, "caja-tapa.wrl"), tapa, COLOR)
print("ok: caja/ y build/caja-*.wrl", flush=True)
