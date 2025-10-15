"""
Proyecto de Álgebra Lineal Aplicada - Procesamiento de Imágenes
Script de ejecución simplificado

Lanza directamente la interfaz de transformaciones con cálculo de área integrado.
"""

import tkinter as tk
from interfaz_final import InterfazTransformaciones

def main():
    """Función principal - Inicia la interfaz."""
    print("=" * 70)
    print("PROYECTO DE ÁLGEBRA LINEAL APLICADA")
    print("Transformaciones de Imágenes con Cálculo de Área")
    print("=" * 70)
    print()
    print("FUNCIONALIDADES:")
    print("  • Transformaciones de imágenes usando álgebra lineal")
    print("    - Rotación con matrices de transformación")
    print("    - Escalado mediante transformaciones lineales")
    print("    - Conversión a escala de grises")
    print("    - Binarización (blanco y negro)")
    print("    - Ajuste de contraste")
    print()
    print("  • Cálculo de área usando Teorema de Green")
    print("    - Método más preciso validado (0.67% de error)")
    print("    - Detección automática de objetos")
    print("    - Análisis individual y total")
    print()
    print("Iniciando interfaz...")
    print()
    
    root = tk.Tk()
    app = InterfazTransformaciones(root)
    root.mainloop()

if __name__ == "__main__":
    main()
