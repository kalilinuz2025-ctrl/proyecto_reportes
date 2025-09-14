#!/bin/bash
# stop.sh - detiene gunicorn buscando procesos relacionados
PIDS=$(pgrep -f 'gunicorn' || true)
if [ -z "$PIDS" ]; then
  echo "No se encontraron procesos gunicorn."
  exit 0
fi
echo "Matando procesos: $PIDS"
kill $PIDS
sleep 1
echo "Verificando..."
pgrep -f 'gunicorn' && echo "Algunos procesos siguen vivos, forzando..." && pkill -9 -f 'gunicorn' || echo "Gunicorn detenido."
