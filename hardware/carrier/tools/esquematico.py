#!/usr/bin/env python3
# Genera el simbolo del modulo (lib/msx-usb-mouse.kicad_sym), las tablas de
# bibliotecas y el esquematico de la placa base.
#
# Uso (desde hardware/carrier):  python3 tools/esquematico.py
# Despues: kicad-cli sch upgrade, para dejarlo en el formato de KiCad 10.

import math
import os
import uuid

import sexpr
from sexpr import Q

PROYECTO = "msx-usb-mouse-carrier"
LIB_KICAD = os.environ.get(
    "KICAD_LIB",
    "/var/lib/flatpak/runtime/org.kicad.kicad.Library/x86_64/stable/active/files")
LIB_PROPIA = "msx-usb-mouse"

_ns = uuid.UUID("6b1d8a52-3f0e-4f43-9a51-6d5358c0a001")


def uid(*partes):
    return Q(str(uuid.uuid5(_ns, "/".join(str(p) for p in partes))))


RAIZ = uid("raiz")

# ---------------------------------------------------------------------------
# Simbolo del modulo

def fuente(t=1.27):
    return ["effects", ["font", ["size", t, t]]]


def prop(nombre, valor, x, y, ang=0, oculta=False, just=None):
    ef = fuente()
    if just:
        ef.append(["justify", just])
    p = ["property", Q(nombre), Q(valor), ["at", x, y, ang], ef]
    if oculta:
        p.insert(4, ["hide", "yes"])
    return p


def pin(tipo, x, y, ang, nombre, numero, largo=2.54):
    return ["pin", tipo, "line", ["at", x, y, ang], ["length", largo],
            ["name", Q(nombre), fuente()], ["number", Q(numero), fuente()]]


def simbolo_modulo():
    pines = []
    gpios = [(f"GPIO{i}", str(i + 1)) for i in range(11)]
    gpios += [(None, None)]
    gpios += [(f"GPIO{26 + i}/ADC{i}", str(12 + i)) for i in range(4)]
    for k, (nombre, num) in enumerate(gpios):
        if nombre:
            pines.append(pin("bidirectional", -10.16, 19.05 - 2.54 * k, 0, nombre, num))
    pines.append(pin("power_in", -2.54, 25.4, 270, "VSYS", "18"))
    pines.append(pin("power_out", 2.54, 25.4, 270, "3V3", "16"))
    pines.append(pin("power_in", 0, -25.4, 90, "GND", "17"))
    cuerpo = ["rectangle", ["start", -7.62, 22.86], ["end", 7.62, -22.86],
              ["stroke", ["width", 0.254], ["type", "default"]], ["fill", ["type", "background"]]]
    return ["symbol", Q("RP2350-USB-A"),
            ["pin_names", ["offset", 1.016]],
            ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "yes"],
            prop("Reference", "U", 2.54, 24.13, 0, just="left"),
            prop("Value", "RP2350-USB-A", 2.54, -24.13, 0, just="left"),
            prop("Footprint", f"{LIB_PROPIA}:Waveshare_RP2350-USB-A", 0, -27.94, 0, oculta=True),
            prop("Datasheet", "https://www.waveshare.com/wiki/RP2350-USB-A", 0, -30.48, 0, oculta=True),
            prop("Description", "Waveshare RP2350-USB-A (RP2350A, USB-A host por PIO, USB-C), "
                 "tira P1 de 18 pines", 0, -33.02, 0, oculta=True),
            prop("ki_keywords", "RP2350 Waveshare USB host", 0, 0, 0, oculta=True),
            ["symbol", Q("RP2350-USB-A_0_1"), cuerpo],
            ["symbol", Q("RP2350-USB-A_1_1")] + pines]


def escribir_lib():
    lib = ["kicad_symbol_lib", ["version", 20251024], ["generator", Q("msx-usb-mouse")],
           ["generator_version", Q("10.0")], simbolo_modulo()]
    os.makedirs("lib", exist_ok=True)
    with open(os.path.join("lib", LIB_PROPIA + ".kicad_sym"), "w") as f:
        f.write(sexpr.dump(lib) + "\n")
    return lib


# ---------------------------------------------------------------------------
# Bibliotecas

def cargar_simbolo(lib_id, propia):
    lib, nombre = lib_id.split(":")
    if lib == LIB_PROPIA:
        arbol = propia
    else:
        with open(os.path.join(LIB_KICAD, "symbols", lib + ".kicad_sym")) as f:
            arbol = sexpr.parse(f.read())
    for s in sexpr.find_all(arbol, "symbol"):
        if s[1] == nombre:
            return s
    raise KeyError(lib_id)


