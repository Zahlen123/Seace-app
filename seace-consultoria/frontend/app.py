"""
Aplicación web Flask para visualizar y gestionar procesos del SEACE
"""

from flask import Flask, render_template, request, jsonify, send_file
import sys
import os

# Agregar ruta al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scraper.seace_scraper import SeaceScraper
from database.db_manager import DatabaseManager
from exports.pdf_generator import ReporteEjecutivoPDF
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'seace-consultoria-secret-key-2024'

# Inicializar componentes
scraper = SeaceScraper()
db = DatabaseManager('database/seace_procesos.db')
pdf_generator = ReporteEjecutivoPDF()


@app.route('/')
def index():
    """Página principal con dashboard"""
    stats = db.obtener_estadisticas()
    return render_template('index.html', stats=stats)


@app.route('/procesos')
def listar_procesos():
    """Lista todos los procesos con filtros"""
    # Obtener parámetros de filtro
    estado = request.args.get('estado')
    tipo = request.args.get('tipo')
    monto_min = request.args.get('monto_min', type=float)
    monto_max = request.args.get('monto_max', type=float)
    
    procesos = db.obtener_procesos(
        estado=estado,
        tipo_proceso=tipo,
        monto_min=monto_min,
        monto_max=monto_max,
        limit=100
    )
    
    return render_template('procesos.html', procesos=procesos, filtros=request.args)


@app.route('/api/procesos')
def api_procesos():
    """API para obtener procesos en formato JSON"""
    estado = request.args.get('estado')
    tipo = request.args.get('tipo')
    monto_min = request.args.get('monto_min', type=float)
    monto_max = request.args.get('monto_max', type=float)
    limit = request.args.get('limit', 100, type=int)
    
    procesos = db.obtener_procesos(
        estado=estado,
        tipo_proceso=tipo,
        monto_min=monto_min,
        monto_max=monto_max,
        limit=limit
    )
    
    # Convertir fechas a string
    for proc in procesos:
        if isinstance(proc.get('fecha_publicacion'), datetime):
            proc['fecha_publicacion'] = proc['fecha_publicacion'].strftime('%Y-%m-%d')
    
    return jsonify({
        'success': True,
        'data': procesos,
        'total': len(procesos)
    })


@app.route('/api/actualizar', methods=['POST'])
def actualizar_procesos():
    """Endpoint para actualizar procesos desde SEACE"""
    try:
        dias = request.json.get('dias', 30) if request.is_json else 30
        
        # Ejecutar scraper
        procesos_nuevos = scraper.buscar_consultoria_arquitectura(dias_atras=dias)
        
        # Guardar en base de datos
        nuevos = db.guardar_procesos_lote(procesos_nuevos)
        
        return jsonify({
            'success': True,
            'message': f'Se encontraron {len(procesos_nuevos)} procesos, {nuevos} nuevos',
            'encontrados': len(procesos_nuevos),
            'nuevos': nuevos
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/proceso/<codigo>')
def detalle_proceso(codigo):
    """Detalle de un proceso específico"""
    proceso = db.obtener_proceso_por_codigo(codigo)
    
    if not proceso:
        return "Proceso no encontrado", 404
    
    return render_template('detalle.html', proceso=proceso)


@app.route('/proceso/<codigo>/pdf')
def generar_pdf(codigo):
    """Genera PDF de un proceso específico"""
    proceso = db.obtener_proceso_por_codigo(codigo)
    
    if not proceso:
        return "Proceso no encontrado", 404
    
    # Generar reporte
    output_path = f'exports/reporte_{codigo}.pdf'
    pdf_generator.generar_reporte_proceso(proceso, output_path=output_path)
    
    return send_file(output_path, as_attachment=True)


@app.route('/reporte/multiple', methods=['POST'])
def generar_reporte_multiple():
    """Genera reporte consolidado de múltiples procesos"""
    try:
        codigos = request.json.get('codigos', [])
        
        if not codigos:
            return jsonify({'success': False, 'error': 'No se seleccionaron procesos'}), 400
        
        procesos = []
        for codigo in codigos:
            proceso = db.obtener_proceso_por_codigo(codigo)
            if proceso:
                procesos.append(proceso)
        
        if not procesos:
            return jsonify({'success': False, 'error': 'No se encontraron procesos'}), 404
        
        # Generar reporte
        output_path = 'exports/reporte_consolidado.pdf'
        pdf_generator.generar_reporte_multiple(
            procesos, 
            titulo='Reporte de Procesos SEACE - Consultoría Arquitectura'
        )
        
        return send_file(output_path, as_attachment=True)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/proceso/<codigo>/postular', methods=['POST'])
def marcar_postulado(codigo):
    """Marca un proceso como postulado"""
    try:
        notas = request.json.get('notas', '') if request.is_json else ''
        
        success = db.marcar_postulado(codigo, notas)
        
        if success:
            return jsonify({'success': True, 'message': 'Proceso marcado como postulado'})
        else:
            return jsonify({'success': False, 'error': 'Error al actualizar'}), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/estadisticas')
def estadisticas():
    """Página de estadísticas"""
    stats = db.obtener_estadisticas()
    return render_template('estadisticas.html', stats=stats)


@app.route('/api/estadisticas')
def api_estadisticas():
    """API para obtener estadísticas"""
    stats = db.obtener_estadisticas()
    return jsonify(stats)


if __name__ == '__main__':
    print("=" * 60)
    print("SEACE Consultoría - Sistema de Búsqueda de Licitaciones")
    print("=" * 60)
    print("\nIniciando servidor web...")
    print("Accede a: http://localhost:5000")
    print("\nPara actualizar procesos automáticamente:")
    print("  - Usa el botón 'Actualizar desde SEACE' en la interfaz")
    print("  - O ejecuta: curl -X POST http://localhost:5000/api/actualizar")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
