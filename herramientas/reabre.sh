#!/bin/sh
# cierra el PPSSPP de pruebas y abre la ISO nueva hasta el menú del título
cd "$(dirname "$0")/.."; flatpak kill org.ppsspp.PPSSPP 2>/dev/null; sleep .7; herramientas/abrir_ppsspp.sh "$1" >/dev/null
exec ~/.local/share/venvs/psp/bin/python -W ignore herramientas/llega.py
