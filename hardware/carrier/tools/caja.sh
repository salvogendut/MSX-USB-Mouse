#!/usr/bin/env bash
# Regenera la caja imprimible y sus renders, desde hardware/carrier:
#   caja/*.stl, caja/*.step y renders/caja-*.png.
#
# Usa el STEP de la placa (fab/msx-usb-mouse-carrier.step, lo hace
# tools/fabricar.sh) para comprobar que la caja no choque con nada.
# Requiere FreeCAD (flatpak org.freecad.FreeCAD) y KiCad 10 (flatpak
# org.kicad.kicad) para los renders.
#
#   tools/caja.sh [--sin-renders]

set -euo pipefail
cd "$(dirname "$0")/.."
AQUI="$PWD"
KCLI=(flatpak run --command=kicad-cli org.kicad.kicad)
KPY=(flatpak run --command=python3 org.kicad.kicad)
FCMD=(flatpak run --command=FreeCADCmd org.freecad.FreeCAD)

renders=1
for a in "$@"; do
    case "$a" in
        --sin-renders) renders=0 ;;
        *) echo "opcion desconocida: $a" >&2; exit 2 ;;
    esac
done

[ -f fab/msx-usb-mouse-carrier.step ] || { echo "falta fab/msx-usb-mouse-carrier.step: correr tools/fabricar.sh" >&2; exit 1; }
mkdir -p build caja renders

echo "== caja (y comprobacion contra el STEP de la placa)"
salida=$("${FCMD[@]}" -c \
    "import os; os.chdir('$AQUI'); exec(open('tools/caja.py').read())" 2>&1 || true)
grep -a -E '^(ok|ERROR)' <<<"$salida" || true
grep -q -a '^ok: caja/' <<<"$salida" || { echo "fallo la caja" >&2; exit 1; }

if [ "$renders" = 1 ]; then
    echo "== renders de la caja"
    "${KPY[@]}" tools/render_caja.py 2>/dev/null | grep '^ok' >/dev/null \
        || { echo "fallaron las placas para los renders de la caja" >&2; exit 1; }
    # Sin --floor (KiCad pone el piso respecto de la placa y corta la caja) y
    # sin las luces laterales: con la caja, sus sombras rasantes dejan
    # manchas en las caras planas.
    ARRIBA=(--light-side 0 --light-bottom 0 --light-camera 0.8)
    ABAJO=(--light-side 0 --light-top 0 --light-camera 0.8)
    r() {   # nombre, variante (cerrada, transparente, explotada), opciones
        local n=$1 v=$2; shift 2
        "${KCLI[@]}" pcb render --quality high --background opaque -w 1600 -h 1200 \
            "$@" -o "$AQUI/renders/$n.png" "build/render-caja-$v.kicad_pcb" >/dev/null
    }
    r caja-cerrada cerrada --side top --rotate "-55,0,145" --perspective --zoom 0.75 "${ARRIBA[@]}"
    r caja-usb-a cerrada --side top --rotate "-55,0,-35" --perspective --zoom 0.75 "${ARRIBA[@]}"
    r caja-abajo cerrada --side bottom --rotate "-50,0,-35" --perspective --zoom 0.75 "${ABAJO[@]}"
    r caja-frente cerrada --side back --zoom 1.1 "${ARRIBA[@]}"
    r caja-transparente transparente --side top --rotate "-55,0,145" --perspective --zoom 0.75 "${ARRIBA[@]}"
    r caja-explotada explotada --side top --rotate "-60,0,145" --perspective --zoom 0.55 "${ARRIBA[@]}"
fi

echo "listo: caja/ y renders/caja-*.png"
