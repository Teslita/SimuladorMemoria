#!/usr/bin/env python3
"""
Script para construir ejecutables con PyInstaller - Compatible con Mac
"""

import os
import sys
import platform
import shutil
import subprocess

def main():
    print("=" * 60)
    print("CONSTRUCTOR DE EJECUTABLE - SIMULADOR DE MEMORIA")
    print("=" * 60)
    
    # Verificar sistema operativo
    system = platform.system()
    print(f"Sistema operativo: {system}")
    print(f"Directorio actual: {os.getcwd()}")
    
    # Verificar que el archivo principal existe
    src_path = "src/simulador_memoria.py"
    if not os.path.exists(src_path):
        print("❌ ERROR: No se encuentra src/simulador_memoria.py")
        print("Archivos en el directorio actual:")
        for item in os.listdir("."):
            print(f"  - {item}")
        if os.path.exists("src"):
            print("Archivos en src/:")
            for item in os.listdir("src"):
                print(f"  - {item}")
        input("Presiona Enter para salir...")
        sys.exit(1)
    
    # Verificar PyInstaller
    try:
        import PyInstaller
        print("✓ PyInstaller encontrado")
    except ImportError:
        print("Instalando PyInstaller...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("✓ PyInstaller instalado correctamente")
        except Exception as e:
            print(f"❌ Error instalando PyInstaller: {e}")
            input("Presiona Enter para salir...")
            sys.exit(1)
    
    # Construir ejecutable
    print("\nConstruyendo ejecutable...")
    
    # Comando base de PyInstaller - MÁS SIMPLE para Mac
    args = [
        "pyinstaller",
        "--onefile",
        "--console",
        "--name=SimuladorMemoria",
        "--clean",
        "--distpath=.",
    ]
    
    # En Mac, ser más cuidadoso con las rutas
    if system == "Darwin":  # Mac
        print("🔧 Modo Mac: usando configuración específica")
        # En Mac, a veces es mejor no usar --add-data inicialmente
        if os.path.exists("ejemplos"):
            args.append("--add-data=ejemplos:ejemplos")
            print("✓ Incluyendo carpeta 'ejemplos'")
    else:
        # Para Windows y Linux
        if os.path.exists("ejemplos"):
            if system == "Windows":
                args.append("--add-data=ejemplos;ejemplos")
            else:
                args.append("--add-data=ejemplos:ejemplos")
            print("✓ Incluyendo carpeta 'ejemplos'")
    
    # Archivo principal (usar ruta relativa)
    args.append(src_path)
    
    print(f"Comando: {' '.join(args)}")
    
    # Ejecutar PyInstaller
    try:
        print("Ejecutando PyInstaller... (esto puede tomar unos segundos)")
        
        # En Mac, ejecutar en el directorio actual
        result = subprocess.run(args, capture_output=True, text=True, timeout=180)
        
        if result.returncode == 0:
            print("✓ PyInstaller ejecutado correctamente")
        else:
            print("❌ Error en PyInstaller, intentando modo simple...")
            
            # Intentar comando MÁS simple sin --add-data
            args_simple = [
                "pyinstaller",
                "--onefile",
                "--console", 
                "--name=SimuladorMemoria",
                "--clean",
                "--distpath=.",
                src_path
            ]
            
            print(f"Comando simple: {' '.join(args_simple)}")
            result_simple = subprocess.run(args_simple, capture_output=True, text=True, timeout=180)
            
            if result_simple.returncode == 0:
                print("✓ Ejecutable creado en modo simple")
            else:
                print("❌ Error también en modo simple")
                if result_simple.stderr:
                    print("ERROR:", result_simple.stderr)
                input("Presiona Enter para salir...")
                sys.exit(1)
                
    except subprocess.TimeoutExpired:
        print("❌ PyInstaller tardó demasiado tiempo")
        input("Presiona Enter para salir...")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error ejecutando PyInstaller: {e}")
        input("Presiona Enter para salir...")
        sys.exit(1)
    
    # Verificar que se creó el ejecutable
    executable_name = "SimuladorMemoria.exe" if system == "Windows" else "SimuladorMemoria"
    
    if os.path.exists(executable_name):
        size = os.path.getsize(executable_name) / 1024 / 1024
        print(f"\n✅ EJECUTABLE CREADO EXITOSAMENTE!")
        print(f"📁 Archivo: {executable_name}")
        print(f"📏 Tamaño: {size:.1f} MB")
        print(f"📍 Ubicación: {os.path.abspath(executable_name)}")
        
        # En Mac/Linux, dar permisos de ejecución
        if system != "Windows":
            try:
                os.chmod(executable_name, 0o755)
                print("✓ Permisos de ejecución asignados")
            except:
                print("⚠ No se pudieron asignar permisos automáticamente")
                print("   Ejecuta manualmente: chmod +x SimuladorMemoria")
    else:
        print(f"\n❌ No se encontró {executable_name}")
        print("Archivos en el directorio actual:")
        for item in os.listdir("."):
            print(f"  - {item}")
        
        # Verificar carpeta dist/
        if os.path.exists("dist"):
            print("Archivos en dist/:")
            for item in os.listdir("dist"):
                print(f"  - {item}")
                if "SimuladorMemoria" in item:
                    print(f"💡 Posible ejecutable: dist/{item}")
        
        input("Presiona Enter para salir...")
        sys.exit(1)
    
    # Crear script de ejecución para Mac
    if system == "Darwin":
        with open("Ejecutar_Mac.command", "w", encoding="utf-8") as f:
            f.write("""#!/bin/bash
cd "$(dirname "$0")"
echo "========================================"
echo "   SIMULADOR DE MEMORIA - MAC"
echo "========================================"
echo ""
chmod +x SimuladorMemoria 2>/dev/null
./SimuladorMemoria
echo ""
read -p "Presiona Enter para continuar..."
""")
        os.chmod("Ejecutar_Mac.command", 0o755)
        print("✓ Creado archivo Ejecutar_Mac.command")
    
    # Limpiar archivos temporales
    print("\nLimpiando archivos temporales...")
    for temp_dir in ["build", "__pycache__", "dist"]:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            print(f"✓ Limpiado: {temp_dir}")
    
    if os.path.exists("SimuladorMemoria.spec"):
        os.remove("SimuladorMemoria.spec")
        print("✓ Limpiado: SimuladorMemoria.spec")
    
    print("\n" + "=" * 60)
    print("🎉 CONSTRUCCIÓN COMPLETADA!")
    print("=" * 60)
    
    print(f"\nPara ejecutar el programa:")
    if system == "Windows":
        print("  🖱️  Doble clic en 'SimuladorMemoria.exe'")
    elif system == "Darwin":
        print("  🖱️  Doble clic en 'Ejecutar_Mac.command'")
        print("  💻 O en terminal: ./SimuladorMemoria")
    else:
        print("  💻 Ejecutar: ./SimuladorMemoria")
    
    print(f"\nPara crear paquete de distribución:")
    print("  📦 Ejecutar: python3 package.py")
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()