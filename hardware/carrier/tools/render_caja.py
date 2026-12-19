# Copias de la placa con la caja agregada como modelos 3D, solo para los
# renders (kicad-cli pcb render). Correr con el python de KiCad desde
# hardware/carrier, despues de tools/caja.py:
#   flatpak run --command=python3 org.kicad.kicad tools/render_caja.py
#
# Escribe build/render-caja-{cerrada,transparente,explotada}.kicad_pcb. Los
# modelos de caja.py estan en las coordenadas del STEP de la placa, que son
# las de los modelos 3D de KiCad con la huella en (0, 0); z = 0 es la cara de
# arriba de la placa, por eso el -1,6.

import os
import pcbnew

AQUI = os.getcwd()
PLACA = os.path.join(AQUI, "msx-usb-mouse-carrier.kicad_pcb")
BUILD = os.path.join(AQUI, "build")

VARIANTES = {
    # nombre: (desplazamiento z del fondo, de la tapa, opacidad de la tapa)
    "cerrada": (0.0, 0.0, 1.0),
    "transparente": (0.0, 0.0, 0.28),
    "explotada": (-22.0, 24.0, 1.0),
}


def modelo(ruta, dz, opacidad):
    m = pcbnew.FP_3DMODEL()
    m.m_Filename = ruta
    m.m_Offset = pcbnew.VECTOR3D(0, 0, -1.6 + dz)
    m.m_Opacity = opacidad
    return m


for nombre, (dz_fondo, dz_tapa, opacidad) in VARIANTES.items():
    b = pcbnew.LoadBoard(PLACA)
    fp = pcbnew.FOOTPRINT(b)
    fp.SetReference("CAJA")
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetAttributes(pcbnew.FP_THROUGH_HOLE)
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    fp.Add3DModel(modelo(os.path.join(BUILD, "caja-fondo.wrl"), dz_fondo, 1.0))
    fp.Add3DModel(modelo(os.path.join(BUILD, "caja-tapa.wrl"), dz_tapa, opacidad))
    b.Add(fp)
    salida = os.path.join(BUILD, f"render-caja-{nombre}.kicad_pcb")
    pcbnew.SaveBoard(salida, b)
    # La copia vive en build/: los modelos del proyecto, con ruta absoluta
    # (Models() devuelve copias, asi que se cambia en el archivo).
    with open(salida) as f:
        texto = f.read()
    with open(salida, "w") as f:
        f.write(texto.replace("${KIPRJMOD}", AQUI))
    print("ok:", salida)
