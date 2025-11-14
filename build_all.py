#!/usr/bin/env python3
"""
Guía para construir ejecutables en Windows, Linux y Mac
"""

import os
import platform
import shutil
from datetime import datetime

def show_instructions():
    """Mostrar instrucciones para cada plataforma"""
    
    print("🚀 CONSTRUCTOR MULTIPLATAFORMA")
    print("=" * 70)
    print("Este script te guiará para crear ejecutables para Windows, Linux y Mac")
    print("=" * 70)
    
    current_os = platform.system()
    print(f"🔧 Actualmente estás en: {current_os}")
    print()
    
    # Instrucciones para Windows
    print("📦 PARA WINDOWS:")
    print("-" * 40)
    print("1. Ejecuta en una máquina Windows:")
    print("   python build.py")
    print("   python package.py")
    print("2. Archivo resultante: SimuladorMemoria_Windows_*.zip")
    print("3. El ejecutable será: SimuladorMemoria.exe")
    print()
    
    # Instrucciones para Linux
    print("🐧 PARA LINUX:")
    print("-" * 40)
    print("1. Ejecuta en una máquina Linux:")
    print("   python3 build.py")
    print("   python3 package.py")
    print("2. Archivo resultante: SimuladorMemoria_Linux_*.zip")
    print("3. El ejecutable será: SimuladorMemoria")
    print("4. Dar permisos: chmod +x SimuladorMemoria")
    print()
    
    # Instrucciones para Mac
    print("🍎 PARA MAC:")
    print("-" * 40)
    print("1. Ejecuta en una máquina Mac:")
    print("   python3 build.py")
    print("   python3 package.py")
    print("2. Archivo resultante: SimuladorMemoria_Darwin_*.zip")
    print("3. El ejecutable será: SimuladorMemoria")
    print("4. Dar permisos: chmod +x SimuladorMemoria")
    print()
    
    # Instrucciones específicas para el SO actual
    print(f"🎯 INSTRUCCIONES PARA {current_os.upper()} (tu sistema actual):")
    print("-" * 50)
    
    if current_os == "Windows":
        print("1. Abre CMD o PowerShell como administrador")
        print("2. Navega a la carpeta del proyecto")
        print("3. Ejecuta: python build.py")
        print("4. Luego: python package.py")
        print("5. ¡Listo! Tendrás el ZIP para Windows")
        
    else:  # Linux o Mac
        print("1. Abre terminal")
        print("2. Navega a la carpeta del proyecto")
        print("3. Ejecuta: python3 build.py")
        print("4. Luego: python3 package.py")
        print("5. ¡Listo! Tendrás el ZIP para tu sistema")
    
    print()
    print("📋 RESUMEN DE ARCHIVOS A DISTRIBUIR:")
    print("  ✅ SimuladorMemoria_Windows_*.zip  (para Windows)")
    print("  ✅ SimuladorMemoria_Linux_*.zip    (para Linux)")
    print("  ✅ SimuladorMemoria_Darwin_*.zip   (para Mac)")
    print()
    print("💡 CONSEJO: Usa máquinas virtuales si no tienes acceso a todos los sistemas")

def create_build_scripts():
    """Crear scripts específicos para cada SO"""
    
    # Script para Windows
    with open("build_windows.bat", "w", encoding="utf-8") as f:
        f.write("""@echo off
chcp 65001 > nul
echo Construyendo para Windows...
echo.
python build.py
python package.py
echo.
echo ¡Completado! Revisa el archivo .zip generado.
pause
""")
    
    # Script para Linux
    with open("build_linux.sh", "w", encoding="utf-8") as f:
        f.write("""#!/bin/bash
echo "Construyendo para Linux..."
echo ""
python3 build.py
python3 package.py
echo ""
echo "¡Completado! Revisa el archivo .zip generado."
read -p "Presiona Enter para continuar..."
""")
    
    # Script para Mac
    with open("build_mac.sh", "w", encoding="utf-8") as f:
        f.write("""#!/bin/bash
echo "Construyendo para Mac..."
echo ""
python3 build.py
python3 package.py
echo ""
echo "¡Completado! Revisa el archivo .zip generado."
read -p "Presiona Enter para continuar..."
""")
    
    # Hacer ejecutables los scripts de Unix
    if platform.system() != "Windows":
        os.chmod("build_linux.sh", 0o755)
        os.chmod("build_mac.sh", 0o755)
    
    print("✓ Scripts de construcción creados:")
    print("  - build_windows.bat")
    print("  - build_linux.sh") 
    print("  - build_mac.sh")

def main():
    show_instructions()
    create_build_scripts()
    
    print("\n" + "=" * 70)
    print("🎉 ¡PREPARACIÓN COMPLETADA!")
    print("=" * 70)
    print("\nAhora necesitas:")
    print("1. Windows: Ejecutar 'build_windows.bat' en una máquina Windows")
    print("2. Linux: Ejecutar './build_linux.sh' en una máquina Linux") 
    print("3. Mac: Ejecutar './build_mac.sh' en una máquina Mac")
    print("\n💡 Alternativa: Usa VirtualBox con diferentes SO")
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()