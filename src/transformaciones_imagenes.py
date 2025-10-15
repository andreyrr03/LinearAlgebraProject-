"""
Módulo de Transformaciones de Imágenes usando Álgebra Lineal
Proyecto de Procesamiento de Imágenes

Este módulo contiene funciones para aplicar transformaciones geométricas y de intensidad
utilizando operaciones de álgebra lineal sobre imágenes.
"""

import cv2
import numpy as np
from PIL import Image, ImageEnhance
import matplotlib.pyplot as plt
import os

class TransformadorImagenes:
    """
    Clase para aplicar transformaciones geométricas y de intensidad a imágenes
    utilizando operaciones de álgebra lineal.
    """
    
    def __init__(self, ruta_imagen):
        """
        Inicializa el transformador con una imagen.
        
        Args:
            ruta_imagen (str): Ruta a la imagen a procesar
        """
        self.ruta_imagen = ruta_imagen
        self.imagen_original = self.cargar_imagen()
        
    def cargar_imagen(self):
        """Carga la imagen desde el archivo."""
        try:
            # Usamos cv2 para cargar la imagen en formato BGR
            imagen = cv2.imread(self.ruta_imagen)
            if imagen is None:
                raise FileNotFoundError(f"No se pudo cargar la imagen: {self.ruta_imagen}")
            return imagen
        except Exception as e:
            print(f"Error al cargar la imagen: {e}")
            return None
    
    def rotacion(self, angulo_grados):
        """
        Aplica rotación a la imagen usando matrices de transformación.
        
        Transformación de álgebra lineal involucrada:
        - Matriz de rotación 2D: R(θ) = [[cos(θ), -sin(θ)], [sin(θ), cos(θ)]]
        - Transformación afín completa con traslación
        
        Args:
            angulo_grados (float): Ángulo de rotación en grados
            
        Returns:
            numpy.ndarray: Imagen rotada
        """
        if self.imagen_original is None:
            return None
            
        # Convertimos grados a radianes
        angulo_radianes = np.radians(angulo_grados)
        
        # Obtener dimensiones de la imagen
        alto, ancho = self.imagen_original.shape[:2]
        
        # Crear matriz de rotación
        cos_theta = np.cos(angulo_radianes)
        sin_theta = np.sin(angulo_radianes)
        
        # Matriz de rotación: [[cos(θ), -sin(θ)], [sin(θ), cos(θ)]]
        matriz_rotacion = np.array([[cos_theta, -sin_theta],
                                   [sin_theta, cos_theta]], dtype=np.float32)
        
        # Agregar traslación para mantener la imagen centrada
        centro = (ancho // 2, alto // 2)
        matriz_transformacion = np.zeros((2, 3), dtype=np.float32)
        matriz_transformacion[0:2, 0:2] = matriz_rotacion
        matriz_transformacion[:, 2] = np.dot(matriz_rotacion, [-centro[0], -centro[1]]) + centro
        
        # Aplicar transformación usando cv2.warpAffine
        imagen_rotada = cv2.warpAffine(self.imagen_original, matriz_transformacion, (ancho, alto))
        
        return imagen_rotada
    
    def cambio_tamano(self, escala_factor):
        """
        Cambia el tamaño de la imagen usando escalado matricial.
        
        Transformación de álgebra lineal involucrada:
        - Escalado: S(sx, sy) = [[sx, 0], [0, sy]]
        - Transformación lineal de coordenadas: x' = sx * x, y' = sy * y
        
        Args:
            escala_factor (float): Factor de escalado (>1 agranda, <1 reduce)
            
        Returns:
            numpy.ndarray: Imagen redimensionada
        """
        if self.imagen_original is None:
            return None
            
        alto, ancho = self.imagen_original.shape[:2]
        nuevo_ancho = int(ancho * escala_factor)
        nuevo_alto = int(alto * escala_factor)
        
        # Crear matriz de escalado
        matriz_escalado = np.array([[escala_factor, 0],
                                   [0, escala_factor]], dtype=np.float32)
        
        # Crear transformación afín con escalado
        matriz_transformacion = np.zeros((2, 3), dtype=np.float32)
        matriz_transformacion[0:2, 0:2] = matriz_escalado
        
        # Aplicar escalado
        imagen_escalada = cv2.warpAffine(self.imagen_original, matriz_transformacion, 
                                       (nuevo_ancho, nuevo_alto))
        
        return imagen_escalada
    
    def ajuste_contraste(self, factor_contraste):
        """
        Ajusta el contraste de la imagen usando transformación lineal de intensidad.
        
        Transformación de álgebra lineal involucrada:
        - Transformación lineal: I' = a * I + b
        - donde a = factor_contraste, b = (1 - a) * punto_medio
        
        Args:
            factor_contraste (float): Factor de contraste (>1 aumenta, <1 disminuye)
            
        Returns:
            numpy.ndarray: Imagen con contraste ajustado
        """
        if self.imagen_original is None:
            return None
            
        # Convertir a float para cálculos de álgebra lineal
        imagen_float = self.imagen_original.astype(np.float32) / 255.0
        
        # Punto medio para centrar la transformación
        punto_medio = 0.5
        
        # Transformación lineal del contraste: I' = factor * I + (1 - factor) * punto_medio
        imagen_contraste = factor_contraste * imagen_float + (1 - factor_contraste) * punto_medio
        
        # Asegurar que los valores estén en el rango [0, 1]
        imagen_contraste = np.clip(imagen_contraste, 0, 1)
        
        # Convertir de vuelta a uint8
        imagen_resultado = (imagen_contraste * 255).astype(np.uint8)
        
        return imagen_resultado
    
    def convertir_escala_grises(self):
        """
        Convierte la imagen a escala de grises usando combinación lineal de canales.
        
        Transformación de álgebra lineal involucrada:
        - Combinación lineal de canales RGB: Gray = 0.299*R + 0.587*G + 0.114*B
        - Representa un producto escalar entre vectores de pixel y coeficientes
        
        Returns:
            numpy.ndarray: Imagen en escala de grises
        """
        if self.imagen_original is None:
            return None
        # Coeficientes estándar para conversión RGB a escala de grises
        coeficientes = np.array([0.299, 0.587, 0.114])
        
        # Aplicar producto escalar para cada pixel
        imagen_grises = np.dot(self.imagen_original, coeficientes)
        
        return imagen_grises.astype(np.uint8)
    
    def convertir_blanco_negro(self, umbral=128):
        """
        Convierte la imagen a blanco y negro usando umbralización.
        
        Transformación de álgebra lineal involucrada:
        - Función escalón: B(x) = 1 si x ≥ umbral, 0 si x < umbral
        - Operación de vectorización sobre toda la imagen
        
        Args:
            umbral (int): Valor de umbral para la binarización (0-255)
            
        Returns:
            numpy.ndarray: Imagen binaria (blanco y negro)
        """
        if self.imagen_original is None:
            return None
            
        # Primero convertir a escala de grises
        imagen_grises = self.convertir_escala_grises()
        
        # Aplicar umbralización usando álgebra lineal
        imagen_bn = np.where(imagen_grises >= umbral, 255, 0)
        
        return imagen_bn.astype(np.uint8)
    
    def mostrar_resultados(self, resultados, titulos, guardar=True):
        """
        Muestra los resultados de las transformaciones.
        
        Args:
            resultados (list): Lista de imágenes resultado
            titulos (list): Lista de títulos para cada imagen
            guardar (bool): Si guardar las imágenes en archivo
        """
        n_imagenes = len(resultados)
        fig, axes = plt.subplots(1, n_imagenes, figsize=(5*n_imagenes, 5))
        
        if n_imagenes == 1:
            axes = [axes]
        
        for i, (imagen, titulo) in enumerate(zip(resultados, titulos)):
            if len(imagen.shape) == 3:  # Imagen a color
                axes[i].imshow(cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB))
            else:  # Imagen en escala de grises o binaria
                axes[i].imshow(imagen, cmap='gray')
            
            axes[i].set_title(titulo)
            axes[i].axis('off')
            
            if guardar:
                nombre_archivo = f"{titulo.lower().replace(' ', '_').replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')}.png"
                cv2.imwrite(nombre_archivo, imagen)
                print(f"Imagen guardada: {nombre_archivo}")
        
        plt.tight_layout()
        plt.show()
    
    def procesar_todas_transformaciones(self):
        """Aplica todas las transformaciones y muestra los resultados."""
        if self.imagen_original is None:
            print("Error: No se pudo cargar la imagen original")
            return
        
        # Crear directorio para resultados
        os.makedirs("resultados_transformaciones", exist_ok=True)
        
        print("Aplicando transformaciones de álgebra lineal...")
        
        # Aplicar transformaciones
        imagen_original_rgb = cv2.cvtColor(self.imagen_original, cv2.COLOR_BGR2RGB)
        imagen_rotada_30 = self.rotacion(30)
        imagen_escalada = self.cambio_tamano(1.5)
        imagen_contraste_alto = self.ajuste_contraste(2.0)
        imagen_escala_grises = self.convertir_escala_grises()
        imagen_blanco_negro = self.convertir_blanco_negro(128)
        
        # Preparar resultados y títulos
        resultados = [
            imagen_original_rgb,
            imagen_rotada_30,
            imagen_escalada,
            imagen_contraste_alto,
            cv2.cvtColor(imagen_escala_grises, cv2.COLOR_GRAY2BGR),
            cv2.cvtColor(imagen_blanco_negro, cv2.COLOR_GRAY2BGR)
        ]
        
        titulos = [
            "Imagen Original",
            "Rotación 30°",
            "Escalado 1.5x",
            "Contraste Alto",
            "Escala de Grises",
            "Binarización"
        ]
        
        # Mostrar resultados
        self.mostrar_resultados(resultados, titulos)

def ejemplo_uso():
    """Función de ejemplo para demostrar el uso del transformador."""
    # Ruta de imagen de ejemplo (reemplazar con una imagen real)
    ruta_ejemplo = "imagen_prueba.jpg"
    
    if os.path.exists(ruta_ejemplo):
        transformador = TransformadorImagenes(ruta_ejemplo)
        transformador.procesar_todas_transformaciones()
    else:
        print(f"Imagen de ejemplo no encontrada: {ruta_ejemplo}")
        print("Por favor, coloca una imagen llamada 'imagen_prueba.jpg' en el directorio del proyecto")

if __name__ == "__main__":
    ejemplo_uso()
