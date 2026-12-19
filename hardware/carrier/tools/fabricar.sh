#!/usr/bin/env bash
# Regenera todo lo de la placa base, desde hardware/carrier:
#   modelo 3D del modulo, huella, esquematico, placa, ERC/DRC, gerbers,
#   taladros, BOM, posiciones, PDF del esquematico, STEP, caja y renders.
#
# Requiere KiCad 10 (flatpak org.kicad.kicad) y FreeCAD (flatpak
# org.freecad.FreeCAD, para el modelo 3D del modulo y la caja; con
# --sin-modelo se usa el modelo que ya esta en lib/3d, y con --sin-caja no se
# rehace la caja; la caja sola se rehace con tools/caja.sh).
#
#   tools/fabricar.sh [--sin-modelo] [--sin-caja] [--sin-renders]

set -euo pipefail
cd "$(dirname "$0")/.."
AQUI="$PWD"
P=msx-usb-mouse-carrier
KCLI=(flatpak run --command=kicad-cli org.kicad.kicad)
KPY=(flatpak run --command=python3 org.kicad.kicad)

modelo=1; caja=1; renders=1
for a in "$@"; do
    case "$a" in
        --sin-modelo) modelo=0 ;;
        --sin-caja) caja=0 ;;
        --sin-renders) renders=0 ;;
        *) echo "opcion desconocida: $a" >&2; exit 2 ;;
    esac
done

mkdir -p build fab/gerbers renders
FCMD=(flatpak run --command=FreeCADCmd org.freecad.FreeCAD)

if [ "$modelo" = 1 ]; then
    echo "== modelo 3D del modulo"
    "${FCMD[@]}" -c \
        "import os; os.chdir('$AQUI'); exec(open('tools/modelo_rp2350_usb_a.py').read())" \
        2>&1 | grep '^ok' || { echo "fallo el modelo 3D" >&2; exit 1; }
fi

echo "== huella, simbolo y esquematico"
python3 tools/huella_rp2350_usb_a.py
python3 tools/esquematico.py

echo "== ERC"
"${KCLI[@]}" sch erc --severity-all --exit-code-violations -o "$AQUI/build/erc.rpt" $P.kicad_sch

echo "== placa"
"${KCLI[@]}" sch export netlist -o "$AQUI/build/carrier.net" $P.kicad_sch >/dev/null
"${KPY[@]}" tools/placa.py

echo "== DRC"
"${KCLI[@]}" pcb drc --schematic-parity --severity-all --exit-code-violations \
    -o "$AQUI/build/drc.rpt" $P.kicad_pcb

echo "== gerbers y taladros"
rm -f fab/gerbers/*
"${KCLI[@]}" pcb export gerbers -o "$AQUI/fab/gerbers/" \
    --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts \
    --subtract-soldermask $P.kicad_pcb >/dev/null
"${KCLI[@]}" pcb export drill -o "$AQUI/fab/gerbers/" --excellon-separate-th \
    --generate-map --map-format gerberx2 $P.kicad_pcb >/dev/null
rm -f fab/$P-gerbers.zip
(cd fab/gerbers && zip -q -X "../$P-gerbers.zip" ./* -x "*drl_map*")

echo "== BOM, posiciones, PDF y STEP"
"${KCLI[@]}" sch export bom -o "$AQUI/fab/$P-bom.csv" \
    --fields 'Reference,Value,Footprint,${QUANTITY},${DNP}' \
    --labels 'Referencia,Valor,Huella,Cantidad,No montar' \
    --group-by Value,Footprint --ref-range-delimiter '' --exclude-dnp $P.kicad_sch >/dev/null
"${KCLI[@]}" pcb export pos -o "$AQUI/fab/$P-pos.csv" --side both --format csv \
    --units mm --exclude-dnp $P.kicad_pcb >/dev/null
"${KCLI[@]}" sch export pdf -o "$AQUI/fab/$P-esquematico.pdf" $P.kicad_sch >/dev/null
"${KCLI[@]}" pcb export step -o "$AQUI/fab/$P.step" --subst-models --force \
    --no-dnp $P.kicad_pcb >/dev/null

if [ "$renders" = 1 ]; then
    echo "== renders"
    r() {   # nombre, y el resto de opciones de kicad-cli pcb render
        local n=$1; shift
        "${KCLI[@]}" pcb render --quality high --background opaque -w 1600 -h 1200 \
            "$@" -o "$AQUI/renders/$n.png" $P.kicad_pcb >/dev/null
    }
    r arriba --side top
    r abajo --side bottom
    r iso-arriba --side top --rotate "-50,0,-35" --perspective --floor
    r iso-abajo --side bottom --rotate "-45,0,-35" --perspective --floor --zoom 0.85
    r cara-db9 --side back --zoom 1.6
    r lado-usb-a --side front --zoom 1.6
fi

if [ "$caja" = 1 ]; then
    if [ "$renders" = 1 ]; then tools/caja.sh; else tools/caja.sh --sin-renders; fi
fi

echo "listo: fab/, caja/ y renders/"
