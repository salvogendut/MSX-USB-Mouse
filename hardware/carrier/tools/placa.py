# Genera la placa (msx-usb-mouse-carrier.kicad_pcb) a partir de la netlist del
# esquematico: ubica las piezas, dibuja el contorno, rutea y llena los planos.
#
# Correr con el Python de KiCad (flatpak), desde hardware/carrier:
#   flatpak run --command=kicad-cli org.kicad.kicad sch export netlist \
#       -o build/carrier.net msx-usb-mouse-carrier.kicad_sch
#   flatpak run --command=python3 org.kicad.kicad tools/placa.py
#
# Coordenadas en mm. Y0 es el borde delantero (el del DE-9); Y crece hacia el
# USB-A del modulo. Todas las piezas SMD van en la cara inferior, con el DE-9.

import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sexpr  # noqa: E402

AQUI = os.getcwd()
PROYECTO = "msx-usb-mouse-carrier"
PCB = os.path.join(AQUI, PROYECTO + ".kicad_pcb")
NETLIST = os.path.join(AQUI, "build", "carrier.net")
LIB_KICAD = "/app/extensions/Library/footprints"
LIB_PROPIA = os.path.join(AQUI, "lib", "msx-usb-mouse.pretty")

X0, Y0 = 100.0, 80.0            # centro del borde delantero
MOD_Y = Y0 + 14.0 + 16.5        # centro del modulo (su borde del USB-C a 14 mm del frente)
LARGO = 47.0                    # el extremo del modulo (USB-A) queda al ras del borde trasero
ANCHO_DB9 = 33.0
ANCHO_MOD = 26.0

mm = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def xy(v):
    return round(pcbnew.ToMM(v.x), 3), round(pcbnew.ToMM(v.y), 3)


# ---------------------------------------------------------------------------
# Netlist

def leer_netlist():
    arbol = sexpr.parse(open(NETLIST).read())
    comps = {}
    for c in sexpr.find_all(sexpr.find(arbol, "components"), "comp"):
        ref = str(sexpr.find(c, "ref")[1])
        ds = sexpr.find(c, "datasheet")
        de = sexpr.find(c, "description")
        comps[ref] = {
            "valor": str(sexpr.find(c, "value")[1]),
            "huella": str(sexpr.find(c, "footprint")[1]),
            "uuid": str(sexpr.find(c, "tstamps")[1]),
            "datasheet": str(ds[1]) if ds else "",
            "descripcion": str(de[1]) if de else "",
        }
    redes = {}
    for n in sexpr.find_all(sexpr.find(arbol, "nets"), "net"):
        nombre = str(sexpr.find(n, "name")[1])
        for nodo in sexpr.find_all(n, "node"):
            redes[(str(sexpr.find(nodo, "ref")[1]), str(sexpr.find(nodo, "pin")[1]))] = nombre
    return comps, redes


# ---------------------------------------------------------------------------

def nueva_placa():
    if os.path.exists(PCB):
        os.remove(PCB)
    b = pcbnew.NewBoard(PCB)
    b.SetCopperLayerCount(2)
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    ds.m_TrackMinWidth = mm(0.2)
    ds.m_MinClearance = mm(0.2)
    ds.m_ViasMinSize = mm(0.6)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_HoleToHoleMin = mm(0.25)
    ds.m_CopperEdgeClearance = mm(0.3)
    ds.m_SolderMaskExpansion = mm(0.05)

    clases = ds.m_NetSettings
    defecto = clases.GetDefaultNetclass()
    defecto.SetTrackWidth(mm(0.3))
    defecto.SetClearance(mm(0.2))
    defecto.SetViaDiameter(mm(0.6))
    defecto.SetViaDrill(mm(0.3))
    pot = pcbnew.NETCLASS("Potencia")
    pot.SetTrackWidth(mm(0.6))
    pot.SetClearance(mm(0.2))
    pot.SetViaDiameter(mm(0.8))
    pot.SetViaDrill(mm(0.4))
    clases.SetNetclass("Potencia", pot)
    for red in ("/VSYS", "/+5V_MSX", "GND"):
        clases.SetNetclassPatternAssignment(red, "Potencia")
    return b


def cargar_huella(lib_id):
    lib, nombre = lib_id.split(":")
    ruta = LIB_PROPIA if lib == "msx-usb-mouse" else os.path.join(LIB_KICAD, lib + ".pretty")
    fp = pcbnew.FootprintLoad(ruta, nombre)
    if fp is None:
        raise RuntimeError("no encuentro " + lib_id)
    fp.SetFPID(pcbnew.LIB_ID(lib, nombre))
    return fp


def voltear(fp):
    try:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    except (AttributeError, TypeError):
        fp.Flip(fp.GetPosition(), True)


