import json
import sys
import os
from datetime import datetime

# Función auxiliar para manejar rutas multiplataforma
def get_base_dir():
    """Obtener el directorio base correcto según el sistema"""
    if getattr(sys, 'frozen', False):
        # Estamos en un ejecutable
        return getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
    else:
        # Estamos en código fuente
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Proceso:
    def __init__(self, nombre, tiempo_arribo, duracion, memoria_requerida):
        self.nombre = nombre
        self.arribo = int(tiempo_arribo)
        self.duracion = int(duracion)
        self.memoria = int(memoria_requerida)
        self.tiempo_inicio = None
        self.tiempo_fin = None
        self.particion_asignada = None
        self.estado = "Pendiente"
        self.tiempo_restante_asignacion = 0
        self.tiempo_restante_carga = 0

class Particion:
    _id_counter = 1
    
    def __init__(self, inicio, tamaño, estado="Libre", proceso=None):
        self.id = Particion._id_counter
        Particion._id_counter += 1
        self.inicio = inicio
        self.tamaño = tamaño
        self.estado = estado
        self.proceso = proceso
    
    def __str__(self):
        proceso_nombre = self.proceso.nombre if self.proceso else "N/A"
        return f"Particion {self.id}: Inicio={self.inicio}, Tamaño={self.tamaño}, Estado={self.estado}, Proceso={proceso_nombre}"

