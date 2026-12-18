#!/bin/zsh
set -eu
cd -- "${0:A:h}"

if [[ ! -x venv/bin/python ]]; then
    print -u2 "Falta el entorno de Python. Sigue la preparación de macOS en README.md."
    exit 1
fi

exec venv/bin/python main.py
