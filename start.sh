#!/bin/bash
# start.sh - inicia gunicorn dentro del venv desde la raíz del proyecto
cd "$(dirname "$0")"
if [ -f venv/bin/activate ]; then
  source venv/bin/activate
else
  echo "No se encontró venv. Crea y activa el entorno virtual primero."
  exit 1
fi
exec gunicorn -w 2 -b 0.0.0.0:5000 backend.app:app
