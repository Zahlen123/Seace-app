"""
Módulo de gestión de base de datos para almacenar procesos del SEACE
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import json


class DatabaseManager:
    """Gestiona el almacenamiento y recuperación de procesos del SEACE"""
    
    def __init__(self, db_path: str = 'seace_procesos.db'):
        self.db_path = db_path
        self._crear_tablas()
    
    def _crear_tablas(self):
        """Crea las tablas necesarias si no existen"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabla principal de procesos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS procesos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                entidad TEXT NOT NULL,
                objeto_contratacion TEXT NOT NULL,
                tipo_proceso TEXT,
                monto_referencial REAL,
                fecha_publicacion DATE,
                estado TEXT,
                enlace_detalle TEXT,
                fecha_extraccion TIMESTAMP,
                relevante_arquitectura BOOLEAN DEFAULT 1,
                postulado BOOLEAN DEFAULT 0,
                notas TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabla de cronograma
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cronograma (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                proceso_codigo TEXT NOT NULL,
                evento TEXT NOT NULL,
                fecha TEXT,
                FOREIGN KEY (proceso_codigo) REFERENCES procesos(codigo)
            )
        ''')
        
        # Tabla de bases/documentos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                proceso_codigo TEXT NOT NULL,
                nombre_documento TEXT NOT NULL,
                url_documento TEXT,
                tipo_documento TEXT,
                fecha_descarga TIMESTAMP,
                FOREIGN KEY (proceso_codigo) REFERENCES procesos(codigo)
            )
        ''')
        
        # Tabla de búsqueda guardada
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS busquedas_guardadas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                filtros JSON,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Índices para mejorar rendimiento
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_codigo ON procesos(codigo)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_entidad ON procesos(entidad)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_fecha ON procesos(fecha_publicacion)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_estado ON procesos(estado)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_monto ON procesos(monto_referencial)
        ''')
        
        conn.commit()
        conn.close()
    
    def guardar_proceso(self, proceso: Dict) -> bool:
        """Guarda o actualiza un proceso en la base de datos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT OR REPLACE INTO procesos 
                (codigo, entidad, objeto_contratacion, tipo_proceso, 
                 monto_referencial, fecha_publicacion, estado, 
                 enlace_detalle, fecha_extraccion, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                proceso.get('codigo'),
                proceso.get('entidad'),
                proceso.get('objeto_contratacion'),
                proceso.get('tipo_proceso'),
                proceso.get('monto_referencial', 0),
                proceso.get('fecha_publicacion').strftime('%Y-%m-%d') if proceso.get('fecha_publicacion') else None,
                proceso.get('estado'),
                proceso.get('enlace_detalle'),
                proceso.get('fecha_extraccion'),
                datetime.now().isoformat()
            ))
            
            conn.commit()
            return True
            
        except Exception as e:
            print(f"Error al guardar proceso: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def guardar_procesos_lote(self, procesos: List[Dict]) -> int:
        """Guarda múltiples procesos en una transacción"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        guardados = 0
        nuevos = 0
        
        try:
            for proceso in procesos:
                # Verificar si ya existe
                cursor.execute('SELECT COUNT(*) FROM procesos WHERE codigo = ?', 
                             (proceso.get('codigo'),))
                existe = cursor.fetchone()[0] > 0
                
                if not existe:
                    self.guardar_proceso(proceso)
                    nuevos += 1
                guardados += 1
            
            conn.commit()
            return nuevos
            
        except Exception as e:
            print(f"Error al guardar lote: {e}")
            conn.rollback()
            return 0
        finally:
            conn.close()
    
    def obtener_procesos(
        self,
        estado: Optional[str] = None,
        tipo_proceso: Optional[str] = None,
        monto_min: Optional[float] = None,
        monto_max: Optional[float] = None,
        fecha_desde: Optional[datetime] = None,
        fecha_hasta: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict]:
        """Obtiene procesos con filtros opcionales"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = '''
            SELECT * FROM procesos 
            WHERE 1=1
        '''
        params = []
        
        if estado:
            query += ' AND estado = ?'
            params.append(estado)
        
        if tipo_proceso:
            query += ' AND tipo_proceso = ?'
            params.append(tipo_proceso)
        
        if monto_min is not None:
            query += ' AND monto_referencial >= ?'
            params.append(monto_min)
        
        if monto_max is not None:
            query += ' AND monto_referencial <= ?'
            params.append(monto_max)
        
        if fecha_desde:
            query += ' AND fecha_publicacion >= ?'
            params.append(fecha_desde.strftime('%Y-%m-%d'))
        
        if fecha_hasta:
            query += ' AND fecha_publicacion <= ?'
            params.append(fecha_hasta.strftime('%Y-%m-%d'))
        
        query += ' ORDER BY fecha_publicacion DESC LIMIT ? OFFSET ?'
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        procesos = [dict(row) for row in rows]
        conn.close()
        
        return procesos
    
    def obtener_proceso_por_codigo(self, codigo: str) -> Optional[Dict]:
        """Obtiene un proceso específico por su código"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM procesos WHERE codigo = ?', (codigo,))
        row = cursor.fetchone()
        
        conn.close()
        return dict(row) if row else None
    
    def marcar_postulado(self, codigo: str, notas: str = '') -> bool:
        """Marca un proceso como postulado"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE procesos 
                SET postulado = 1, notas = ?, updated_at = ?
                WHERE codigo = ?
            ''', (notas, datetime.now().isoformat(), codigo))
            
            conn.commit()
            return True
            
        except Exception as e:
            print(f"Error al marcar postulado: {e}")
            return False
        finally:
            conn.close()
    
    def obtener_estadisticas(self) -> Dict:
        """Obtiene estadísticas generales de los procesos"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        stats = {}
        
        # Total de procesos
        cursor.execute('SELECT COUNT(*) as total FROM procesos')
        stats['total'] = cursor.fetchone()['total']
        
        # Por estado
        cursor.execute('''
            SELECT estado, COUNT(*) as cantidad 
            FROM procesos 
            GROUP BY estado
        ''')
        stats['por_estado'] = {row['estado']: row['cantidad'] 
                               for row in cursor.fetchall()}
        
        # Por tipo de proceso
        cursor.execute('''
            SELECT tipo_proceso, COUNT(*) as cantidad 
            FROM procesos 
            GROUP BY tipo_proceso
        ''')
        stats['por_tipo'] = {row['tipo_proceso']: row['cantidad'] 
                            for row in cursor.fetchall()}
        
        # Monto total
        cursor.execute('SELECT SUM(monto_referencial) as total FROM procesos')
        stats['monto_total'] = cursor.fetchone()['total'] or 0
        
        # Promedio por proceso
        cursor.execute('SELECT AVG(monto_referencial) as promedio FROM procesos')
        stats['monto_promedio'] = cursor.fetchone()['promedio'] or 0
        
        # Procesos postulados
        cursor.execute('SELECT COUNT(*) as total FROM procesos WHERE postulado = 1')
        stats['postulados'] = cursor.fetchone()['total']
        
        conn.close()
        return stats
    
    def eliminar_proceso_antiguo(self, dias: int = 90) -> int:
        """Elimina procesos más antiguos que X días"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                DELETE FROM procesos 
                WHERE fecha_publicacion < date('now', ?)
            ''', (f'-{dias} days',))
            
            eliminados = cursor.rowcount
            conn.commit()
            return eliminados
            
        except Exception as e:
            print(f"Error al eliminar procesos antiguos: {e}")
            return 0
        finally:
            conn.close()
    
    def cerrar_conexion(self):
        """Cierra cualquier conexión pendiente (para limpieza)"""
        pass  # SQLite maneja conexiones automáticamente


if __name__ == '__main__':
    # Ejemplo de uso
    db = DatabaseManager()
    
    # Obtener estadísticas
    stats = db.obtener_estadisticas()
    print("Estadísticas de procesos:")
    print(f"Total: {stats['total']}")
    print(f"Postulados: {stats['postulados']}")
    print(f"Monto total: S/. {stats['monto_total']:,.2f}")
