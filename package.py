#!/usr/bin/env python3
"""
Script para crear paquetes de distribución
"""

import os
import platform
import zipfile
from datetime import datetime

def create_readme():
    """Crear archivo LEEME.txt"""
    system = platform.system()
    executable_name = "SimuladorMemoria.exe" if system == "Windows" else "SimuladorMemoria"
    
    # Determinar sistema para el README
    sistema = "Windows" if system == "Windows" else "Linux" if system == "Linux" else "Mac"
    
    content = f"""SIMULADOR DE GESTIÓN DE MEMORIA - {sistema.upper()}
================================{''.join(['=' for _ in sistema])}

¡No requiere instalación! Ejecuta directamente.

ARCHIVOS INCLUIDOS:
-------------------
- {executable_name} (ejecutable principal para {sistema})
- Carpeta 'ejemplos/' con archivos de prueba

INSTRUCCIONES {sistema.upper()}:
-------------
{"WINDOWS:" if system == "Windows" else "LINUX/MAC:"}
{"  1. Doble clic en 'SimuladorMemoria.exe'" if system == "Windows" else "  1. Abrir terminal en esta carpeta"}
{"  2. O doble clic en 'Ejecutar.bat'" if system == "Windows" else "  2. Ejecutar: ./SimuladorMemoria"}
{"  3. ¡Listo!" if system == "Windows" else "  3. Si da error: chmod +x SimuladorMemoria"}

USO:
----
1. El programa pedirá un archivo JSON de procesos
2. Usa los ejemplos de la carpeta 'ejemplos/'
3. Se generará un log con los resultados

EJEMPLO JSON:
-------------
[
  {{
    "nombre": "P1",
    "tiempo_arribo": 0,
    "duracion": 10,
    "memoria_requerida": 100
  }}
]

Estrategias: first-fit, best-fit, worst-fit, next-fit

¡Disfruta del simulador!
"""
    
    with open("LEEME.txt", "w", encoding="utf-8") as f:
        f.write(content)
    print("✓ Creado LEEME.txt")

def create_package():
    """Crear paquete ZIP para distribución"""
    system = platform.system()
    arch = platform.architecture()[0]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Nombre más descriptivo
    os_name = "Windows" if system == "Windows" else "Linux" if system == "Linux" else "Mac"
    package_name = f"SimuladorMemoria_{os_name}_{timestamp}"
    
    # Archivos a incluir
    files_to_include = ["LEEME.txt"]
    
    # Agregar ejecutable según el SO
    executable_name = "SimuladorMemoria.exe" if system == "Windows" else "SimuladorMemoria"
    if os.path.exists(executable_name):
        files_to_include.append(executable_name)
    
    # Agregar .bat si es Windows
    if system == "Windows" and os.path.exists("Ejecutar.bat"):
        files_to_include.append("Ejecutar.bat")
    
    # Crear ZIP
    zip_filename = f"{package_name}.zip"
    with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as zipf:
        # Agregar archivos principales
        for file in files_to_include:
            if os.path.exists(file):
                zipf.write(file, f"{package_name}/{file}")
                print(f"✓ Añadido: {file}")
        
        # Agregar carpeta ejemplos completa
        if os.path.exists("ejemplos"):
            for root, dirs, files in os.walk("ejemplos"):
                for file in files:
                    full_path = os.path.join(root, file)
                    arcname = os.path.join(package_name, full_path)
                    zipf.write(full_path, arcname)
                    print(f"✓ Añadido: {full_path}")
    
    file_size = os.path.getsize(zip_filename) / 1024 / 1024
    print(f"\n📦 Paquete creado: {zip_filename}")
    print(f"📁 Tamaño: {file_size:.2f} MB")
    
    return zip_filename

def main():
    print("=" * 50)
    print("CREADOR DE PAQUETE - SIMULADOR DE MEMORIA")
    print("=" * 50)
    
    # Verificar sistema
    system = platform.system()
    os_name = "Windows" if system == "Windows" else "Linux" if system == "Linux" else "Mac"
    print(f"Sistema: {os_name}")
    
    # Crear archivo LEEME
    create_readme()
    
    # Verificar que existe el ejecutable
    executable_name = "SimuladorMemoria.exe" if system == "Windows" else "SimuladorMemoria"
    if not os.path.exists(executable_name):
        print(f"❌ Error: No se encuentra {executable_name}")
        print("   Ejecuta primero: python build.py")
        input("Presiona Enter para salir...")
        return
    
    # Crear paquete
    print("\nCreando paquete de distribución...")
    zip_file = create_package()
    
    print("\n" + "=" * 50)
    print("✅ PAQUETE LISTO PARA DISTRIBUCIÓN!")
    print("=" * 50)
    print(f"📦 Archivo: {zip_file}")
    print(f"💾 Tamaño: {os.path.getsize(zip_file) / 1024 / 1024:.2f} MB")
    print(f"🎯 Sistema: {os_name}")
    print("\n⚠  Recuerda: Necesitas construir también en Linux y Mac")
    print("   para tener los 3 paquetes completos.")
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()