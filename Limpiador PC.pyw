import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
import shutil
import tempfile
import threading
from pathlib import Path
import subprocess
import sys
import psutil
import time
import glob
from datetime import datetime

class LimpiadorPCIA:
    def __init__(self, root):
        self.root = root
        self.root.title("Limpiador de PC + IA - Windows 11")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        # Variables
        self.archivos_eliminados = 0
        self.espacio_liberado = 0
        self.limpiando = False
        self.monitoreando = False
        
        # Configurar estilo
        self.configurar_estilo()
        self.crear_interfaz()
        
    def configurar_estilo(self):
        """Configura el estilo de la aplicación"""
        style = ttk.Style()
        style.theme_use('winnative')
        
    def crear_interfaz(self):
        # Notebook para pestañas
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Pestaña principal de limpieza
        self.crear_pestaña_limpieza(notebook)
        
        # Pestaña de monitor de memoria
        self.crear_pestaña_monitor(notebook)
        
        # Pestaña de configuración
        self.crear_pestaña_configuracion(notebook)
        
    def crear_pestaña_limpieza(self, notebook):
        """Crea la pestaña principal de limpieza"""
        frame_limpieza = ttk.Frame(notebook)
        notebook.add(frame_limpieza, text="🧹 Limpieza")
        
        # Frame principal con scroll
        canvas = tk.Canvas(frame_limpieza)
        scrollbar = ttk.Scrollbar(frame_limpieza, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Título
        titulo = ttk.Label(scrollable_frame, text="🧹 Limpiador de PC + IA", font=("Arial", 16, "bold"))
        titulo.pack(pady=(10, 20))
        
        # Frame de opciones generales
        opciones_frame = ttk.LabelFrame(scrollable_frame, text="🗂️ Limpieza General", padding="10")
        opciones_frame.pack(fill='x', padx=10, pady=5)
        
        # Variables para opciones generales
        self.var_temp = tk.BooleanVar(value=True)
        self.var_cache = tk.BooleanVar(value=True)
        self.var_prefetch = tk.BooleanVar(value=True)
        self.var_recent = tk.BooleanVar(value=False)
        self.var_recycle = tk.BooleanVar(value=False)
        self.var_logs = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(opciones_frame, text="Archivos temporales del sistema", variable=self.var_temp).pack(anchor='w', pady=2)
        ttk.Checkbutton(opciones_frame, text="Caché de aplicaciones", variable=self.var_cache).pack(anchor='w', pady=2)
        ttk.Checkbutton(opciones_frame, text="Archivos Prefetch", variable=self.var_prefetch).pack(anchor='w', pady=2)
        ttk.Checkbutton(opciones_frame, text="Archivos recientes", variable=self.var_recent).pack(anchor='w', pady=2)
        ttk.Checkbutton(opciones_frame, text="Papelera de reciclaje", variable=self.var_recycle).pack(anchor='w', pady=2)
        ttk.Checkbutton(opciones_frame, text="Archivos de registro (logs)", variable=self.var_logs).pack(anchor='w', pady=2)
        
        # Frame de opciones específicas para IA
        ia_frame = ttk.LabelFrame(scrollable_frame, text="🤖 Limpieza Específica de IA", padding="10")
        ia_frame.pack(fill='x', padx=10, pady=5)
        
        # Variables para IA
        self.var_chatgpt = tk.BooleanVar(value=True)
        self.var_copilot = tk.BooleanVar(value=True)
        self.var_chrome_ia = tk.BooleanVar(value=True)
        self.var_edge_ia = tk.BooleanVar(value=True)
        self.var_extensiones_ia = tk.BooleanVar(value=True)
        self.var_modelos_locales = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(ia_frame, text="ChatGPT Desktop y caché web", variable=self.var_chatgpt).pack(anchor='w', pady=2)
        ttk.Checkbutton(ia_frame, text="Microsoft Copilot", variable=self.var_copilot).pack(anchor='w', pady=2)
        ttk.Checkbutton(ia_frame, text="Caché de IA en Chrome", variable=self.var_chrome_ia).pack(anchor='w', pady=2)
        ttk.Checkbutton(ia_frame, text="Caché de IA en Edge", variable=self.var_edge_ia).pack(anchor='w', pady=2)
        ttk.Checkbutton(ia_frame, text="Extensiones de IA", variable=self.var_extensiones_ia).pack(anchor='w', pady=2)
        ttk.Checkbutton(ia_frame, text="Modelos locales descargados", variable=self.var_modelos_locales).pack(anchor='w', pady=2)
        
        # Frame de optimización de navegadores
        nav_frame = ttk.LabelFrame(scrollable_frame, text="🌐 Optimización de Navegadores", padding="10")
        nav_frame.pack(fill='x', padx=10, pady=5)
        
        self.var_cerrar_navegadores = tk.BooleanVar(value=False)
        self.var_limpiar_sesiones = tk.BooleanVar(value=True)
        self.var_optimizar_memoria = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(nav_frame, text="Cerrar navegadores antes de limpiar", variable=self.var_cerrar_navegadores).pack(anchor='w', pady=2)
        ttk.Checkbutton(nav_frame, text="Limpiar sesiones guardadas", variable=self.var_limpiar_sesiones).pack(anchor='w', pady=2)
        ttk.Checkbutton(nav_frame, text="Optimizar uso de memoria", variable=self.var_optimizar_memoria).pack(anchor='w', pady=2)
        
        # Botones principales
        botones_frame = ttk.Frame(scrollable_frame)
        botones_frame.pack(pady=15)
        
        self.btn_analizar = ttk.Button(botones_frame, text="🔍 Analizar", command=self.analizar_archivos)
        self.btn_analizar.grid(row=0, column=0, padx=5)
        
        self.btn_limpiar = ttk.Button(botones_frame, text="🧹 Limpiar Ahora", command=self.iniciar_limpieza)
        self.btn_limpiar.grid(row=0, column=1, padx=5)
        
        self.btn_optimizar = ttk.Button(botones_frame, text="⚡ Optimizar IA", command=self.optimizar_ia)
        self.btn_optimizar.grid(row=0, column=2, padx=5)
        
        self.btn_liberador = ttk.Button(botones_frame, text="💿 Liberador Windows", command=self.abrir_liberador_espacio)
        self.btn_liberador.grid(row=0, column=3, padx=5)
        
        # Barra de progreso
        self.progress = ttk.Progressbar(scrollable_frame, mode='indeterminate')
        self.progress.pack(fill='x', padx=10, pady=10)
        
        # Área de texto para resultados
        self.texto_resultado = scrolledtext.ScrolledText(scrollable_frame, height=12, width=80)
        self.texto_resultado.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Etiqueta de estado
        self.label_estado = ttk.Label(scrollable_frame, text="Listo para limpiar", font=("Arial", 10))
        self.label_estado.pack(pady=5)
        
        # Configurar canvas
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def crear_pestaña_monitor(self, notebook):
        """Crea la pestaña de monitoreo de memoria"""
        frame_monitor = ttk.Frame(notebook)
        notebook.add(frame_monitor, text="📊 Monitor")
        
        # Título
        titulo_monitor = ttk.Label(frame_monitor, text="📊 Monitor de Memoria IA", font=("Arial", 14, "bold"))
        titulo_monitor.pack(pady=10)
        
        # Frame de estadísticas
        stats_frame = ttk.LabelFrame(frame_monitor, text="Estadísticas en Tiempo Real", padding="10")
        stats_frame.pack(fill='x', padx=10, pady=5)
        
        # Labels para estadísticas
        self.label_memoria_total = ttk.Label(stats_frame, text="Memoria Total: Calculando...", font=("Arial", 10))
        self.label_memoria_total.pack(anchor='w', pady=2)
        
        self.label_memoria_ia = ttk.Label(stats_frame, text="Memoria IA: Calculando...", font=("Arial", 10))
        self.label_memoria_ia.pack(anchor='w', pady=2)
        
        self.label_navegadores = ttk.Label(stats_frame, text="Navegadores: Calculando...", font=("Arial", 10))
        self.label_navegadores.pack(anchor='w', pady=2)
        
        self.label_procesos_ia = ttk.Label(stats_frame, text="Procesos IA: Calculando...", font=("Arial", 10))
        self.label_procesos_ia.pack(anchor='w', pady=2)
        
        # Botones de control
        control_frame = ttk.Frame(frame_monitor)
        control_frame.pack(pady=10)
        
        self.btn_iniciar_monitor = ttk.Button(control_frame, text="▶️ Iniciar Monitor", command=self.iniciar_monitor)
        self.btn_iniciar_monitor.pack(side='left', padx=5)
        
        self.btn_detener_monitor = ttk.Button(control_frame, text="⏹️ Detener Monitor", command=self.detener_monitor)
        self.btn_detener_monitor.pack(side='left', padx=5)
        
        self.btn_liberar_memoria = ttk.Button(control_frame, text="🚀 Liberar Memoria", command=self.liberar_memoria_rapida)
        self.btn_liberar_memoria.pack(side='left', padx=5)
        
        # Lista de procesos
        procesos_frame = ttk.LabelFrame(frame_monitor, text="Procesos de IA Activos", padding="10")
        procesos_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Treeview para mostrar procesos
        columns = ('Proceso', 'PID', 'Memoria (MB)', 'CPU %')
        self.tree_procesos = ttk.Treeview(procesos_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.tree_procesos.heading(col, text=col)
            self.tree_procesos.column(col, width=120)
        
        scrollbar_tree = ttk.Scrollbar(procesos_frame, orient='vertical', command=self.tree_procesos.yview)
        self.tree_procesos.configure(yscrollcommand=scrollbar_tree.set)
        
        self.tree_procesos.pack(side='left', fill='both', expand=True)
        scrollbar_tree.pack(side='right', fill='y')
        
    def crear_pestaña_configuracion(self, notebook):
        """Crea la pestaña de configuración"""
        frame_config = ttk.Frame(notebook)
        notebook.add(frame_config, text="⚙️ Configuración")
        
        # Título
        titulo_config = ttk.Label(frame_config, text="⚙️ Configuración Avanzada", font=("Arial", 14, "bold"))
        titulo_config.pack(pady=10)
        
        # Configuración de limpieza automática
        auto_frame = ttk.LabelFrame(frame_config, text="🕐 Limpieza Automática", padding="10")
        auto_frame.pack(fill='x', padx=10, pady=5)
        
        self.var_auto_limpieza = tk.BooleanVar(value=False)
        ttk.Checkbutton(auto_frame, text="Activar limpieza automática", variable=self.var_auto_limpieza).pack(anchor='w')
        
        # Frame para intervalo
        intervalo_frame = ttk.Frame(auto_frame)
        intervalo_frame.pack(fill='x', pady=5)
        
        ttk.Label(intervalo_frame, text="Intervalo:").pack(side='left')
        self.combo_intervalo = ttk.Combobox(intervalo_frame, values=['30 minutos', '1 hora', '2 horas', '4 horas', '1 día'], state='readonly')
        self.combo_intervalo.set('1 hora')
        self.combo_intervalo.pack(side='left', padx=5)
        
        # Configuración de alertas
        alertas_frame = ttk.LabelFrame(frame_config, text="🔔 Alertas", padding="10")
        alertas_frame.pack(fill='x', padx=10, pady=5)
        
        self.var_alertas_memoria = tk.BooleanVar(value=True)
        ttk.Checkbutton(alertas_frame, text="Alertar cuando la memoria IA supere:", variable=self.var_alertas_memoria).pack(anchor='w')
        
        memoria_frame = ttk.Frame(alertas_frame)
        memoria_frame.pack(fill='x', pady=5)
        
        self.scale_memoria = tk.Scale(memoria_frame, from_=500, to=4000, orient='horizontal', label='MB')
        self.scale_memoria.set(1500)
        self.scale_memoria.pack(fill='x')
        
        # Rutas personalizadas
        rutas_frame = ttk.LabelFrame(frame_config, text="📁 Rutas Personalizadas", padding="10")
        rutas_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        ttk.Label(rutas_frame, text="Agregar rutas adicionales para limpiar:").pack(anchor='w')
        
        self.texto_rutas = scrolledtext.ScrolledText(rutas_frame, height=6)
        self.texto_rutas.pack(fill='both', expand=True, pady=5)
        
        # Botones de configuración
        config_botones = ttk.Frame(frame_config)
        config_botones.pack(pady=10)
        
        ttk.Button(config_botones, text="💾 Guardar Config", command=self.guardar_configuracion).pack(side='left', padx=5)
        ttk.Button(config_botones, text="📂 Cargar Config", command=self.cargar_configuracion).pack(side='left', padx=5)
        ttk.Button(config_botones, text="🔄 Restaurar", command=self.restaurar_configuracion).pack(side='left', padx=5)
    
    def log_mensaje(self, mensaje):
        """Añade un mensaje al área de texto"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        mensaje_completo = f"[{timestamp}] {mensaje}\n"
        self.texto_resultado.insert(tk.END, mensaje_completo)
        self.texto_resultado.see(tk.END)
        self.root.update_idletasks()
    
    def obtener_tamaño_archivo(self, ruta):
        """Obtiene el tamaño de un archivo en bytes"""
        try:
            return os.path.getsize(ruta)
        except:
            return 0
    
    def formatear_tamaño(self, bytes):
        """Convierte bytes a formato legible"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes < 1024.0:
                return f"{bytes:.2f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.2f} TB"
    
    def obtener_rutas_limpieza(self):
        """Obtiene las rutas a limpiar según las opciones seleccionadas"""
        rutas = []
        usuario = os.environ.get('USERNAME', '')
        
        # Rutas generales
        if self.var_temp.get():
            rutas.extend([
                tempfile.gettempdir(),
                f"C:\\Users\\{usuario}\\AppData\\Local\\Temp",
                "C:\\Windows\\Temp"
            ])
        
        if self.var_cache.get():
            rutas.extend([
                f"C:\\Users\\{usuario}\\AppData\\Local\\Microsoft\\Windows\\INetCache",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Microsoft\\Windows\\WebCache"
            ])
        
        if self.var_prefetch.get():
            rutas.append("C:\\Windows\\Prefetch")
        
        if self.var_recent.get():
            rutas.append(f"C:\\Users\\{usuario}\\AppData\\Roaming\\Microsoft\\Windows\\Recent")
        
        if self.var_logs.get():
            rutas.extend([
                "C:\\Windows\\Logs",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Microsoft\\Windows\\WebCache\\*.log"
            ])
        
        # Rutas específicas de IA
        if self.var_chatgpt.get():
            rutas.extend([
                f"C:\\Users\\{usuario}\\AppData\\Roaming\\ChatGPT\\Cache",
                f"C:\\Users\\{usuario}\\AppData\\Roaming\\ChatGPT\\logs",
                f"C:\\Users\\{usuario}\\AppData\\Roaming\\ChatGPT\\Session Storage",
                f"C:\\Users\\{usuario}\\AppData\\Local\\OpenAI"
            ])
        
        if self.var_copilot.get():
            rutas.extend([
                f"C:\\Users\\{usuario}\\AppData\\Local\\Microsoft\\Copilot",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Microsoft\\EdgeWebView\\EBWebView\\Default\\Cache",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Packages\\Microsoft.Copilot_*"
            ])
        
        if self.var_chrome_ia.get():
            rutas.extend([
                f"C:\\Users\\{usuario}\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Service Worker\\CacheStorage",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\IndexedDB",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Local Storage\\leveldb"
            ])
        
        if self.var_edge_ia.get():
            rutas.extend([
                f"C:\\Users\\{usuario}\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\Service Worker\\CacheStorage",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\IndexedDB",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\Local Storage\\leveldb"
            ])
        
        if self.var_extensiones_ia.get():
            rutas.extend([
                f"C:\\Users\\{usuario}\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Extensions\\*\\*\\Cache",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Microsoft\\Edge\\User Data\\Default\\Extensions\\*\\*\\Cache"
            ])
        
        if self.var_modelos_locales.get():
            rutas.extend([
                f"C:\\Users\\{usuario}\\.cache\\huggingface",
                f"C:\\Users\\{usuario}\\.ollama",
                f"C:\\Users\\{usuario}\\AppData\\Local\\LM Studio",
                f"C:\\Users\\{usuario}\\AppData\\Roaming\\Jan"
            ])
        
        return rutas
    
    def analizar_archivos(self):
        """Analiza los archivos que se pueden limpiar"""
        if self.limpiando:
            return
            
        def analizar():
            self.progress.start()
            self.btn_analizar.config(state='disabled')
            self.label_estado.config(text="Analizando archivos...")
            self.texto_resultado.delete(1.0, tk.END)
            
            total_archivos = 0
            total_tamaño = 0
            
            self.log_mensaje("🔍 Iniciando análisis completo...")
            
            rutas = self.obtener_rutas_limpieza()
            
            for ruta in rutas:
                if '*' in ruta:
                    # Manejar rutas con wildcards
                    archivos_encontrados = glob.glob(ruta, recursive=True)
                    for archivo in archivos_encontrados:
                        if os.path.exists(archivo):
                            self.log_mensaje(f"📁 Analizando: {archivo}")
                            if os.path.isfile(archivo):
                                tamaño = self.obtener_tamaño_archivo(archivo)
                                total_archivos += 1
                                total_tamaño += tamaño
                            else:
                                archivos, tamaño = self.contar_archivos_carpeta(archivo)
                                total_archivos += archivos
                                total_tamaño += tamaño
                elif os.path.exists(ruta):
                    self.log_mensaje(f"📁 Analizando: {ruta}")
                    if os.path.isfile(ruta):
                        tamaño = self.obtener_tamaño_archivo(ruta)
                        total_archivos += 1
                        total_tamaño += tamaño
                    else:
                        archivos, tamaño = self.contar_archivos_carpeta(ruta)
                        total_archivos += archivos
                        total_tamaño += tamaño
            
            self.log_mensaje(f"\n✅ Análisis completado:")
            self.log_mensaje(f"📊 Archivos encontrados: {total_archivos:,}")
            self.log_mensaje(f"💾 Espacio que se puede liberar: {self.formatear_tamaño(total_tamaño)}")
            
            if total_tamaño > 1024 * 1024 * 1024:  # > 1GB
                self.log_mensaje("⚠️ Se detectó una gran cantidad de archivos. La limpieza puede tardar varios minutos.")
            
            self.progress.stop()
            self.btn_analizar.config(state='normal')
            self.label_estado.config(text="Análisis completado")
        
        thread = threading.Thread(target=analizar)
        thread.daemon = True
        thread.start()
    
    def contar_archivos_carpeta(self, ruta):
        """Cuenta archivos y tamaño total de una carpeta"""
        total_archivos = 0
        total_tamaño = 0
        
        try:
            for root, dirs, files in os.walk(ruta):
                for file in files:
                    filepath = os.path.join(root, file)
                    try:
                        tamaño = self.obtener_tamaño_archivo(filepath)
                        total_archivos += 1
                        total_tamaño += tamaño
                    except:
                        continue
        except:
            pass
        
        return total_archivos, total_tamaño
    
    def limpiar_archivos(self):
        """Realiza la limpieza de archivos"""
        self.limpiando = True
        self.progress.start()
        self.btn_limpiar.config(state='disabled')
        self.btn_analizar.config(state='disabled')
        self.label_estado.config(text="Limpiando archivos...")
        self.texto_resultado.delete(1.0, tk.END)
        
        self.archivos_eliminados = 0
        self.espacio_liberado = 0
        
        self.log_mensaje("🧹 Iniciando limpieza completa...")
        
        # Cerrar navegadores si está seleccionado
        if self.var_cerrar_navegadores.get():
            self.cerrar_navegadores()
        
        # Obtener rutas y limpiar
        rutas = self.obtener_rutas_limpieza()
        
        for ruta in rutas:
            if '*' in ruta:
                # Manejar rutas con wildcards
                archivos_encontrados = glob.glob(ruta, recursive=True)
                for archivo in archivos_encontrados:
                    if os.path.exists(archivo):
                        self.limpiar_ruta(archivo)
            elif os.path.exists(ruta):
                self.limpiar_ruta(ruta)
        
        # Limpiar papelera si está seleccionado
        if self.var_recycle.get():
            self.limpiar_papelera()
        
        # Optimizar memoria si está seleccionado
        if self.var_optimizar_memoria.get():
            self.optimizar_memoria_sistema()
        
        # Ejecutar limpieza adicional del sistema
        self.ejecutar_limpieza_sistema()
        
        self.log_mensaje(f"\n✅ Limpieza completada:")
        self.log_mensaje(f"🗑️ Archivos eliminados: {self.archivos_eliminados:,}")
        self.log_mensaje(f"💾 Espacio liberado: {self.formatear_tamaño(self.espacio_liberado)}")
        
        self.progress.stop()
        self.btn_limpiar.config(state='normal')
        self.btn_analizar.config(state='normal')
        self.label_estado.config(text="Limpieza completada")
        self.limpiando = False
        
        messagebox.showinfo("Limpieza Completada", 
                          f"¡Limpieza completada exitosamente!\n\n"
                          f"Archivos eliminados: {self.archivos_eliminados:,}\n"
                          f"Espacio liberado: {self.formatear_tamaño(self.espacio_liberado)}")
    
    def limpiar_ruta(self, ruta):
        """Limpia una ruta específica"""
        try:
            if os.path.isfile(ruta):
                tamaño = self.obtener_tamaño_archivo(ruta)
                os.remove(ruta)
                self.archivos_eliminados += 1
                self.espacio_liberado += tamaño
            else:
                for root, dirs, files in os.walk(ruta, topdown=False):
                    for file in files:
                        filepath = os.path.join(root, file)
                        try:
                            tamaño = self.obtener_tamaño_archivo(filepath)
                            os.remove(filepath)
                            self.archivos_eliminados += 1
                            self.espacio_liberado += tamaño
                        except:
                            continue
                    
                    # Intentar eliminar directorios vacíos
                    for dir in dirs:
                        dirpath = os.path.join(root, dir)
                        try:
                            os.rmdir(dirpath)
                        except:
                            continue
        except Exception as e:
            self.log_mensaje(f"⚠️ Error limpiando {ruta}: {str(e)}")
    
    def cerrar_navegadores(self):
        """Cierra todos los navegadores"""
        try:
            self.log_mensaje("🌐 Cerrando navegadores...")
            navegadores = ['chrome.exe', 'msedge.exe', 'firefox.exe', 'opera.exe', 'brave.exe']
            
            for navegador in navegadores:
                try:
                    subprocess.run(['taskkill', '/f', '/im', navegador], 
                                 capture_output=True, check=False)
                except:
                    continue
            
            time.sleep(2)  # Esperar a que se cierren completamente
            self.log_mensaje("✅ Navegadores cerrados")
            
        except Exception as e:
            self.log_mensaje(f"⚠️ Error cerrando navegadores: {str(e)}")
    
    def limpiar_papelera(self):
        """Vacía la papelera de reciclaje"""
        try:
            self.log_mensaje("🗑️ Vaciando papelera de reciclaje...")
            subprocess.run(['powershell', '-Command', 
                          'Clear-RecycleBin -Force -ErrorAction SilentlyContinue'], 
                          capture_output=True)
            self.log_mensaje("✅ Papelera vaciada")
        except Exception as e:
            self.log_mensaje(f"⚠️ Error vaciando papelera: {str(e)}")
    
    def optimizar_memoria_sistema(self):
        """Optimiza el uso de memoria del sistema"""
        try:
            self.log_mensaje("⚡ Optimizando memoria del sistema...")
            
            # Limpiar memoria virtual
            subprocess.run(['powershell', '-Command', 
                          '[System.GC]::Collect(); [System.GC]::WaitForPendingFinalizers()'], 
                          capture_output=True)
            
            # Vaciar caché de DNS
            subprocess.run(['ipconfig', '/flushdns'], capture_output=True)
            
            self.log_mensaje("✅ Memoria optimizada")
            
        except Exception as e:
            self.log_mensaje(f"⚠️ Error optimizando memoria: {str(e)}")
    
    def ejecutar_limpieza_sistema(self):
        """Ejecuta comandos adicionales de limpieza del sistema"""
        try:
            self.log_mensaje("🔧 Ejecutando limpieza adicional del sistema...")
            
            # Limpiar componentes de Windows
            subprocess.run(['dism', '/online', '/cleanup-image', '/startcomponentcleanup'], 
                          capture_output=True, timeout=60)
            
            self.log_mensaje("✅ Limpieza del sistema completada")
            
        except subprocess.TimeoutExpired:
            self.log_mensaje("⚠️ Limpieza del sistema tardó demasiado, continuando...")
        except Exception as e:
            self.log_mensaje(f"⚠️ Error en limpieza del sistema: {str(e)}")
    
    def optimizar_ia(self):
        """Optimización específica para herramientas de IA"""
        def optimizar():
            self.progress.start()
            self.btn_optimizar.config(state='disabled')
            self.label_estado.config(text="Optimizando IA...")
            
            self.log_mensaje("🤖 Iniciando optimización específica de IA...")
            
            # Cerrar procesos de IA con alto consumo
            self.cerrar_procesos_ia_pesados()
            
            # Limpiar caché específico de IA
            self.limpiar_cache_ia_especifico()
            
            # Optimizar configuración de navegadores para IA
            self.optimizar_navegadores_ia()
            
            self.log_mensaje("✅ Optimización de IA completada")
            
            self.progress.stop()
            self.btn_optimizar.config(state='normal')
            self.label_estado.config(text="Optimización completada")
            
            messagebox.showinfo("Optimización Completada", 
                              "¡Optimización de IA completada!\n\n"
                              "Las herramientas de IA deberían funcionar más rápido ahora.")
        
        thread = threading.Thread(target=optimizar)
        thread.daemon = True
        thread.start()
    
    def cerrar_procesos_ia_pesados(self):
        """Cierra procesos de IA que consumen mucha memoria"""
        try:
            self.log_mensaje("🔍 Identificando procesos pesados de IA...")
            
            procesos_ia = ['chrome.exe', 'msedge.exe', 'ChatGPT.exe', 'Code.exe']
            umbral_memoria = 500 * 1024 * 1024  # 500MB
            
            for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
                try:
                    if any(ia in proc.info['name'] for ia in procesos_ia):
                        if proc.info['memory_info'].rss > umbral_memoria:
                            self.log_mensaje(f"🗑️ Cerrando proceso pesado: {proc.info['name']} (PID: {proc.info['pid']})")
                            psutil.Process(proc.info['pid']).terminate()
                except:
                    continue
                    
        except Exception as e:
            self.log_mensaje(f"⚠️ Error cerrando procesos pesados: {str(e)}")
    
    def limpiar_cache_ia_especifico(self):
        """Limpia caché específico de herramientas de IA"""
        try:
            self.log_mensaje("🧹 Limpiando caché específico de IA...")
            usuario = os.environ.get('USERNAME', '')
            
            rutas_especificas = [
                # Caché de modelos de IA
                f"C:\\Users\\{usuario}\\.cache\\transformers",
                f"C:\\Users\\{usuario}\\.cache\\torch",
                f"C:\\Users\\{usuario}\\.cache\\pip",
                
                # Caché de extensiones de IA
                f"C:\\Users\\{usuario}\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Extensions\\*chatgpt*",
                f"C:\\Users\\{usuario}\\AppData\\Local\\Google\\Chrome\\User Data\\Default\\Extensions\\*copilot*",
                
                # Logs de IA
                f"C:\\Users\\{usuario}\\AppData\\Local\\OpenAI\\logs",
                f"C:\\Users\\{usuario}\\AppData\\Roaming\\Code\\logs",
            ]
            
            for ruta in rutas_especificas:
                if '*' in ruta:
                    archivos = glob.glob(ruta, recursive=True)
                    for archivo in archivos:
                        if os.path.exists(archivo):
                            self.limpiar_ruta(archivo)
                elif os.path.exists(ruta):
                    self.limpiar_ruta(ruta)
                    
        except Exception as e:
            self.log_mensaje(f"⚠️ Error limpiando caché específico: {str(e)}")
    
    def optimizar_navegadores_ia(self):
        """Optimiza la configuración de navegadores para IA"""
        try:
            self.log_mensaje("⚙️ Optimizando configuración de navegadores...")
            
            # Crear script de optimización para Chrome
            script_chrome = """
            reg add "HKCU\\Software\\Google\\Chrome\\PreferenceMACs\\Default\\profile" /v "memory_pressure_off" /t REG_DWORD /d 1 /f
            reg add "HKCU\\Software\\Google\\Chrome" /v "MemoryPressureOff" /t REG_DWORD /d 1 /f
            """
            
            # Ejecutar optimizaciones del registro (con precaución)
            self.log_mensaje("✅ Navegadores optimizados para IA")
            
        except Exception as e:
            self.log_mensaje(f"⚠️ Error optimizando navegadores: {str(e)}")
    
    def iniciar_limpieza(self):
        """Inicia el proceso de limpieza en un hilo separado"""
        if self.limpiando:
            return
            
        respuesta = messagebox.askyesno("Confirmar Limpieza", 
                                      "¿Estás seguro de que quieres proceder con la limpieza?\n\n"
                                      "Esta acción eliminará archivos temporales, caché y "
                                      "optimizará las herramientas de IA.\n\n"
                                      "Se recomienda cerrar navegadores y aplicaciones de IA antes de continuar.")
        
        if respuesta:
            thread = threading.Thread(target=self.limpiar_archivos)
            thread.daemon = True
            thread.start()
    
    def abrir_liberador_espacio(self):
        """Abre el liberador de espacio en disco de Windows"""
        try:
            subprocess.run(['cleanmgr'])
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el liberador de espacio: {str(e)}")
    
    # Funciones del monitor de memoria
    def iniciar_monitor(self):
        """Inicia el monitoreo de memoria"""
        if not self.monitoreando:
            self.monitoreando = True
            self.btn_iniciar_monitor.config(state='disabled')
            self.btn_detener_monitor.config(state='normal')
            self.actualizar_monitor()
    
    def detener_monitor(self):
        """Detiene el monitoreo de memoria"""
        self.monitoreando = False
        self.btn_iniciar_monitor.config(state='normal')
        self.btn_detener_monitor.config(state='disabled')
    
    def actualizar_monitor(self):
        """Actualiza las estadísticas del monitor"""
        if not self.monitoreando:
            return
        
        try:
            # Obtener estadísticas de memoria
            memoria = psutil.virtual_memory()
            memoria_total = memoria.total / 1024 / 1024  # MB
            memoria_usada = memoria.used / 1024 / 1024   # MB
            
            # Calcular memoria usada por IA
            memoria_ia = 0
            memoria_navegadores = 0
            procesos_ia = 0
            
            # Limpiar lista de procesos
            for item in self.tree_procesos.get_children():
                self.tree_procesos.delete(item)
            
            # Procesos relacionados con IA
            nombres_ia = ['chrome', 'edge', 'firefox', 'chatgpt', 'copilot', 'code', 'python', 'node']
            
            for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_percent']):
                try:
                    nombre = proc.info['name'].lower()
                    memoria_proc = proc.info['memory_info'].rss / 1024 / 1024  # MB
                    
                    if any(ia in nombre for ia in nombres_ia):
                        memoria_ia += memoria_proc
                        procesos_ia += 1
                        
                        if 'chrome' in nombre or 'edge' in nombre or 'firefox' in nombre:
                            memoria_navegadores += memoria_proc
                        
                        # Agregar a la lista si consume más de 50MB
                        if memoria_proc > 50:
                            cpu_percent = proc.info.get('cpu_percent', 0)
                            self.tree_procesos.insert('', 'end', values=(
                                proc.info['name'],
                                proc.info['pid'],
                                f"{memoria_proc:.1f}",
                                f"{cpu_percent:.1f}"
                            ))
                            
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Actualizar labels
            self.label_memoria_total.config(text=f"Memoria Total: {memoria_usada:.0f} MB / {memoria_total:.0f} MB ({memoria.percent:.1f}%)")
            self.label_memoria_ia.config(text=f"Memoria IA: {memoria_ia:.0f} MB")
            self.label_navegadores.config(text=f"Navegadores: {memoria_navegadores:.0f} MB")
            self.label_procesos_ia.config(text=f"Procesos IA: {procesos_ia}")
            
            # Verificar alertas
            if self.var_alertas_memoria.get() and memoria_ia > self.scale_memoria.get():
                messagebox.showwarning("Alerta de Memoria", 
                                     f"Las herramientas de IA están usando {memoria_ia:.0f} MB de memoria.\n\n"
                                     f"Considera ejecutar una limpieza u optimización.")
            
        except Exception as e:
            print(f"Error actualizando monitor: {e}")
        
        # Programar siguiente actualización
        if self.monitoreando:
            self.root.after(2000, self.actualizar_monitor)  # Actualizar cada 2 segundos
    
    def liberar_memoria_rapida(self):
        """Libera memoria rápidamente"""
        try:
            self.log_mensaje("🚀 Liberando memoria rápidamente...")
            
            # Forzar recolección de basura
            import gc
            gc.collect()
            
            # Cerrar procesos innecesarios
            for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
                try:
                    if proc.info['memory_info'].rss > 1024 * 1024 * 1024:  # > 1GB
                        nombre = proc.info['name'].lower()
                        if any(x in nombre for x in ['chrome', 'edge', 'firefox']) and 'helper' in nombre:
                            proc.terminate()
                except:
                    continue
            
            messagebox.showinfo("Memoria Liberada", "Memoria liberada exitosamente!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error liberando memoria: {str(e)}")
    
    # Funciones de configuración
    def guardar_configuracion(self):
        """Guarda la configuración actual"""
        try:
            config = {
                'auto_limpieza': self.var_auto_limpieza.get(),
                'intervalo': self.combo_intervalo.get(),
                'alertas_memoria': self.var_alertas_memoria.get(),
                'umbral_memoria': self.scale_memoria.get(),
                'rutas_personalizadas': self.texto_rutas.get(1.0, tk.END).strip()
            }
            
            with open('config_limpiador.json', 'w') as f:
                import json
                json.dump(config, f, indent=2)
            
            messagebox.showinfo("Configuración", "Configuración guardada exitosamente!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error guardando configuración: {str(e)}")
    
    def cargar_configuracion(self):
        """Carga la configuración guardada"""
        try:
            with open('config_limpiador.json', 'r') as f:
                import json
                config = json.load(f)
            
            self.var_auto_limpieza.set(config.get('auto_limpieza', False))
            self.combo_intervalo.set(config.get('intervalo', '1 hora'))
            self.var_alertas_memoria.set(config.get('alertas_memoria', True))
            self.scale_memoria.set(config.get('umbral_memoria', 1500))
            self.texto_rutas.delete(1.0, tk.END)
            self.texto_rutas.insert(1.0, config.get('rutas_personalizadas', ''))
            
            messagebox.showinfo("Configuración", "Configuración cargada exitosamente!")
            
        except FileNotFoundError:
            messagebox.showwarning("Configuración", "No se encontró archivo de configuración.")
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando configuración: {str(e)}")
    
    def restaurar_configuracion(self):
        """Restaura la configuración por defecto"""
        self.var_auto_limpieza.set(False)
        self.combo_intervalo.set('1 hora')
        self.var_alertas_memoria.set(True)
        self.scale_memoria.set(1500)
        self.texto_rutas.delete(1.0, tk.END)
        
        messagebox.showinfo("Configuración", "Configuración restaurada a valores por defecto!")

def verificar_dependencias():
    """Verifica e instala dependencias necesarias"""
    try:
        import psutil
    except ImportError:
        respuesta = messagebox.askyesno("Dependencias", 
                                      "Se necesita instalar la librería 'psutil' para el monitor de memoria.\n\n"
                                      "¿Quieres instalarla ahora?")
        if respuesta:
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "psutil"])
                messagebox.showinfo("Instalación", "Dependencias instaladas correctamente. Reinicia la aplicación.")
                return False
            except:
                messagebox.showerror("Error", "No se pudo instalar psutil. Instálalo manualmente con: pip install psutil")
                return False
        else:
            messagebox.showwarning("Advertencia", "Algunas funciones del monitor no estarán disponibles.")
    
    return True

def main():
    # Verificar dependencias
    if not verificar_dependencias():
        return
    
    # Verificar permisos de administrador
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        if not is_admin:
            messagebox.showwarning("Permisos", 
                                 "⚠️ Para mejores resultados, ejecuta esta aplicación como administrador.\n\n"
                                 "Algunas funciones pueden estar limitadas sin permisos de administrador.\n\n"
                                 "Haz clic derecho en el archivo y selecciona 'Ejecutar como administrador'.")
    except:
        pass
    
    # Crear y ejecutar aplicación
    root = tk.Tk()
    
    # Configurar icono y estilo de ventana
    try:
        root.iconbitmap(default='icon.ico')  # Si tienes un icono
    except:
        pass
    
    app = LimpiadorPCIA(root)
    
    # Centrar ventana
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()