@echo off
chcp 65001 > nul
echo Construyendo para Windows...
echo.
python build.py
python package.py
echo.
echo ¡Completado! Revisa el archivo .zip generado.
pause
