#!/usr/bin/env bash
# Script de build para Render. Se ejecuta antes de cada despliegue.
set -o errexit

# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Recopilar archivos estaticos (CSS/JS) en STATIC_ROOT
python manage.py collectstatic --no-input

# 3. Aplicar migraciones de la base de datos
python manage.py migrate
