#!/usr/bin/env python3
"""
Script principal para ejecutar la aplicación SEACE Consultoría
"""

import sys
import os

# Agregar el directorio del proyecto al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from frontend.app import app

if __name__ == '__main__':
    print("=" * 60)
    print("SEACE Consultoría - Sistema de Búsqueda de Licitaciones")
    print("=" * 60)
    print("\nIniciando servidor web...")
    print("Accede a: http://localhost:5000")
    print("\nCaracterísticas:")
    print("  ✓ Búsqueda automática en SEACE")
    print("  ✓ Filtrado por consultoría de arquitectura")
    print("  ✓ Generación de reportes PDF")
    print("  ✓ Seguimiento de postulaciones")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
