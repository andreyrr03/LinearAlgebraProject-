"""
Módulo para Cálculo de Área de Objetos usando Álgebra Lineal
Proyecto de Procesamiento de Imágenes

Este módulo implementa algoritmos para identificar objetos y calcular su área
utilizando conceptos de álgebra lineal como análisis de componentes conectados,
transformaciones morfológicas y cálculo de superficies.
"""

import cv2
import numpy as np
from scipy import ndimage
import matplotlib.pyplot as plt


class CalculadoraArea:
    """
    Clase para calcular el área de objetos en imágenes usando álgebra lineal.
    """
    
    def __init__(self):
        """Inicializa la calculadora de área."""
        self.imagen_procesada = None
        self.objetos_detectados = []
        self.areas_calculadas = []
        
    def preprocesar_imagen(self, imagen):
        """
        Preprocesa la imagen para la detección de objetos.
        
        Args:
            imagen (numpy.ndarray): Imagen de entrada (puede ser color o escala de grises)
            
        Returns:
            numpy.ndarray: Imagen preprocesada para análisis
        """
        try:
            # Validar imagen de entrada
            if imagen is None:
                raise ValueError("Imagen es None")
            
            if imagen.size == 0:
                raise ValueError("Imagen está vacía")
            
            if not isinstance(imagen, np.ndarray):
                imagen = np.array(imagen)
            
            # Validar dimensiones mínimas
            if len(imagen.shape) < 2:
                raise ValueError("Imagen debe tener al menos 2 dimensiones")
            
            altura, ancho = imagen.shape[:2]
            if altura < 2 or ancho < 2:
                raise ValueError(f"Imagen muy pequeña ({altura}x{ancho})")
            
            # Si la imagen es a color, convertir a escala de grises
            if len(imagen.shape) == 3:
                if imagen.shape[2] == 3:  # BGR
                    imagen_gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
                elif imagen.shape[2] == 4:  # BGRA
                    imagen_gris = cv2.cvtColor(imagen, cv2.COLOR_BGRA2GRAY)
                else:
                    imagen_gris = imagen[:, :, 0]  # Tomar el primer canal
            else:
                imagen_gris = imagen.copy()
            
            # Asegurar que el tipo de datos sea uint8
            if imagen_gris.dtype != np.uint8:
                imagen_gris = np.clip(imagen_gris, 0, 255).astype(np.uint8)
            
            # Si no es binaria, aplicar umbralización
            if not self._es_imagen_binaria(imagen_gris):
                # Usar umbralización de Otsu para mejor resultado
                _, imagen_binaria = cv2.threshold(imagen_gris, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                
                # Detectar si el fondo es claro u oscuro
                valor_promedio = np.mean(imagen_gris)
                
                # Si el fondo es claro (>127), invertir para que objetos sean blancos
                if valor_promedio > 127:
                    imagen_binaria = cv2.bitwise_not(imagen_binaria)
            else:
                imagen_binaria = imagen_gris.copy()
            
            # Aplicar operaciones morfológicas para limpiar la imagen
            kernel = np.ones((3,3), np.uint8)
            imagen_limpia = cv2.morphologyEx(imagen_binaria, cv2.MORPH_CLOSE, kernel)
            imagen_limpia = cv2.morphologyEx(imagen_limpia, cv2.MORPH_OPEN, kernel)
            
            return imagen_limpia
            
        except Exception as e:
            print(f"Error en preprocesar_imagen: {e}")
            # Fallback más robusto
            try:
                if imagen is not None and imagen.size > 0:
                    if len(imagen.shape) == 3:
                        gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
                    else:
                        gris = imagen.copy()
                    
                    if gris.dtype != np.uint8:
                        gris = np.clip(gris, 0, 255).astype(np.uint8)
                    
                    _, binaria = cv2.threshold(gris, 127, 255, cv2.THRESH_BINARY)
                    return binaria
                else:
                    # Crear imagen de fallback
                    return np.zeros((100, 100), dtype=np.uint8)
            except:
                # Fallback absoluto
                return np.zeros((100, 100), dtype=np.uint8)
    
    def _es_imagen_binaria(self, imagen):
        """
        Verifica si una imagen es binaria (solo valores 0 y 255).
        
        Args:
            imagen (numpy.ndarray): Imagen a verificar
            
        Returns:
            bool: True si la imagen es binaria
        """
        valores_unicos = np.unique(imagen)
        return len(valores_unicos) <= 2 and np.all(np.isin(valores_unicos, [0, 255]))
    
    def detectar_objetos(self, imagen_preprocesada):
        """
        Detecta objetos en la imagen usando análisis de componentes conectados.
        
        Conceptos de álgebra lineal utilizados:
        - Análisis de componentes conectados usando teoría de grafos
        - Transformaciones morfológicas usando operaciones de convolución
        - Algoritmo de etiquetado basado en equivalencias de matrices
        
        Args:
            imagen_preprocesada (numpy.ndarray): Imagen binaria preprocesada
            
        Returns:
            tuple: (componentes_etiquetados, num_componentes)
        """
        try:
            # Validar imagen de entrada
            if imagen_preprocesada is None:
                raise ValueError("Imagen de entrada es None")
            
            if imagen_preprocesada.size == 0:
                raise ValueError("Imagen de entrada está vacía")
            
            if not isinstance(imagen_preprocesada, np.ndarray):
                imagen_preprocesada = np.array(imagen_preprocesada)
            
            # Asegurar que la imagen sea binaria
            if len(imagen_preprocesada.shape) == 3:
                imagen_preprocesada = cv2.cvtColor(imagen_preprocesada, cv2.COLOR_BGR2GRAY)
            
            # Validar dimensiones mínimas
            altura, ancho = imagen_preprocesada.shape[:2]
            if altura < 2 or ancho < 2:
                print(f"Advertencia: Imagen muy pequeña ({altura}x{ancho})")
                componentes_fallback = np.zeros_like(imagen_preprocesada)
                return componentes_fallback, 1
            
            # Normalizar valores a 0 y 255
            imagen_binaria = np.zeros_like(imagen_preprocesada)
            imagen_binaria[imagen_preprocesada > 128] = 255
            
            # Aplicar operaciones morfológicas para limpiar la imagen
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            imagen_binaria = cv2.morphologyEx(imagen_binaria, cv2.MORPH_CLOSE, kernel)
            imagen_binaria = cv2.morphologyEx(imagen_binaria, cv2.MORPH_OPEN, kernel)
            
            # Análisis de componentes conectados usando algoritmo robusto
            num_componentes, componentes_etiquetados = cv2.connectedComponents(imagen_binaria, connectivity=8)
            
            self.imagen_procesada = componentes_etiquetados
            
            return componentes_etiquetados, num_componentes
            
        except Exception as e:
            print(f"Error en detectar_objetos: {e}")
            # Fallback: crear imagen simple con un solo componente
            try:
                componentes_fallback = np.zeros_like(imagen_preprocesada, dtype=np.int32)
                return componentes_fallback, 1
            except:
                # Fallback absoluto
                componentes_fallback = np.zeros((100, 100), dtype=np.int32)
                return componentes_fallback, 1
    
    def calcular_area_green_theorem(self, componentes_etiquetados, etiqueta_objeto):
        """
        Calcula el área usando el teorema de Green (aproximación por contorno).
        """
        try:
            mascara_objeto = (componentes_etiquetados == etiqueta_objeto).astype(np.uint8)
            if np.sum(mascara_objeto) == 0:
                return 0.0
            
            contornos, _ = cv2.findContours(mascara_objeto, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if not contornos:
                return 0.0
            
            contorno_principal = max(contornos, key=cv2.contourArea)
            if len(contorno_principal) < 3:
                return 0.0
            
            puntos_contorno = contorno_principal[:, 0, :]
            n_puntos = len(puntos_contorno)
            
            suma_green = 0
            for i in range(n_puntos):
                x_actual = puntos_contorno[i][0]
                y_actual = puntos_contorno[i][1]
                x_siguiente = puntos_contorno[(i + 1) % n_puntos][0]
                y_siguiente = puntos_contorno[(i + 1) % n_puntos][1]
                suma_green += x_actual * y_siguiente - x_siguiente * y_actual
            
            area_green = abs(suma_green) / 2.0
            return area_green
            
        except Exception as e:
            print(f"Error en calcular_area_green_theorem: {e}")
            return 0.0

    def clasificar_forma(self, componentes_etiquetados, etiqueta_objeto):
        """
        Clasifica la forma geométrica del objeto detectado.
        """
        try:
            mascara_objeto = (componentes_etiquetados == etiqueta_objeto).astype(np.uint8) * 255
            contornos, _ = cv2.findContours(mascara_objeto, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if len(contornos) == 0:
                return {'tipo': 'Desconocido', 'confianza': 0, 'vertices': 0}
            
            contorno = contornos[0]
            area = cv2.contourArea(contorno)
            perimetro = cv2.arcLength(contorno, True)
            
            if perimetro == 0:
                return {'tipo': 'Desconocido', 'confianza': 0, 'vertices': 0}
            
            circularidad = 4 * np.pi * area / (perimetro * perimetro)
            epsilon = 0.02 * perimetro
            approx = cv2.approxPolyDP(contorno, epsilon, True)
            num_vertices = len(approx)
            
            tipo_forma = 'Desconocido'
            confianza = 0
            emoji = '❓'
            
            if num_vertices == 3:
                tipo_forma = 'Triángulo'
                confianza = 90
                emoji = '🔺'
            elif num_vertices == 4:
                x, y, w, h = cv2.boundingRect(contorno)
                relacion_aspecto = float(w) / h if h > 0 else 0
                area_bbox = w * h
                compacidad = area / area_bbox if area_bbox > 0 else 0
                
                if compacidad > 0.88:
                    if 0.9 <= relacion_aspecto <= 1.1:
                        tipo_forma = 'Cuadrado'
                        confianza = 90
                        emoji = '⬛'
                    else:
                        tipo_forma = 'Rectángulo'
                        confianza = 85
                        emoji = '▭'
                elif circularidad > 0.75 and 0.70 <= compacidad <= 0.88:
                    tipo_forma = 'Círculo'
                    confianza = min(circularidad * 100, 100)
                    emoji = '🔴'
                elif 0.9 <= relacion_aspecto <= 1.1:
                    tipo_forma = 'Cuadrado'
                    confianza = 90
                    emoji = '⬛'
                else:
                    tipo_forma = 'Rectángulo'
                    confianza = 85
                    emoji = '▭'
            elif num_vertices == 5 and circularidad < 0.85:
                tipo_forma = 'Pentágono'
                confianza = 80
                emoji = '⬠'
            elif num_vertices == 6 and circularidad < 0.85:
                tipo_forma = 'Hexágono'
                confianza = 80
                emoji = '⬡'
            elif circularidad > 0.85:
                tipo_forma = 'Círculo'
                confianza = min(circularidad * 100, 100)
                emoji = '🔴'
            elif circularidad > 0.75 and num_vertices > 8:
                tipo_forma = 'Círculo'
                confianza = min(circularidad * 95, 95)
                emoji = '🔴'
            elif num_vertices > 6 and num_vertices <= 10:
                tipo_forma = f'Polígono ({num_vertices} lados)'
                confianza = 75
                emoji = '⬢'
            else:
                tipo_forma = 'Forma Irregular'
                confianza = 60
                emoji = '🌀'
            
            return {
                'tipo': tipo_forma, 'emoji': emoji, 'confianza': confianza,
                'vertices': num_vertices, 'circularidad': circularidad,
                'area': area, 'perimetro': perimetro
            }
        except Exception as e:
            print(f"Error clasificando forma: {e}")
            return {'tipo': 'Desconocido', 'emoji': '❓', 'confianza': 0, 'vertices': 0}

    def analizar_imagen(self, imagen):
        """
        Analiza imagen usando solo Teorema de Green (método simplificado para interfaz).
        
        Args:
            imagen (numpy.ndarray): Imagen de entrada
            
        Returns:
            dict: Resultados del análisis con Teorema de Green
        """
        try:
            # Preprocesar imagen
            imagen_binaria = self.preprocesar_imagen(imagen)
            
            if imagen_binaria is None:
                return {
                    'exito': False,
                    'error': 'No se pudo procesar la imagen',
                    'area_total': 0,
                    'numero_objetos': 0,
                    'areas_individuales': []
                }
            
            # Detectar objetos
            componentes_etiquetados, num_componentes = self.detectar_objetos(imagen_binaria)
            
            if num_componentes <= 1:
                return {
                    'exito': True,
                    'imagen_binaria': imagen_binaria,
                    'area_total': 0,
                    'numero_objetos': 0,
                    'objeto_principal': None
                }
            
            # Encontrar el objeto MÁS GRANDE (figura principal)
            # Según el enunciado: debe identificar LA FIGURA u objeto presente (singular)
            objeto_mas_grande = None
            area_maxima = 0
            etiqueta_principal = None
            
            for etiqueta in range(1, num_componentes):
                try:
                    area = self.calcular_area_green_theorem(componentes_etiquetados, etiqueta)
                    if area > area_maxima:
                        area_maxima = area
                        etiqueta_principal = etiqueta
                        objeto_mas_grande = area
                except Exception as e:
                    print(f"Error calculando área del objeto {etiqueta}: {e}")
                    continue
            
            # Si encontramos el objeto principal, clasificarlo
            if etiqueta_principal is not None and area_maxima >= 100:  # Filtrar ruido muy pequeño
                forma_info = self.clasificar_forma(componentes_etiquetados, etiqueta_principal)
                
                objeto_principal = {
                    'etiqueta': etiqueta_principal,
                    'area': area_maxima,
                    'tipo': forma_info['tipo'],
                    'emoji': forma_info['emoji'],
                    'confianza': forma_info['confianza'],
                    'vertices': forma_info['vertices'],
                    'circularidad': forma_info.get('circularidad', 0),
                    'perimetro': forma_info.get('perimetro', 0)
                }
                
                return {
                    'exito': True,
                    'imagen_binaria': imagen_binaria,
                    'componentes_etiquetados': componentes_etiquetados,
                    'area_total': area_maxima,
                    'numero_objetos': 1,
                    'objeto_principal': objeto_principal
                }
            else:
                return {
                    'exito': False,
                    'error': 'No se detectó ninguna figura principal',
                    'imagen_binaria': imagen_binaria,
                    'area_total': 0,
                    'numero_objetos': 0,
                    'objeto_principal': None
                }
            
        except Exception as e:
            return {
                'exito': False,
                'error': str(e),
                'area_total': 0,
                'numero_objetos': 0,
                'areas_individuales': []
            }