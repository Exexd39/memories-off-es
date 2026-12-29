#!/bin/sh
# Abre el editor de Memories Off en el navegador.
exec python3 "$(dirname "$0")/editor.py" "$@"
