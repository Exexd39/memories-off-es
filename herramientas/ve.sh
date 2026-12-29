#!/bin/sh
# ve.sh órdenes... : maneja PPSSPP y junta las capturas (@ = captura) en trabajo/img/m.png
cd "$(dirname "$0")/.."; PY=~/.local/share/venvs/psp/bin/python; n=0; a=""; f=""
rm -f trabajo/img/z*.png
for x in "$@"; do if [ "$x" = @ ]; then n=$((n+1)); z=trabajo/img/z$(printf %02d $n).png; a="$a shot:$z"; f="$f $z"; else a="$a $x"; fi; done
$PY herramientas/pp.py $a; [ -n "$f" ] && $PY herramientas/mont.py trabajo/img/m.png $f
