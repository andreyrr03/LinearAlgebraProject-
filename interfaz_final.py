"""
Interfaz Simplificada - Transformaciones con Cálculo de Área Integrado
Proyecto Álgebra Lineal Aplicada
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk
import os
from src.transformaciones_imagenes import TransformadorImagenes
from src.calculadora_area import CalculadoraArea

class InterfazTransformaciones:
    """Interfaz para transformaciones de imágenes con cálculo de área."""
    
    def __init__(self, root):
        """Inicializa la interfaz."""
        self.root = root
        self.root.title("Proyecto Álgebra Lineal - Transformaciones de Imágenes")
        self.root.geometry("1400x900")
        self.root.configure(bg='#2c3e50')
        
        # Datos de imágenes (3 slots)
        self.imagenes = [None, None, None]
        self.imagenes_cargadas = ["Sin cargar", "Sin cargar", "Sin cargar"]
        self.rutas_imagenes = [None, None, None]
        self.transformadores = [None, None, None]
        
        # Calculadora de área
        self.calculadora_area = CalculadoraArea()
        
        # Variables de control
        self.imagen_seleccionada = tk.IntVar(value=0)
        self.transformacion_seleccionada = tk.StringVar(value="rotacion")
        self.parametro_value = tk.DoubleVar(value=45.0)
        
        # Referencias a widgets
        self.canvas_resultado = None
        self.frame_parametros = None
        self.label_parametro = None
        self.entry_parametro = None
        
        # Colores
        self.colores = {
            'fondo': '#2c3e50',
            'secundario': '#34495e',
            'azul': '#3498db',
            'verde': '#27ae60',
            'rojo': '#e74c3c',
            'texto': '#ecf0f1'
        }
        
        self.crear_interfaz()
        
    def crear_interfaz(self):
        """Crea la interfaz principal."""
        # Header
        header = tk.Frame(self.root, bg=self.colores['azul'], height=80)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="TRANSFORMACIONES DE IMÁGENES CON ÁLGEBRA LINEAL",
            font=('Arial', 18, 'bold'),
            bg=self.colores['azul'],
            fg='white'
        ).pack(expand=True)
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.colores['fondo'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Panel izquierdo - Controles
        left_panel = tk.LabelFrame(
            main_frame,
            text="CONTROLES",
            font=('Arial', 12, 'bold'),
            bg=self.colores['secundario'],
            fg=self.colores['texto'],
            width=400
        )
        left_panel.pack(side='left', fill='y', padx=(0, 20))
        left_panel.pack_propagate(False)
        
        self.crear_panel_controles(left_panel)
        
        # Panel derecho - Resultado
        right_panel = tk.LabelFrame(
            main_frame,
            text="RESULTADO",
            font=('Arial', 12, 'bold'),
            bg=self.colores['secundario'],
            fg=self.colores['texto']
        )
        right_panel.pack(side='left', fill='both', expand=True)
        
        self.canvas_resultado = tk.Canvas(
            right_panel,
            bg='#1a1a1a',
            highlightthickness=0
        )
        self.canvas_resultado.pack(fill='both', expand=True, padx=10, pady=10)
        
    def crear_panel_controles(self, parent):
        """Crea el panel de controles."""
        # Sección 1: Carga de imágenes
        frame_carga = tk.LabelFrame(
            parent,
            text="1. Cargar Imágenes",
            font=('Arial', 10, 'bold'),
            bg=self.colores['secundario'],
            fg=self.colores['texto']
        )
        frame_carga.pack(fill='x', padx=10, pady=10)
        
        for i in range(3):
            frame_img = tk.Frame(frame_carga, bg=self.colores['secundario'])
            frame_img.pack(fill='x', padx=5, pady=5)
            
            tk.Radiobutton(
                frame_img,
                text=f"Imagen {i+1}:",
                variable=self.imagen_seleccionada,
                value=i,
                font=('Arial', 9),
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                selectcolor=self.colores['azul']
            ).pack(side='left')
            
            btn_cargar = tk.Button(
                frame_img,
                text="Cargar",
                command=lambda idx=i: self.cargar_imagen(idx),
                bg=self.colores['azul'],
                fg='white',
                font=('Arial', 8)
            )
            btn_cargar.pack(side='right')
            
        # Sección 2: Transformaciones
        frame_transform = tk.LabelFrame(
            parent,
            text="2. Seleccionar Transformación",
            font=('Arial', 10, 'bold'),
            bg=self.colores['secundario'],
            fg=self.colores['texto']
        )
        frame_transform.pack(fill='x', padx=10, pady=10)
        
        transformaciones = [
            ("Rotación", "rotacion"),
            ("Escalado", "escalado"),
            ("Escala de Grises", "grises"),
            ("Blanco y Negro", "binario"),
            ("Ajustar Contraste", "contraste")
        ]
        
        for texto, valor in transformaciones:
            tk.Radiobutton(
                frame_transform,
                text=texto,
                variable=self.transformacion_seleccionada,
                value=valor,
                font=('Arial', 9),
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                selectcolor=self.colores['azul'],
                command=self.actualizar_parametros
            ).pack(anchor='w', padx=20, pady=2)
        
        # Sección 3: Parámetros
        self.frame_parametros = tk.LabelFrame(
            parent,
            text="3. Parámetros",
            font=('Arial', 10, 'bold'),
            bg=self.colores['secundario'],
            fg=self.colores['texto']
        )
        self.frame_parametros.pack(fill='x', padx=10, pady=10)
        
        self.actualizar_parametros()
        
        # Botón Aplicar Transformación
        tk.Button(
            parent,
            text="APLICAR TRANSFORMACION",
            command=self.aplicar_transformacion,
            bg=self.colores['verde'],
            fg='white',
            font=('Arial', 12, 'bold'),
            height=2
        ).pack(fill='x', padx=10, pady=20)
        
        # Botón Calcular Área (NUEVO)
        tk.Button(
            parent,
            text="CALCULAR AREA (Teorema de Green)",
            command=self.calcular_area_imagen,
            bg=self.colores['rojo'],
            fg='white',
            font=('Arial', 11, 'bold'),
            height=2
        ).pack(fill='x', padx=10, pady=(0, 10))
        
    def actualizar_parametros(self):
        """Actualiza los parámetros según la transformación seleccionada."""
        # Limpiar frame de parámetros
        for widget in self.frame_parametros.winfo_children():
            widget.destroy()
        
        transformacion = self.transformacion_seleccionada.get()
        
        if transformacion == "rotacion":
            # Etiqueta con valor actual
            self.label_parametro = tk.Label(
                self.frame_parametros,
                text="Ángulo: 45°",
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                font=('Arial', 10, 'bold')
            )
            self.label_parametro.pack(pady=5)
            
            # Slider para ángulo
            self.parametro_value.set(45.0)
            slider = tk.Scale(
                self.frame_parametros,
                from_=0,
                to=360,
                orient='horizontal',
                variable=self.parametro_value,
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                highlightthickness=0,
                command=lambda v: self.label_parametro.config(text=f"Ángulo: {float(v):.0f}°")
            )
            slider.pack(fill='x', padx=20, pady=5)
            
            tk.Label(
                self.frame_parametros,
                text="0° - 360°",
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                font=('Arial', 8, 'italic')
            ).pack()
            
        elif transformacion == "escalado":
            # Etiqueta con valor actual
            self.label_parametro = tk.Label(
                self.frame_parametros,
                text="Factor de escala: 1.5x",
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                font=('Arial', 10, 'bold')
            )
            self.label_parametro.pack(pady=5)
            
            # Slider para escala
            self.parametro_value.set(1.5)
            slider = tk.Scale(
                self.frame_parametros,
                from_=0.1,
                to=3.0,
                resolution=0.1,
                orient='horizontal',
                variable=self.parametro_value,
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                highlightthickness=0,
                command=lambda v: self.label_parametro.config(text=f"Factor de escala: {float(v):.1f}x")
            )
            slider.pack(fill='x', padx=20, pady=5)
            
            tk.Label(
                self.frame_parametros,
                text="0.1x (reducir) - 3.0x (ampliar)",
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                font=('Arial', 8, 'italic')
            ).pack()
            
        elif transformacion == "contraste":
            # Etiqueta con valor actual
            self.label_parametro = tk.Label(
                self.frame_parametros,
                text="Contraste: 1.5x",
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                font=('Arial', 10, 'bold')
            )
            self.label_parametro.pack(pady=5)
            
            # Slider para contraste
            self.parametro_value.set(1.5)
            slider = tk.Scale(
                self.frame_parametros,
                from_=0.5,
                to=3.0,
                resolution=0.1,
                orient='horizontal',
                variable=self.parametro_value,
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                highlightthickness=0,
                command=lambda v: self.label_parametro.config(text=f"Contraste: {float(v):.1f}x")
            )
            slider.pack(fill='x', padx=20, pady=5)
            
            tk.Label(
                self.frame_parametros,
                text="0.5x (bajo) - 3.0x (alto)",
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                font=('Arial', 8, 'italic')
            ).pack()
            
        elif transformacion == "binario":
            # Etiqueta con valor actual
            self.label_parametro = tk.Label(
                self.frame_parametros,
                text="Umbral: 128",
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                font=('Arial', 10, 'bold')
            )
            self.label_parametro.pack(pady=5)
            
            # Slider para umbral
            self.parametro_value.set(128)
            slider = tk.Scale(
                self.frame_parametros,
                from_=0,
                to=255,
                orient='horizontal',
                variable=self.parametro_value,
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                highlightthickness=0,
                command=lambda v: self.label_parametro.config(text=f"Umbral: {int(float(v))}")
            )
            slider.pack(fill='x', padx=20, pady=5)
            
            tk.Label(
                self.frame_parametros,
                text="0 (más blanco) - 255 (más negro)",
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                font=('Arial', 8, 'italic')
            ).pack()
            
        else:
            tk.Label(
                self.frame_parametros,
                text="Sin parámetros adicionales",
                bg=self.colores['secundario'],
                fg=self.colores['texto'],
                font=('Arial', 9, 'italic')
            ).pack(pady=10)
    
    def cargar_imagen(self, indice):
        """Carga una imagen en el slot especificado."""
        ruta = filedialog.askopenfilename(
            title=f"Seleccionar Imagen {indice + 1}",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.bmp"),
                ("Todos", "*.*")
            ]
        )
        
        if ruta:
            try:
                imagen = cv2.imread(ruta)
                if imagen is not None:
                    self.imagenes[indice] = imagen
                    self.imagenes_cargadas[indice] = os.path.basename(ruta)
                    self.rutas_imagenes[indice] = ruta
                    self.transformadores[indice] = TransformadorImagenes(ruta)
                    messagebox.showinfo("Éxito", f"Imagen {indice + 1} cargada correctamente")
                else:
                    messagebox.showerror("Error", "No se pudo cargar la imagen")
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar: {str(e)}")
    
    def aplicar_transformacion(self):
        """Aplica la transformación seleccionada."""
        indice = self.imagen_seleccionada.get()
        
        if self.imagenes[indice] is None:
            messagebox.showwarning("Advertencia", f"Debe cargar una imagen en el slot {indice + 1}")
            return
        
        if self.transformadores[indice] is None:
            messagebox.showerror("Error", "Transformador no inicializado correctamente")
            return
        
        transformacion = self.transformacion_seleccionada.get()
        transformador = self.transformadores[indice]
        
        try:
            if transformacion == "rotacion":
                angulo = self.parametro_value.get()
                resultado = transformador.rotacion(angulo)
                
            elif transformacion == "escalado":
                factor = self.parametro_value.get()
                resultado = transformador.cambio_tamano(factor)
                
            elif transformacion == "grises":
                resultado = transformador.convertir_escala_grises()
                
            elif transformacion == "binario":
                umbral = int(self.parametro_value.get())
                resultado = transformador.convertir_blanco_negro(umbral)
                
            elif transformacion == "contraste":
                factor = self.parametro_value.get()
                resultado = transformador.ajuste_contraste(factor)
            
            if resultado is not None:
                self.mostrar_resultado(resultado)
            else:
                messagebox.showerror("Error", "No se pudo aplicar la transformación")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}")
    
    def calcular_area_imagen(self):
        """Calcula el área de la imagen seleccionada usando Teorema de Green con visualización mejorada."""
        indice = self.imagen_seleccionada.get()
        
        if self.imagenes[indice] is None:
            messagebox.showwarning("Advertencia", f"Debe cargar una imagen en el slot {indice + 1}")
            return
        
        try:
            # Analizar imagen
            resultados = self.calculadora_area.analizar_imagen(self.imagenes[indice])
            
            if not resultados['exito']:
                messagebox.showerror("Error", resultados.get('error', 'Error desconocido'))
                return
            
            # Mostrar solo la imagen binaria limpia (sin etiquetas)
            self.mostrar_resultado(resultados['imagen_binaria'])
            
            # Mostrar resultados con identificación de figuras en ventana separada
            self.mostrar_ventana_resultados(resultados)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al calcular área: {str(e)}")
    
    def mostrar_ventana_resultados(self, resultados):
        """Muestra ventana moderna con resultados del análisis de área."""
        ventana = tk.Toplevel(self.root)
        ventana.title("📊 Resultados del Análisis de Área")
        ventana.geometry("700x600")
        ventana.configure(bg='#2c3e50')
        ventana.resizable(False, False)
        
        # Header
        header = tk.Frame(ventana, bg='#27ae60', height=80)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="RESULTADOS DEL CÁLCULO DE ÁREA",
            font=('Arial', 16, 'bold'),
            bg='#27ae60',
            fg='white'
        ).pack(expand=True)
        
        # Frame principal
        main = tk.Frame(ventana, bg='#34495e')
        main.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Obtener objeto principal
        objeto_principal = resultados.get('objeto_principal')
        
        if objeto_principal:
            # Marco del objeto principal
            objeto_frame = tk.Frame(main, bg='#2c3e50', relief='raised', bd=2)
            objeto_frame.pack(fill='both', expand=True, pady=(0, 15))
            
            tk.Label(
                objeto_frame,
                text="🎯 FIGURA PRINCIPAL DETECTADA",
                font=('Arial', 14, 'bold'),
                bg='#2c3e50',
                fg='#27ae60'
            ).pack(pady=15)
            
            # Información del objeto
            info_frame = tk.Frame(objeto_frame, bg='#2c3e50')
            info_frame.pack(pady=20, padx=30, fill='both', expand=True)
            
            # Tipo de figura (GRANDE Y PROMINENTE)
            tipo_frame = tk.Frame(info_frame, bg='#34495e', relief='raised', bd=3)
            tipo_frame.pack(fill='x', pady=10)
            
            tk.Label(
                tipo_frame,
                text=f"{objeto_principal['emoji']} {objeto_principal['tipo']}",
                font=('Arial', 24, 'bold'),
                bg='#34495e',
                fg='#f39c12',
                pady=20
            ).pack()
            
            # Detalles del cálculo
            detalles_frame = tk.Frame(info_frame, bg='#2c3e50')
            detalles_frame.pack(fill='x', pady=20)
            
            # Área calculada
            area_row = tk.Frame(detalles_frame, bg='#2c3e50')
            area_row.pack(fill='x', pady=8)
            
            tk.Label(
                area_row,
                text="📐 Área:",
                font=('Arial', 14, 'bold'),
                bg='#2c3e50',
                fg='#ecf0f1',
                width=15,
                anchor='w'
            ).pack(side='left', padx=10)
            
            tk.Label(
                area_row,
                text=f"{objeto_principal['area']:.2f} píxeles²",
                font=('Arial', 14, 'bold'),
                bg='#2c3e50',
                fg='#3498db'
            ).pack(side='left', padx=10)
            
            # Método usado
            metodo_row = tk.Frame(detalles_frame, bg='#2c3e50')
            metodo_row.pack(fill='x', pady=8)
            
            tk.Label(
                metodo_row,
                text="🧮 Método:",
                font=('Arial', 12),
                bg='#2c3e50',
                fg='#ecf0f1',
                width=15,
                anchor='w'
            ).pack(side='left', padx=10)
            
            tk.Label(
                metodo_row,
                text="Teorema de Green (Álgebra Lineal)",
                font=('Arial', 12),
                bg='#2c3e50',
                fg='#95a5a6'
            ).pack(side='left', padx=10)
            
            # Vértices (si aplica)
            if objeto_principal.get('vertices', 0) > 0:
                vertices_row = tk.Frame(detalles_frame, bg='#2c3e50')
                vertices_row.pack(fill='x', pady=8)
                
                tk.Label(
                    vertices_row,
                    text="🔷 Vértices:",
                    font=('Arial', 12),
                    bg='#2c3e50',
                    fg='#ecf0f1',
                    width=15,
                    anchor='w'
                ).pack(side='left', padx=10)
                
                tk.Label(
                    vertices_row,
                    text=f"{objeto_principal['vertices']}",
                    font=('Arial', 12),
                    bg='#2c3e50',
                    fg='#95a5a6'
                ).pack(side='left', padx=10)
            
            # Confianza
            if objeto_principal.get('confianza', 0) > 0:
                confianza_row = tk.Frame(detalles_frame, bg='#2c3e50')
                confianza_row.pack(fill='x', pady=8)
                
                tk.Label(
                    confianza_row,
                    text="✓ Confianza:",
                    font=('Arial', 12),
                    bg='#2c3e50',
                    fg='#ecf0f1',
                    width=15,
                    anchor='w'
                ).pack(side='left', padx=10)
                
                tk.Label(
                    confianza_row,
                    text=f"{objeto_principal['confianza']:.1f}%",
                    font=('Arial', 12),
                    bg='#2c3e50',
                    fg='#2ecc71'
                ).pack(side='left', padx=10)
        else:
            # No se detectó objeto
            error_frame = tk.Frame(main, bg='#e74c3c', relief='raised', bd=2)
            error_frame.pack(fill='both', expand=True, pady=(0, 15))
            
            tk.Label(
                error_frame,
                text="⚠️ NO SE DETECTÓ NINGUNA FIGURA PRINCIPAL",
                font=('Arial', 14, 'bold'),
                bg='#e74c3c',
                fg='white',
                pady=30
            ).pack()
        
        # Botones
        botones_frame = tk.Frame(main, bg='#34495e')
        botones_frame.pack(fill='x', pady=(10, 0))
        
        tk.Button(
            botones_frame,
            text="💾 Exportar Resultados",
            font=('Arial', 11, 'bold'),
            bg='#3498db',
            fg='white',
            relief='flat',
            padx=20,
            pady=10,
            cursor='hand2',
            command=lambda: self.exportar_resultados(resultados)
        ).pack(side='left', padx=(0, 10))
        
        tk.Button(
            botones_frame,
            text="✖ Cerrar",
            font=('Arial', 11, 'bold'),
            bg='#95a5a6',
            fg='white',
            relief='flat',
            padx=20,
            pady=10,
            cursor='hand2',
            command=ventana.destroy
        ).pack(side='left')
    
    def crear_fila_info(self, parent, etiqueta, valor, fila):
        """Crea una fila de información en el resumen."""
        row_frame = tk.Frame(parent, bg='#2c3e50')
        row_frame.grid(row=fila, column=0, sticky='ew', pady=5)
        parent.columnconfigure(0, weight=1)
        
        tk.Label(
            row_frame,
            text=etiqueta,
            font=('Arial', 11, 'bold'),
            bg='#2c3e50',
            fg='#95a5a6',
            anchor='w',
            width=20
        ).pack(side='left', padx=(0, 10))
        
        tk.Label(
            row_frame,
            text=valor,
            font=('Arial', 11),
            bg='#2c3e50',
            fg='#ecf0f1',
            anchor='w'
        ).pack(side='left')
    
    def exportar_resultados(self, resultados):
        """Exporta los resultados a un archivo de texto."""
        try:
            archivo = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Archivo de texto", "*.txt"), ("Todos los archivos", "*.*")],
                title="Guardar resultados"
            )
            
            if archivo:
                with open(archivo, 'w', encoding='utf-8') as f:
                    f.write("=" * 60 + "\n")
                    f.write("RESULTADOS DEL ANÁLISIS DE ÁREA\n")
                    f.write("Proyecto Álgebra Lineal - Transformaciones de Imágenes\n")
                    f.write("=" * 60 + "\n\n")
                    
                    f.write(f"Método utilizado: Teorema de Green\n\n")
                    
                    objeto_principal = resultados.get('objeto_principal')
                    
                    if objeto_principal:
                        f.write("🎯 FIGURA PRINCIPAL DETECTADA\n")
                        f.write("-" * 60 + "\n\n")
                        f.write(f"Tipo de figura: {objeto_principal['tipo']}\n")
                        f.write(f"Área calculada: {objeto_principal['area']:.2f} píxeles²\n")
                        
                        if objeto_principal.get('vertices', 0) > 0:
                            f.write(f"Vértices: {objeto_principal['vertices']}\n")
                        
                        if objeto_principal.get('confianza', 0) > 0:
                            f.write(f"Confianza: {objeto_principal['confianza']:.1f}%\n")
                        
                        if objeto_principal.get('perimetro', 0) > 0:
                            f.write(f"Perímetro: {objeto_principal['perimetro']:.2f} píxeles\n")
                        
                        if objeto_principal.get('circularidad', 0) > 0:
                            f.write(f"Circularidad: {objeto_principal['circularidad']:.3f}\n")
                    else:
                        f.write("⚠️ NO SE DETECTÓ NINGUNA FIGURA PRINCIPAL\n")
                        
                        f.write("-" * 60 + "\n")
                
                messagebox.showinfo("Éxito", f"Resultados guardados en:\n{archivo}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")

    
    def mostrar_resultado(self, imagen):
        """Muestra la imagen resultado en el canvas."""
        self.canvas_resultado.delete("all")
        
        # Obtener dimensiones del canvas
        self.canvas_resultado.update()
        canvas_width = self.canvas_resultado.winfo_width()
        canvas_height = self.canvas_resultado.winfo_height()
        
        if canvas_width <= 1:
            canvas_width = 800
        if canvas_height <= 1:
            canvas_height = 600
        
        # Calcular escala
        alto, ancho = imagen.shape[:2]
        factor_w = (canvas_width - 40) / ancho
        factor_h = (canvas_height - 40) / alto
        factor = min(factor_w, factor_h, 1.0)
        
        nuevo_ancho = max(1, int(ancho * factor))
        nuevo_alto = max(1, int(alto * factor))
        
        # Redimensionar
        try:
            imagen_scaled = cv2.resize(imagen, (nuevo_ancho, nuevo_alto))
        except:
            imagen_scaled = imagen
        
        # Convertir para Tkinter
        if len(imagen_scaled.shape) == 3:
            imagen_rgb = cv2.cvtColor(imagen_scaled, cv2.COLOR_BGR2RGB)
        else:
            imagen_rgb = cv2.cvtColor(imagen_scaled, cv2.COLOR_GRAY2RGB)
        
        imagen_pil = Image.fromarray(imagen_rgb)
        imagen_tk = ImageTk.PhotoImage(imagen_pil)
        
        # Mostrar en canvas
        self.canvas_resultado.image = imagen_tk
        self.canvas_resultado.create_image(
            canvas_width // 2,
            canvas_height // 2,
            image=imagen_tk,
            anchor='center'
        )

def main():
    """Función principal."""
    root = tk.Tk()
    app = InterfazTransformaciones(root)
    root.mainloop()

if __name__ == "__main__":
    main()