def colocar(b, comps, redes):
    nets = {}
    for nombre in sorted(set(redes.values())):
        n = pcbnew.NETINFO_ITEM(b, nombre)
        b.Add(n)
        nets[nombre] = n

    fps = {}
    for ref, c in comps.items():
        fp = cargar_huella(c["huella"])
        fp.SetReference(ref)
        fp.SetValue(c["valor"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
        fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(c["datasheet"])
        fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(c["descripcion"])
        b.Add(fp)
        for pad in fp.Pads():
            red = redes.get((ref, pad.GetNumber()))
            if red:
                pad.SetNet(nets[red])
        fps[ref] = fp
    return fps, nets


def mover_a(fp, x, y, ang=0, abajo=False):
    fp.SetPosition(P(x, y))
    fp.SetOrientationDegrees(ang)
    if abajo:
        voltear(fp)


def ubicar(fps):
    # J1: borde de la placa en Y0, centrado en X0, en la cara inferior.
    j1 = fps["J1"]
    mover_a(j1, 0, 0, 180, abajo=True)
    sh = [p for p in j1.Pads() if p.GetNumber() == "SH"]
    cx = sum(pcbnew.ToMM(p.GetPosition().x) for p in sh) / 2
    cy = pcbnew.ToMM(sh[0].GetPosition().y)
    j1.SetPosition(P(X0 - cx, Y0 + 9.12 - cy))

    mover_a(fps["U1"], X0, MOD_Y, 0)


def colocar_2pads(fp, p1, p2, abajo=True):
    """Ubica una pieza de dos pads con el pad 1 en p1 y el 2 hacia p2."""
    cx, cy = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
    for ang in (0, 90, 180, 270):
        mover_a(fp, cx, cy, ang, abajo)
        pads = {p.GetNumber(): xy(p.GetPosition()) for p in fp.Pads()}
        a = pads["1"]
        if (a[0] - cx) * (p1[0] - cx) + (a[1] - cy) * (p1[1] - cy) > 0.01:
            return
        # volver a la cara de arriba antes de probar otro angulo
        if abajo:
            voltear(fp)
    raise RuntimeError("no pude orientar " + fp.GetReference())


def ubicar_smd(fps):
    # D1: anodo hacia el pin 5 del DE-9, catodo junto al VSYS del modulo.
    colocar_2pads(fps["D1"], (94.46, D1_Y + 1.65), (94.46, D1_Y - 1.65))
    colocar_2pads(fps["C1"], (94.46, C_Y - 0.95), (94.46, C_Y + 0.95))
    colocar_2pads(fps["C2"], (96.7, C_Y - 0.95), (96.7, C_Y + 0.95))
    colocar_2pads(fps["R1"], (R1_X - 0.9125, Y_STROBE), (R1_X + 0.9125, Y_STROBE))
    colocar_2pads(fps["JP1"], (JP1_X + 0.65, Y_MODO), (JP1_X - 0.65, Y_MODO))


D1_Y = 95.3             # el patio del DE-9 termina en y = 92.9
C_Y = 100.0
R1_X = 103.0
JP1_X = 104.0


def pad_xy(fps, ref, num):
    for p in fps[ref].Pads():
        if p.GetNumber() == num:
            return xy(p.GetPosition())
    raise KeyError((ref, num))


# ---------------------------------------------------------------------------
# Contorno

def segmento(b, a, c, capa=pcbnew.Edge_Cuts, ancho=0.1):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a))
    s.SetEnd(P(*c))
    s.SetLayer(capa)
    s.SetWidth(mm(ancho))
    b.Add(s)


def arco(b, a, medio, c, capa=pcbnew.Edge_Cuts, ancho=0.1):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(P(*a), P(*medio), P(*c))
    s.SetLayer(capa)
    s.SetWidth(mm(ancho))
    b.Add(s)


def contorno(b):
    """Frente ancho para el DE-9, despues se angosta al ancho del modulo."""
    w1, w2 = ANCHO_DB9 / 2, ANCHO_MOD / 2
    y1, y2, y3 = Y0 + 13.0, Y0 + 16.5, Y0 + LARGO
    r1, r2 = 1.0, 2.0
    k = 1 - 1 / 2 ** 0.5
    pts = []
    # Se recorre en sentido horario desde la esquina delantera izquierda.
    izq0, der0 = X0 - w1, X0 + w1
    izq1, der1 = X0 - w2, X0 + w2
    segmento(b, (izq0 + r1, Y0), (der0 - r1, Y0))
    arco(b, (der0 - r1, Y0), (der0 - r1 * k, Y0 + r1 * k), (der0, Y0 + r1))
    segmento(b, (der0, Y0 + r1), (der0, y1))
    segmento(b, (der0, y1), (der1, y2))
    segmento(b, (der1, y2), (der1, y3 - r2))
    arco(b, (der1, y3 - r2), (der1 - r2 * k, y3 - r2 * k), (der1 - r2, y3))
    segmento(b, (der1 - r2, y3), (izq1 + r2, y3))
    arco(b, (izq1 + r2, y3), (izq1 + r2 * k, y3 - r2 * k), (izq1, y3 - r2))
    segmento(b, (izq1, y3 - r2), (izq1, y2))
    segmento(b, (izq1, y2), (izq0, y1))
    segmento(b, (izq0, y1), (izq0, Y0 + r1))
    arco(b, (izq0, Y0 + r1), (izq0 + r1 * k, Y0 + r1 * k), (izq0 + r1, Y0))
    return [(izq0, Y0), (der0, Y0), (der0, y1), (der1, y2), (der1, y3), (izq1, y3),
            (izq1, y2), (izq0, y1)]