class SimuladorMemoria:
    def __init__(self):
        self.procesos = []
        self.particiones = []
        self.eventos = []
        self.tiempo_actual = 0
        self.memoria_total = 0
        self.tiempo_seleccion = 0
        self.tiempo_carga = 0
        self.tiempo_liberacion = 0
        self.estrategia = ""
        self.memoria_bloqueada = False
        self.proceso_actual_operacion = None
        self.tipo_operacion_actual = None
        self.tiempo_fin_operacion = 0
        self.procesos_esperando = []
        # NUEVO: Cola para liberaciones pendientes
        self.liberaciones_pendientes = []
        # NUEVO: Métricas de fragmentación
        self.fragmentacion_acumulada = 0
        self.tiempos_con_espera = 0
        
    def leer_archivo_json(self, archivo): 
        # Determinar el directorio base
        if getattr(sys, 'frozen', False):
            # Estamos en un ejecutable - usar sys._MEIPASS para recursos
            base_dir = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
        else:
            # Estamos ejecutando desde código fuente
            base_dir = os.path.dirname(os.path.abspath(__file__))
            base_dir = os.path.dirname(base_dir)  # Subir un nivel a la carpeta principal
        
        print(f"🔍 Buscando archivo: {archivo}")
        print(f"📁 Directorio base: {base_dir}")
        
        # Lista de ubicaciones donde buscar el archivo
        posibles_rutas = [
            archivo,  # Ruta directa
            os.path.join(base_dir, archivo),  # En directorio base
            os.path.join(base_dir, "ejemplos", archivo),  # En ejemplos del directorio base
            os.path.join("ejemplos", archivo),  # En ejemplos relativo
            os.path.join(os.getcwd(), archivo),  # En directorio actual de trabajo
            os.path.join(os.getcwd(), "ejemplos", archivo),  # En ejemplos del directorio actual
            # Rutas absolutas comunes en Mac
            os.path.expanduser(f"~/Desktop/{archivo}"),
            os.path.expanduser(f"~/Downloads/{archivo}"),
            os.path.expanduser(f"~/Documents/{archivo}"),
        ]
        
        # Si el archivo no tiene extensión, agregar .json
        if not archivo.lower().endswith('.json'):
            posibles_rutas.extend([
                archivo + '.json',
                os.path.join(base_dir, archivo + '.json'),
                os.path.join(base_dir, "ejemplos", archivo + '.json'),
                os.path.join("ejemplos", archivo + '.json'),
            ])
        
        # Debug: mostrar rutas que se van a verificar (solo las primeras para no saturar)
        print("📍 Verificando rutas...")
        archivo_encontrado = None
        for i, ruta in enumerate(posibles_rutas[:8], 1):  # Mostrar solo primeras 8
            if os.path.exists(ruta):
                archivo_encontrado = ruta
                print(f"   {i}. ✓ ENCONTRADO: {ruta}")
                break
            else:
                print(f"   {i}. ✗ {ruta}")
        
        # Si no encontramos en las primeras, buscar en el resto sin mostrar
        if archivo_encontrado is None:
            for ruta in posibles_rutas[8:]:
                if os.path.exists(ruta):
                    archivo_encontrado = ruta
                    print(f"   ... ✓ ENCONTRADO: {ruta}")
                    break
        
        if archivo_encontrado is None:
            print(f"❌ Error: No se pudo encontrar el archivo '{archivo}'")
            
            # Mostrar archivos disponibles
            print("\n📂 Buscando archivos JSON disponibles...")
            carpetas_busqueda = [
                os.path.join(base_dir, "ejemplos"),
                os.path.join(os.getcwd(), "ejemplos"),
                base_dir,
                os.getcwd(),
                os.path.expanduser("~/Desktop"),
                os.path.expanduser("~/Downloads"),
                os.path.expanduser("~/Documents"),
            ]
            
            archivos_json = []
            for carpeta in carpetas_busqueda:
                if os.path.exists(carpeta):
                    try:
                        for item in os.listdir(carpeta):
                            if item.lower().endswith('.json'):
                                ruta_completa = os.path.join(carpeta, item)
                                if os.path.isfile(ruta_completa):
                                    archivos_json.append((item, carpeta))
                    except (PermissionError, OSError):
                        continue  # Saltar carpetas sin permisos
            
            if archivos_json:
                archivos_json = list(set(archivos_json))  # Remover duplicados
                print("📄 Archivos JSON encontrados:")
                for i, (arch, carpeta) in enumerate(sorted(archivos_json), 1):
                    print(f"   {i}. {arch} (en {carpeta})")
            else:
                print("❌ No se encontraron archivos JSON en las ubicaciones comunes.")
                print("\n💡 Sugerencias:")
                print("   - Asegúrate de que el archivo existe")
                print("   - Usa la ruta completa: /Users/tuusuario/Desktop/archivo.json")
                print("   - O copia el archivo a la carpeta 'ejemplos/' del programa")
            
            return False
        
        try:
            with open(archivo_encontrado, 'r', encoding='utf-8') as f:
                datos = json.load(f)
                
            # Validar estructura básica del JSON
            if not isinstance(datos, list):
                print(f"❌ Error: El archivo JSON debe contener una lista de procesos")
                return False
                
            for i, proceso_data in enumerate(datos):
                # Validar campos requeridos
                campos_requeridos = ['nombre', 'tiempo_arribo', 'duracion', 'memoria_requerida']
                for campo in campos_requeridos:
                    if campo not in proceso_data:
                        print(f"❌ Error: Proceso {i+1} falta el campo '{campo}'")
                        return False
                
                proceso = Proceso(
                    nombre=proceso_data['nombre'],
                    tiempo_arribo=proceso_data['tiempo_arribo'],
                    duracion=proceso_data['duracion'],
                    memoria_requerida=proceso_data['memoria_requerida']
                )
                self.procesos.append(proceso)
                
            print(f"✅ Leídos {len(self.procesos)} procesos del archivo: {os.path.basename(archivo_encontrado)}")
            return True
            
        except json.JSONDecodeError as e:
            print(f"❌ Error: El archivo JSON está mal formado - {e}")
            return False
        except Exception as e:
            print(f"❌ Error inesperado al leer el archivo: {e}")
            return False
    
    def ingresar_parametros(self):
        print("\n" + "="*50)
        print("PARÁMETROS DE SIMULACIÓN")
        print("="*50)
        
        while True:
            try:
                self.memoria_total = int(input("Tamaño de memoria física (KB): "))
                if self.memoria_total > 0:
                    break
                else:
                    print("❌ El tamaño debe ser mayor a 0")
            except ValueError:
                print("❌ Por favor ingresa un número válido")
        
        print("\nEstrategias disponibles: first-fit, best-fit, next-fit, worst-fit")
        while True:
            self.estrategia = input("Estrategia de asignación: ").lower()
            if self.estrategia in ["first-fit", "best-fit", "worst-fit", "next-fit"]:
                break
            else:
                print("❌ Estrategia no válida. Usa: first-fit, best-fit, worst-fit o next-fit")
        
        while True:
            try:
                self.tiempo_seleccion = int(input("Tiempo de selección de partición (ms): "))
                self.tiempo_carga = int(input("Tiempo de carga promedio (ms): "))
                self.tiempo_liberacion = int(input("Tiempo de liberación de partición (ms): "))
                if all(x >= 0 for x in [self.tiempo_seleccion, self.tiempo_carga, self.tiempo_liberacion]):
                    break
                else:
                    print("❌ Los tiempos deben ser mayores o iguales a 0")
            except ValueError:
                print("❌ Por favor ingresa números válidos")
        
        self.particiones.append(Particion(0, self.memoria_total))
    
    def first_fit(self, memoria_requerida):
        for i, particion in enumerate(self.particiones):
            if particion.estado == "Libre" and particion.tamaño >= memoria_requerida:
                return i, particion
        return -1, None
    
    def best_fit(self, memoria_requerida):
        mejor_particion = None
        mejor_indice = -1
        mejor_diferencia = float('inf')
        
        for i, particion in enumerate(self.particiones):
            if particion.estado == "Libre" and particion.tamaño >= memoria_requerida:
                diferencia = particion.tamaño - memoria_requerida
                if diferencia < mejor_diferencia:
                    mejor_diferencia = diferencia
                    mejor_particion = particion
                    mejor_indice = i
        
        return mejor_indice, mejor_particion
    
    def worst_fit(self, memoria_requerida):
        peor_particion = None
        peor_indice = -1
        mayor_tamaño = -1
        
        for i, particion in enumerate(self.particiones):
            if particion.estado == "Libre" and particion.tamaño >= memoria_requerida:
                if particion.tamaño > mayor_tamaño:
                    mayor_tamaño = particion.tamaño
                    peor_particion = particion
                    peor_indice = i
        
        return peor_indice, peor_particion
    
    def next_fit(self, memoria_requerida):
        if not hasattr(self, 'ultima_particion_buscada'):
            self.ultima_particion_buscada = 0
        
        inicio_busqueda = self.ultima_particion_buscada
        n = len(self.particiones)
        
        for i in range(n):
            indice = (inicio_busqueda + i) % n
            particion = self.particiones[indice]
            if particion.estado == "Libre" and particion.tamaño >= memoria_requerida:
                self.ultima_particion_buscada = (indice + 1) % n
                return indice, particion
        
        return -1, None
    
    def iniciar_operacion_memoria(self, proceso, duracion, tipo_operacion):
        # SOLO seleccion y carga bloquean la memoria
        if tipo_operacion in ["seleccion", "carga"]:
            self.memoria_bloqueada = True
            self.proceso_actual_operacion = proceso
            self.tipo_operacion_actual = tipo_operacion
            self.tiempo_fin_operacion = self.tiempo_actual + duracion
            
            if tipo_operacion == "seleccion":
                self.registrar_evento(f"MEMORIA BLOQUEADA: Seleccionando partición para {proceso.nombre} (termina en T={self.tiempo_fin_operacion})")
            elif tipo_operacion == "carga":
                self.registrar_evento(f"MEMORIA BLOQUEADA: Cargando proceso {proceso.nombre} a memoria (termina en T={self.tiempo_fin_operacion})")
    
    def interrumpir_operacion_actual(self):
        # SOLO interrumpir si es seleccion o carga
        if self.memoria_bloqueada and self.tipo_operacion_actual in ["seleccion", "carga"]:
            proceso = self.proceso_actual_operacion
            tiempo_restante = self.tiempo_fin_operacion - self.tiempo_actual
            
            self.registrar_evento(f"OPERACIÓN INTERRUMPIDA: {self.tipo_operacion_actual} de {proceso.nombre}")
            
            if self.tipo_operacion_actual == "seleccion":
                proceso.tiempo_restante_asignacion = tiempo_restante
                proceso.estado = "Pendiente"
            elif self.tipo_operacion_actual == "carga":
                proceso.tiempo_restante_carga = tiempo_restante
                proceso.estado = "Asignando"
            
            if proceso not in self.procesos_esperando:
                self.procesos_esperando.insert(0, proceso)
            
            self.memoria_bloqueada = False
            self.proceso_actual_operacion = None
            self.tipo_operacion_actual = None
            return True
        return False
    
    def completar_operacion_actual(self):
        if self.memoria_bloqueada:
            proceso = self.proceso_actual_operacion
            self.tiempo_actual = self.tiempo_fin_operacion
            self.registrar_evento(f"OPERACIÓN COMPLETADA: {self.tipo_operacion_actual} de {proceso.nombre}")
            self.memoria_bloqueada = False
            self.proceso_actual_operacion = None
            self.tipo_operacion_actual = None
            return proceso
        return None
    
    def procesar_cola_espera(self):
        if not self.memoria_bloqueada and self.procesos_esperando:
            self.procesos_esperando.sort(key=lambda p: p.arribo)
            proceso = self.procesos_esperando.pop(0)
            
            if proceso.estado == "Pendiente":
                self.iniciar_asignacion_completa(proceso)
            elif proceso.estado == "Asignando" and proceso.tiempo_restante_asignacion > 0:
                self.iniciar_asignacion_interrumpida(proceso)
    
    def iniciar_asignacion_completa(self, proceso):
        self.iniciar_operacion_memoria(proceso, self.tiempo_seleccion, "seleccion")
        proceso.estado = "Asignando"
        proceso.tiempo_restante_asignacion = self.tiempo_seleccion
    
    def iniciar_asignacion_interrumpida(self, proceso):
        self.iniciar_operacion_memoria(proceso, proceso.tiempo_restante_asignacion, "seleccion")
        proceso.estado = "Asignando"
    
    def completar_asignacion(self, proceso):
        estrategias = {
            "first-fit": self.first_fit,
            "best-fit": self.best_fit,
            "worst-fit": self.worst_fit,
            "next-fit": self.next_fit
        }
        
        if self.estrategia not in estrategias:
            return False
        
        indice, particion = estrategias[self.estrategia](proceso.memoria)
        
        if particion is None:
            self.registrar_evento(f"No hay memoria disponible para {proceso.nombre}")
            proceso.estado = "Pendiente"
            proceso.tiempo_restante_asignacion = 0
            if proceso not in self.procesos_esperando:
                self.procesos_esperando.append(proceso)
            return False
        
        if particion.tamaño > proceso.memoria:
            nueva_particion = Particion(
                particion.inicio + proceso.memoria,
                particion.tamaño - proceso.memoria
            )
            self.particiones.insert(indice + 1, nueva_particion)
            self.registrar_evento(f"CREACIÓN: Nueva partición {nueva_particion.id} (Tamaño: {nueva_particion.tamaño}KB)")
        
        particion.tamaño = proceso.memoria
        particion.estado = "Ocupada"
        particion.proceso = proceso
        proceso.particion_asignada = particion
        
        self.registrar_evento(f"ASIGNACIÓN: Partición {particion.id} asignada a {proceso.nombre}")
        
        self.iniciar_carga(proceso)
        return True
    
    def iniciar_carga(self, proceso):
        if proceso.tiempo_restante_carga > 0:
            duracion = proceso.tiempo_restante_carga
        else:
            duracion = self.tiempo_carga
            
        self.iniciar_operacion_memoria(proceso, duracion, "carga")
        proceso.estado = "Cargando"
    
    def completar_carga(self, proceso):
        tiempo_inicio = self.tiempo_actual
        proceso.tiempo_inicio = tiempo_inicio
        proceso.tiempo_fin = tiempo_inicio + proceso.duracion
        proceso.estado = "Ejecutando"
        
        proceso.tiempo_restante_asignacion = 0
        proceso.tiempo_restante_carga = 0
        
        self.registrar_evento(f"CARGA COMPLETADA: Proceso {proceso.nombre} ejecutándose (termina en T={proceso.tiempo_fin})")
    
    def liberar_particion(self, proceso):
        if proceso.particion_asignada:
            # NUNCA interrumpir operaciones en curso para liberar memoria
            # En su lugar, agregar a la cola de liberaciones pendientes
            self.liberaciones_pendientes.append({
                'proceso': proceso,
                'tiempo_inicio': self.tiempo_actual,
                'tiempo_fin': self.tiempo_actual + self.tiempo_liberacion
            })
            
            self.registrar_evento(f"LIBERACIÓN PROGRAMADA: Proceso {proceso.nombre} terminó en T={self.tiempo_actual}, liberación comenzará inmediatamente")
    
    def procesar_liberaciones_pendientes(self):
        """Procesa las liberaciones pendientes que han completado su tiempo"""
        liberaciones_completadas = []
        
        for liberacion in self.liberaciones_pendientes:
            if self.tiempo_actual >= liberacion['tiempo_fin']:
                proceso = liberacion['proceso']
                self.completar_liberacion(proceso)
                liberaciones_completadas.append(liberacion)
                self.registrar_evento(f"LIBERACIÓN COMPLETADA: Partición de {proceso.nombre} liberada en T={self.tiempo_actual}")
        
        # Remover liberaciones completadas
        for liberacion in liberaciones_completadas:
            self.liberaciones_pendientes.remove(liberacion)
    
    def completar_liberacion(self, proceso):
        if proceso.particion_asignada:
            particion = proceso.particion_asignada
            
            particion.estado = "Libre"
            particion.proceso = None
            proceso.particion_asignada = None
            proceso.estado = "Completado"
            
            self._compactar_particiones()
    
    def _compactar_particiones(self):
        i = 0
        while i < len(self.particiones) - 1:
            actual = self.particiones[i]
            siguiente = self.particiones[i + 1]
            
            if actual.estado == "Libre" and siguiente.estado == "Libre":
                actual.tamaño += siguiente.tamaño
                self.particiones.pop(i + 1)
                self.registrar_evento(f"COMPACTACIÓN: Particiones {actual.id} y {siguiente.id} unidas")
            else:
                i += 1
    
    def calcular_memoria_libre(self):
        """Calcula la cantidad total de memoria libre"""
        return sum(p.tamaño for p in self.particiones if p.estado == "Libre")
    
    def hay_procesos_esperando(self):
        """Verifica si hay procesos esperando por memoria"""
        return (len(self.procesos_esperando) > 0 or 
                (self.memoria_bloqueada and self.tipo_operacion_actual in ["seleccion", "carga"]))
    
    def actualizar_fragmentacion(self):
        """Actualiza la fragmentación acumulada si hay procesos esperando"""
        if self.hay_procesos_esperando():
            memoria_libre = self.calcular_memoria_libre()
            self.fragmentacion_acumulada += memoria_libre
            self.tiempos_con_espera += 1
    
    def registrar_evento(self, mensaje):
        evento = {
            'tiempo': self.tiempo_actual,
            'mensaje': mensaje
        }
        self.eventos.append(evento)
        print(f"[T={self.tiempo_actual}] {mensaje}")
    
    def guardar_estado_particiones(self, archivo):
        with open(archivo, 'a', encoding='utf-8') as f:
            f.write(f"\n--- Estado de Particiones en T={self.tiempo_actual} ---\n")
            for particion in self.particiones:
                f.write(f"{particion}\n")
            f.write("-" * 50 + "\n")
    
    def simular(self):
        print(f"\nIniciando simulación con estrategia {self.estrategia}...")
        
        procesos_pendientes = sorted(self.procesos, key=lambda p: p.arribo)
        procesos_en_ejecucion = []
        procesos_completados = []
        
        archivo_log = f"simulacion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(archivo_log, 'w', encoding='utf-8') as f:
            f.write("SIMULACIÓN DE ASIGNACIÓN DE MEMORIA\n")
            f.write("=" * 50 + "\n")
            f.write(f"Estrategia: {self.estrategia}\n")
            f.write(f"Memoria total: {self.memoria_total} KB\n")
            f.write(f"Tiempo selección: {self.tiempo_seleccion} ms\n")
            f.write(f"Tiempo carga: {self.tiempo_carga} ms\n")
            f.write(f"Tiempo liberación: {self.tiempo_liberacion} ms\n")
            f.write("=" * 50 + "\n\n")
        
        max_iteraciones = 500
        iteracion = 0
        
        while (procesos_pendientes or procesos_en_ejecucion or 
               self.procesos_esperando or self.memoria_bloqueada or self.liberaciones_pendientes):
            
            iteracion += 1
            if iteracion > max_iteraciones:
                print("ERROR: Máximo de iteraciones alcanzado - posible loop infinito")
                break
            
            # NUEVO: Actualizar fragmentación al inicio de cada iteración
            self.actualizar_fragmentacion()
            
            # 1. Procesar operaciones en curso (seleccion y carga)
            if self.memoria_bloqueada and self.tiempo_actual >= self.tiempo_fin_operacion:
                proceso_operacion = self.proceso_actual_operacion
                
                if self.tipo_operacion_actual == "seleccion":
                    self.completar_operacion_actual()
                    self.completar_asignacion(proceso_operacion)
                    self.guardar_estado_particiones(archivo_log)
                elif self.tipo_operacion_actual == "carga":
                    self.completar_operacion_actual()
                    self.completar_carga(proceso_operacion)
                    self.guardar_estado_particiones(archivo_log)
                continue
            
            # 2. Procesar liberaciones pendientes
            if self.liberaciones_pendientes:
                self.procesar_liberaciones_pendientes()
                self.guardar_estado_particiones(archivo_log)
            
            # 3. Procesar llegadas
            procesos_a_agregar = [p for p in procesos_pendientes if p.arribo <= self.tiempo_actual]
            for proceso in procesos_a_agregar:
                self.registrar_evento(f"LLEGADA: Proceso {proceso.nombre} arribó al sistema")
                if proceso not in self.procesos_esperando:
                    self.procesos_esperando.append(proceso)
                procesos_pendientes.remove(proceso)
            
            # 4. Procesar finalizaciones
            procesos_a_terminar = [p for p in procesos_en_ejecucion if p.tiempo_fin <= self.tiempo_actual]
            for proceso in procesos_a_terminar:
                self.registrar_evento(f"FINALIZACIÓN: Proceso {proceso.nombre} terminó su ejecución")
                self.liberar_particion(proceso)
                procesos_en_ejecucion.remove(proceso)
                procesos_completados.append(proceso)
                continue
            
            # 5. Procesar cola de espera
            if not self.memoria_bloqueada:
                self.procesar_cola_espera()
            
            # 6. Actualizar ejecución
            procesos_en_ejecucion = [p for p in self.procesos if p.estado == "Ejecutando" and p not in procesos_completados]
            
            # 7. Avanzar tiempo
            if not self.memoria_bloqueada and not procesos_a_agregar and not procesos_a_terminar and not self.procesos_esperando and not self.liberaciones_pendientes:
                eventos = []
                if procesos_pendientes:
                    eventos.append(min(p.arribo for p in procesos_pendientes))
                if procesos_en_ejecucion:
                    eventos.append(min(p.tiempo_fin for p in procesos_en_ejecucion))
                if self.memoria_bloqueada:
                    eventos.append(self.tiempo_fin_operacion)
                if self.liberaciones_pendientes:
                    eventos.append(min(lib['tiempo_fin'] for lib in self.liberaciones_pendientes))
                
                if eventos:
                    proximo_evento = min(eventos)
                    if proximo_evento > self.tiempo_actual:
                        self.tiempo_actual = proximo_evento
                    else:
                        self.tiempo_actual += 1
                else:
                    break  # No hay mas eventos
            else:
                self.tiempo_actual += 1
        
        # Guardar resultados
        with open(archivo_log, 'a', encoding='utf-8') as f:
            f.write("\nEVENTOS DE LA SIMULACIÓN:\n")
            f.write("=" * 50 + "\n")
            for evento in self.eventos:
                f.write(f"[T={evento['tiempo']}] {evento['mensaje']}\n")
        
        self.mostrar_estadisticas(procesos_completados, archivo_log)
    
    def mostrar_estadisticas(self, procesos_completados, archivo_log):
        print("\n" + "="*60)
        print("ESTADÍSTICAS FINALES")
        print("="*60)
        
        tiempos_retorno = []
        
        print("\n--- TIEMPOS DE RETORNO POR PROCESO ---")
        for proceso in procesos_completados:
            tiempo_retorno = proceso.tiempo_fin - proceso.arribo
            tiempos_retorno.append(tiempo_retorno)
            print(f"Proceso {proceso.nombre}: Tiempo de Retorno = {tiempo_retorno}")
        
        memoria_libre_total = sum(p.tamaño for p in self.particiones if p.estado == "Libre")
        bloques_libres = [p.tamaño for p in self.particiones if p.estado == "Libre"]
        bloque_libre_max = max(bloques_libres) if bloques_libres else 0
        
        if memoria_libre_total > 0:
            indice_fragmentacion = (memoria_libre_total - bloque_libre_max) / memoria_libre_total * 100
        else:
            indice_fragmentacion = 0
        
        tiempo_retorno_promedio = sum(tiempos_retorno) / len(tiempos_retorno) if tiempos_retorno else 0
        
        # NUEVO: Calcular fragmentación externa promedio
        fragmentacion_promedio = (self.fragmentacion_acumulada / self.tiempos_con_espera 
                                if self.tiempos_con_espera > 0 else 0)
        
        print(f"\n--- RESUMEN ---")
        print(f"Tiempo Total: {self.tiempo_actual}")
        print(f"Tiempo Medio de Retorno: {tiempo_retorno_promedio:.2f}")
        print(f"Memoria Libre Final: {memoria_libre_total} KB")
        print(f"Fragmentación Externa Final: {indice_fragmentacion:.2f}%")
        print(f"Fragmentación Externa Acumulada: {self.fragmentacion_acumulada} KB-tiempo")
        print(f"Tiempos con procesos esperando: {self.tiempos_con_espera}")
        print(f"Fragmentación Externa Promedio: {fragmentacion_promedio:.2f} KB")
        print(f"Archivo de log: {archivo_log}")

def main():
    print("=" * 60)
    print("        SIMULADOR DE GESTIÓN DE MEMORIA")
    print("=" * 60)
    
    simulador = SimuladorMemoria()
    
    # Mostrar archivos de ejemplo si existen
    if os.path.exists("ejemplos"):
        archivos_ejemplo = [f for f in os.listdir("ejemplos") if f.endswith('.json')]
        if archivos_ejemplo:
            print("\nArchivos de ejemplo disponibles:")
            for archivo in archivos_ejemplo:
                print(f"  - {archivo}")
    
    while True:
        archivo_json = input("\nIngrese el nombre del archivo JSON de procesos: ").strip()
        if simulador.leer_archivo_json(archivo_json):
            break
    
    print("\nProcesos cargados:")
    for proceso in simulador.procesos:
        print(f"  {proceso.nombre}: arribo={proceso.arribo}, duración={proceso.duracion}, memoria={proceso.memoria}KB")
    
    simulador.ingresar_parametros()
    simulador.simular()
    
    input("\nPresiona Enter para salir...")

if __name__ == "__main__":
    main()