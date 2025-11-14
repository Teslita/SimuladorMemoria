#!/bin/bash
echo "Construyendo para Linux..."
echo ""
python3 build.py
python3 package.py
echo ""
echo "¡Completado! Revisa el archivo .zip generado."
read -p "Presiona Enter para continuar..."