# ---------------------------------------------------------------------------
# Ruteo

def pista(b, nets, red, capa, puntos, ancho):
    for a, c in zip(puntos, puntos[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(P(*a))
        t.SetEnd(P(*c))
        t.SetLayer(capa)
        t.SetWidth(mm(ancho))
        t.SetNet(nets[red])
        b.Add(t)


def via(b, nets, red, x, y, diam=0.6, agujero=0.3):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(P(x, y))
    v.SetWidth(mm(diam))
    v.SetDrill(mm(agujero))
    v.SetNet(nets[red])
    b.Add(v)


Y_STROBE = None         # se completan con la posicion de los pads del modulo
Y_MODO = None


def rutear(b, nets, fps):
    F, B = pcbnew.F_Cu, pcbnew.B_Cu
    SEN, POT = 0.3, 0.6

    # Cara superior: D0-D3, de la fila trasera del DE-9 a los pines 1-4 del
    # modulo, en L anidadas (la mas a la derecha va al pin mas cercano).
    for red, jpin, upin in (("/D0", "1", "1"), ("/D1", "2", "2"),
                            ("/D2", "3", "3"), ("/D3", "4", "4")):
        jx, jy = pad_xy(fps, "J1", jpin)
        ux, uy = pad_xy(fps, "U1", upin)
        pista(b, nets, red, F, [(jx, jy), (jx, uy - 0.6), (jx + 0.6, uy), (ux, uy)], SEN)

    # Cara inferior: botones y strobe, de la fila delantera, pasando entre los
    # pines de la trasera.
    for red, jpin, upin in (("/BTN_L", "6", "5"), ("/BTN_R", "7", "6")):
        jx, jy = pad_xy(fps, "J1", jpin)
        ux, uy = pad_xy(fps, "U1", upin)
        pista(b, nets, red, B, [(jx, jy), (jx, uy - 0.6), (jx + 0.6, uy), (ux, uy)], SEN)
    jx, jy = pad_xy(fps, "J1", "8")
    r1 = pad_xy(fps, "R1", "1")
    pista(b, nets, "/STROBE_MSX", B, [(jx, jy), (jx, r1[1] - 0.6), (jx + 0.6, r1[1]), r1], SEN)
    pista(b, nets, "/STROBE", B, [pad_xy(fps, "R1", "2"), pad_xy(fps, "U1", "7")], SEN)
    pista(b, nets, "/MODE", B, [pad_xy(fps, "JP1", "1"), pad_xy(fps, "U1", "8")], SEN)

    # Alimentacion (cara inferior)
    j5 = pad_xy(fps, "J1", "5")
    da, dk = pad_xy(fps, "D1", "2"), pad_xy(fps, "D1", "1")
    pista(b, nets, "/+5V_MSX", B, [j5, da], POT)
    u18 = pad_xy(fps, "U1", "18")
    c1, c2 = pad_xy(fps, "C1", "1"), pad_xy(fps, "C2", "1")
    pista(b, nets, "/VSYS", B, [u18, (u18[0] + 0.9, dk[1]), dk], POT)
    pista(b, nets, "/VSYS", B, [dk, c1, c2], POT)

    # Costuras de GND entre los dos planos
    for (x, y) in ((86.5, 83.0), (113.5, 83.0), (86.0, 92.0), (114.0, 92.0),
                   (96.0, 117.6), (104.0, 117.6), (89.6, 125.6), (110.4, 125.6),
                   (100.0, 106.0)):
        via(b, nets, "GND", x, y)


def borde_zona(borde, d=0.5):
    """El contorno de la placa metido d mm, con las esquinas curvas achaflanadas."""
    (a, _), (c, _), _, (e, _), (_, y3), _, _, (_, y1) = borde
    w1, w2 = X0 - a - d, X0 - borde[5][0] - d
    q1, q2 = 1.2, 2.2            # chaflanes en las esquinas de radio 1 y 2
    # En el chaflan de 45 grados, correr los vertices d*(raiz(2)-1) hacia el frente
    # deja la diagonal a d del borde.
    k = d * (2 ** 0.5 - 1)
    ys = [Y0 + d, y1 - k, borde[3][1] - k, y3 - d]
    return [(X0 - w1 + q1, ys[0]), (X0 + w1 - q1, ys[0]), (X0 + w1, ys[0] + q1),
            (X0 + w1, ys[1]), (X0 + w2, ys[2]), (X0 + w2, ys[3] - q2),
            (X0 + w2 - q2, ys[3]), (X0 - w2 + q2, ys[3]), (X0 - w2, ys[3] - q2),
            (X0 - w2, ys[2]), (X0 - w1, ys[1]), (X0 - w1, ys[0] + q1)]


def textos(b, fps):
    """Referencias acomodadas a mano y la serigrafia propia de la placa."""
    def ref(r, x, y, alto=0.8):
        t = fps[r].Reference()
        t.SetPosition(P(x, y))
        t.SetTextAngleDegrees(0)
        t.SetTextSize(pcbnew.VECTOR2I(mm(alto), mm(alto)))
        t.SetTextThickness(mm(0.15))

    ref("U1", 88.2, 94.4, 1.0)
    ref("J1", 100.0, 93.9)
    ref("D1", 91.4, 94.4)
    ref("C1", 94.46, 102.9)
    ref("C2", 96.7, 102.9)
    ref("R1", 103.0, 110.75)
    ref("JP1", 104.0, 116.75)
    for r in fps:
        fps[r].Value().SetVisible(False)

    def texto(t, x, y, capa, alto=1.0, grosor=0.15, just=None):
        tx = pcbnew.PCB_TEXT(b)
        tx.SetText(t)
        tx.SetPosition(P(x, y))
        tx.SetLayer(capa)
        tx.SetTextSize(pcbnew.VECTOR2I(mm(alto), mm(alto)))
        tx.SetTextThickness(mm(grosor))
        if capa == pcbnew.B_SilkS:
            tx.SetMirrored(True)
        if just == "izq":
            tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        elif just == "der":
            tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
        b.Add(tx)

    FS, BS = pcbnew.F_SilkS, pcbnew.B_SilkS
    texto("MSX-USB-Mouse", X0, Y0 + 2.6, FS, 1.5, 0.25)
    texto("placa base v1.0 - RP2350-USB-A", X0, Y0 + 4.8, FS, 0.8, 0.15)
    texto("MODO", 99.3, Y_MODO, BS, 0.8, 0.15)
    # Tabla de pines (cara inferior, debajo del modulo)
    for k, linea in enumerate(("DE-9 1-4 D0-D3  -> GP0-3",
                               "DE-9 6,7 botones -> GP4,5",
                               "DE-9 8 strobe -> 1k -> GP6",
                               "DE-9 5 +5V -> D1 -> VSYS",
                               "JP1: GP7 a GND (reservado)")):
        texto(linea, X0, 119.6 + k * 1.25, BS, 0.8, 0.13)


def planos(b, nets, borde):
    for capa, prioridad in ((pcbnew.F_Cu, 0), (pcbnew.B_Cu, 0)):
        z = pcbnew.ZONE(b)
        z.SetLayer(capa)
        z.SetNet(nets["GND"])
        z.SetAssignedPriority(prioridad)
        z.SetLocalClearance(mm(0.25))
        z.SetMinThickness(mm(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.3))
        z.SetThermalReliefSpokeWidth(mm(0.4))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        contorno_z = z.Outline()
        contorno_z.NewOutline()
        for (x, y) in borde_zona(borde):
            contorno_z.Append(mm(x), mm(y))
        b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())


def reporte(fps):
    for ref, fp in sorted(fps.items()):
        print(ref, xy(fp.GetPosition()), fp.GetOrientationDegrees(),
              "abajo" if fp.IsFlipped() else "arriba")
        for pad in fp.Pads():
            print("   ", pad.GetNumber(), xy(pad.GetPosition()), pad.GetNetname())


if __name__ == "__main__":
    comps, redes = leer_netlist()
    b = nueva_placa()
    fps, nets = colocar(b, comps, redes)
    ubicar(fps)
    Y_STROBE = pad_xy(fps, "U1", "7")[1]
    Y_MODO = pad_xy(fps, "U1", "8")[1]
    ubicar_smd(fps)
    borde = contorno(b)
    rutear(b, nets, fps)
    textos(b, fps)
    planos(b, nets, borde)
    if "-v" in sys.argv:
        reporte(fps)
    pcbnew.SaveBoard(PCB, b)
    print("ok:", PCB)