def pines_de(simbolo):
    r = {}
    for p in sexpr.walk(simbolo, "pin"):
        at = sexpr.find(p, "at")
        num = sexpr.find(p, "number")
        if at and num:
            r[str(num[1])] = (float(at[1]), float(at[2]))
    return r


# ---------------------------------------------------------------------------
# Esquematico

class Hoja:
    def __init__(self, propia):
        self.propia = propia
        self.lib_symbols = {}
        self.items = []
        self.simbolos = {}      # ref -> (lib_id, x, y, ang, espejo)
        self.n_pwr = 0

    def lib(self, lib_id):
        if lib_id not in self.lib_symbols:
            s = cargar_simbolo(lib_id, self.propia)
            copia = sexpr.parse(sexpr.dump(s))
            copia[1] = Q(lib_id)
            self.lib_symbols[lib_id] = copia
        return self.lib_symbols[lib_id]

    def pin_xy(self, ref, num):
        lib_id, x, y, ang, espejo = self.simbolos[ref]
        px, py = pines_de(self.lib(lib_id))[num]
        if espejo:
            px = -px
        a = math.radians(ang)
        rx = px * math.cos(a) - py * math.sin(a)
        ry = px * math.sin(a) + py * math.cos(a)
        return round(x + rx, 3), round(y - ry, 3)

    def simbolo(self, lib_id, ref, valor, x, y, ang=0, espejo=False, huella="",
                campos=None, ref_at=None, val_at=None, en_bom=True, just=None):
        s = self.lib(lib_id)
        self.simbolos[ref] = (lib_id, x, y, ang, espejo)
        props_lib = {str(p[1]): p for p in sexpr.find_all(s, "property")}
        potencia = ref.startswith("#")
        r = ["symbol", ["lib_id", Q(lib_id)], ["at", x, y, ang]]
        if espejo:
            r.append(["mirror", "y"])
        r += [["unit", 1], ["exclude_from_sim", "no"],
              ["in_bom", "yes" if en_bom and not potencia else "no"],
              ["on_board", "no" if potencia else "yes"], ["dnp", "no"],
              ["uuid", uid("sym", ref)]]

        def p(nombre, texto, pos, oculta=False):
            # Referencia y valor siempre horizontales, para que se lean.
            ef = fuente()
            if just and nombre in ("Reference", "Value"):
                ef.append(["justify", just])
            # KiCad suma la rotacion del simbolo al angulo del campo: en los
            # simbolos girados 90/270 se compensa para que queden horizontales.
            q = ["property", Q(nombre), Q(texto),
                 ["at", pos[0], pos[1], 90 if ang in (90, 270) else 0], ef]
            if oculta:
                q.insert(4, ["hide", "yes"])
            r.append(q)

        p("Reference", ref, ref_at or (x, y - 5.08), oculta=potencia)
        p("Value", valor, val_at or (x, y + 5.08))
        p("Footprint", huella, (x, y), oculta=True)
        dat = props_lib.get("Datasheet")
        p("Datasheet", str(dat[2]) if dat is not None else "~", (x, y), oculta=True)
        desc = props_lib.get("Description")
        p("Description", str(desc[2]) if desc is not None else "", (x, y), oculta=True)
        for k, v in (campos or {}).items():
            p(k, v, (x, y), oculta=True)
        for num in pines_de(s):
            r.append(["pin", Q(num), ["uuid", uid("pin", ref, num)]])
        r.append(["instances", ["project", Q(PROYECTO),
                                ["path", Q("/" + RAIZ), ["reference", Q(ref)], ["unit", 1]]]])
        self.items.append(r)

    def potencia(self, nombre, x, y, ang=0):
        self.n_pwr += 1
        pref = "#FLG" if nombre == "PWR_FLAG" else "#PWR"
        ref = f"{pref}{self.n_pwr:02d}"
        dy = -3.81 if nombre == "PWR_FLAG" else 3.81
        self.simbolo(f"power:{nombre}", ref, nombre, x, y, ang,
                     val_at=(x, y + dy) if ang == 0 else (x + 3.81, y))

    def cable(self, *pts):
        for (a, b) in zip(pts, pts[1:]):
            self.items.append(["wire", ["pts", ["xy", a[0], a[1]], ["xy", b[0], b[1]]],
                               ["stroke", ["width", 0], ["type", "default"]],
                               ["uuid", uid("wire", a, b)]])

    def etiqueta(self, nombre, x, y, ang=0):
        just = "right" if ang in (180, 270) else "left"
        self.items.append(["label", Q(nombre), ["at", x, y, ang],
                           ["effects", ["font", ["size", 1.27, 1.27]], ["justify", just, "bottom"]],
                           ["uuid", uid("label", nombre, x, y)]])

    def union(self, x, y):
        self.items.append(["junction", ["at", x, y], ["diameter", 0], ["color", 0, 0, 0, 0],
                           ["uuid", uid("junction", x, y)]])

    def nc(self, x, y):
        self.items.append(["no_connect", ["at", x, y], ["uuid", uid("nc", x, y)]])

    def texto(self, t, x, y, tam=1.27):
        self.items.append(["text", Q(t), ["exclude_from_sim", "no"], ["at", x, y, 0],
                           ["effects", ["font", ["size", tam, tam]], ["justify", "left", "bottom"]],
                           ["uuid", uid("text", t)]])

    def escribir(self, ruta):
        tb = ["title_block",
              ["title", Q("MSX-USB-Mouse: placa base para la RP2350-USB-A")],
              ["date", Q("2026-12-19")], ["rev", Q("1.0")],
              ["comment", 1, Q("DE-9 hembra en angulo, montado en la cara inferior")],
              ["comment", 2, Q("Pines segun firmware/src/pines.h y docs/placa-rp2350-usb-a.md")]]
        hoja = ["kicad_sch", ["version", 20260306], ["generator", Q("eeschema")],
                ["generator_version", Q("10.0")], ["uuid", RAIZ], ["paper", Q("A4")], tb,
                ["lib_symbols"] + list(self.lib_symbols.values())]
        hoja += self.items
        hoja.append(["sheet_instances", ["path", Q("/"), ["page", Q("1")]]])
        hoja.append(["embedded_fonts", "no"])
        with open(ruta, "w") as f:
            f.write(sexpr.dump(hoja) + "\n")


def armar(propia):
    h = Hoja(propia)

    # --- J1: puerto de joystick del MSX (espejado: pines a la derecha)
    h.simbolo("Connector:DE9_Socket_MountingHoles", "J1", "MSX joystick (DE-9 hembra)",
              63.5, 101.6, espejo=True,
              huella="Connector_Dsub:DSUB-9_Socket_Horizontal_P2.77x2.84mm_"
                     "EdgePinOffset7.70mm_Housed_MountingHolesOffset9.12mm",
              ref_at=(63.5, 83.82), val_at=(63.5, 86.36))
    senales = {"1": "D0", "2": "D1", "3": "D2", "4": "D3", "6": "BTN_L", "7": "BTN_R"}
    for num, red in senales.items():
        x, y = h.pin_xy("J1", num)
        h.cable((x, y), (x + 10.16, y))
        h.etiqueta(red, x + 10.16, y)

    # Pin 8 (strobe) -> R1 -> GPIO6
    x8, y8 = h.pin_xy("J1", "8")
    h.simbolo("Device:R", "R1", "1k", 91.44, y8, ang=90,
              huella="Resistor_SMD:R_0805_2012Metric",
              ref_at=(91.44, y8 - 1.905), val_at=(91.44, y8 + 2.54))
    r1a, r1b = h.pin_xy("R1", "1"), h.pin_xy("R1", "2")
    h.cable((x8, y8), r1a)
    h.etiqueta("STROBE_MSX", x8 + 5.08, y8)
    h.cable(r1b, (r1b[0] + 7.62, r1b[1]))
    h.etiqueta("STROBE", r1b[0] + 7.62, r1b[1])

    # Pin 5 (+5 V del MSX) -> D1 -> VSYS
    x5, y5 = h.pin_xy("J1", "5")
    h.simbolo("Device:D_Schottky", "D1", "B5819W", 91.44, y5, ang=180,
              huella="Diode_SMD:D_SOD-123",
              ref_at=(91.44, y5 - 2.54), val_at=(91.44, y5 + 3.81))
    da, dk = h.pin_xy("D1", "2"), h.pin_xy("D1", "1")
    h.cable((x5, y5), da)
    h.etiqueta("+5V_MSX", x5 + 7.62, y5)
    h.cable(dk, (dk[0] + 7.62, dk[1]))
    h.etiqueta("VSYS", dk[0] + 7.62, dk[1])

    # Pin 9 y blindaje a GND
    x9, y9 = h.pin_xy("J1", "9")
    h.cable((x9, y9), (x9 + 5.08, y9))
    h.potencia("GND", x9 + 5.08, y9, ang=90)
    xs, ys = h.pin_xy("J1", "SH")
    h.cable((xs, ys), (xs, ys + 2.54))
    h.potencia("GND", xs, ys + 2.54)

    # --- JP1: modo (reservado), GPIO7 a GND
    h.simbolo("Jumper:SolderJumper_2_Open", "JP1", "MODO", 91.44, 129.54,
              huella="Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm",
              ref_at=(91.44, 126.365), val_at=(91.44, 132.08), en_bom=False)
    ja, jb = h.pin_xy("JP1", "1"), h.pin_xy("JP1", "2")
    h.cable((ja[0] - 5.08, ja[1]), ja)
    h.etiqueta("MODE", ja[0] - 5.08, ja[1], 180)
    h.cable(jb, (jb[0] + 5.08, jb[1]))
    h.potencia("GND", jb[0] + 5.08, jb[1])

    # --- U1: modulo
    h.simbolo(f"{LIB_PROPIA}:RP2350-USB-A", "U1", "RP2350-USB-A", 190.5, 101.6,
              huella=f"{LIB_PROPIA}:Waveshare_RP2350-USB-A",
              ref_at=(196.85, 77.47), val_at=(193.04, 130.81), just="left")
    gp = {"1": "D0", "2": "D1", "3": "D2", "4": "D3", "5": "BTN_L", "6": "BTN_R",
          "7": "STROBE", "8": "MODE"}
    for num, red in gp.items():
        x, y = h.pin_xy("U1", num)
        h.cable((x, y), (x - 10.16, y))
        h.etiqueta(red, x - 10.16, y, 180)
    for num in ("9", "10", "11", "12", "13", "14", "15", "16"):
        h.nc(*h.pin_xy("U1", num))
    xv, yv = h.pin_xy("U1", "18")
    h.cable((xv, yv), (xv, yv - 5.08))
    h.etiqueta("VSYS", xv, yv - 5.08, 90)
    xg, yg = h.pin_xy("U1", "17")
    h.potencia("GND", xg, yg)

    # --- Desacople de VSYS
    h.simbolo("Device:C", "C1", "10u", 134.62, 91.44,
              huella="Capacitor_SMD:C_0805_2012Metric",
              ref_at=(137.16, 90.17), val_at=(137.16, 92.71), just="left")
    h.simbolo("Device:C", "C2", "100n", 147.32, 91.44,
              huella="Capacitor_SMD:C_0805_2012Metric",
              ref_at=(149.86, 90.17), val_at=(149.86, 92.71), just="left")
    c1, c2 = h.pin_xy("C1", "1"), h.pin_xy("C2", "1")
    riel = c1[1] - 3.81
    h.etiqueta("VSYS", 124.46, riel, 180)
    h.cable((124.46, riel), (129.54, riel), (c1[0], riel), (c2[0], riel), c2)
    h.cable((c1[0], riel), c1)
    h.union(c1[0], riel)
    h.potencia("PWR_FLAG", 129.54, riel)
    h.union(129.54, riel)
    g1, g2 = h.pin_xy("C1", "2"), h.pin_xy("C2", "2")
    h.potencia("GND", g1[0], g1[1])
    h.potencia("GND", g2[0], g2[1])
    h.cable(g2, (g2[0] + 12.7, g2[1]))
    h.potencia("PWR_FLAG", g2[0] + 12.7, g2[1])

    # --- Notas
    h.texto("Puerto de joystick del MSX\nDE-9 hembra en angulo, cara inferior", 45.72, 76.2)
    h.texto("1k en serie: protege el pin 8\nsi la placa esta sin alimentar", 99.06, 107.95, 1.0)
    h.texto("Schottky: el +5V del MSX no se une\ncon el VBUS del USB-C (VSYS)", 83.82, 120.65, 1.0)
    h.texto("Reservado (modo mouse/joystick).\nEl firmware 0.3 no usa GPIO7.", 83.82, 137.16, 1.0)
    h.texto("Montar el modulo sobre dos tiras\nmacho 1x9 de 2,54 mm (deja lugar\n"
            "para el enchufe del USB-C)", 200.66, 137.16, 1.0)
    h.texto("VSYS = VBUS del USB-C = VBUS del USB-A\n(el mouse toma los 5 V de VSYS)", 124.46, 76.2, 1.0)
    return h


def escribir_tablas():
    with open("sym-lib-table", "w") as f:
        f.write('(sym_lib_table\n\t(version 7)\n'
                f'\t(lib (name "{LIB_PROPIA}") (type "KiCad") '
                f'(uri "${{KIPRJMOD}}/lib/{LIB_PROPIA}.kicad_sym") (options "") '
                '(descr "MSX-USB-Mouse"))\n)\n')
    with open("fp-lib-table", "w") as f:
        f.write('(fp_lib_table\n\t(version 7)\n'
                f'\t(lib (name "{LIB_PROPIA}") (type "KiCad") '
                f'(uri "${{KIPRJMOD}}/lib/{LIB_PROPIA}.pretty") (options "") '
                '(descr "MSX-USB-Mouse"))\n)\n')


if __name__ == "__main__":
    propia = escribir_lib()
    escribir_tablas()
    h = armar(propia)
    h.escribir(PROYECTO + ".kicad_sch")
    print("ok:", PROYECTO + ".kicad_sch", len(h.items), "elementos")
