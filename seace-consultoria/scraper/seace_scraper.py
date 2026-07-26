"""
Scraper del SEACE para procesos de licitación en consultoría de arquitectura
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import re
import json
from typing import List, Dict, Optional
import time

class SeaceScraper:
    """Clase principal para extraer información del portal SEACE"""
    
    def __init__(self):
        self.base_url = "https://www.seace.gob.pe"
        self.search_url = f"{self.base_url}/seace/buscarProceso.html"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'es-PE,es;q=0.9,en;q=0.8',
        })
        
        # Palabras clave para filtrar consultoría de arquitectura
        self.keywords_arquitectura = [
            'arquitectura', 'expediente técnico', 'estudio arquitectónico',
            'diseño arquitectónico', 'consultoría arquitectura', 'supervisión obra',
            'infraestructura', 'edificación', 'remodelación', 'ampliación',
            'mejoramiento', 'acondicionamiento', 'espacios arquitectónicos',
            'planos', 'metrados', 'especificaciones técnicas'
        ]
        
        # Tipos de proceso relevantes
        self.tipos_proceso = [
            'Servicios', 'Consultoría', 'Adjudicación Simplificada',
            'Licitación Pública', 'Concurso Público'
        ]
    
    def buscar_procesos(
        self,
        objeto_contratacion: Optional[str] = None,
        tipo_proceso: Optional[str] = None,
        fecha_desde: Optional[datetime] = None,
        fecha_hasta: Optional[datetime] = None,
        estado: str = 'todos'
    ) -> List[Dict]:
        """
        Busca procesos en el SEACE con filtros específicos
        
        Args:
            objeto_contratacion: Texto a buscar en el objeto de contratación
            tipo_proceso: Tipo de proceso (Servicios, Consultoría, etc.)
            fecha_desde: Fecha mínima de publicación
            fecha_hasta: Fecha máxima de publicación
            estado: Estado del proceso (todos, activos, concluidos)
            
        Returns:
            Lista de diccionarios con información de los procesos
        """
        procesos = []
        
        # Parámetros de búsqueda
        params = {
            'txtCodigo': '',
            'txtEntidad': '',
            'txtObjetoContratacion': objeto_contratacion or '',
            'selectTipoProceso': tipo_proceso or '',
            'selectEstadoProceso': estado,
        }
        
        if fecha_desde:
            params['txtFechaPublicacionDesde'] = fecha_desde.strftime('%d/%m/%Y')
        if fecha_hasta:
            params['txtFechaPublicacionHasta'] = fecha_hasta.strftime('%d/%m/%Y')
        
        try:
            response = self.session.get(self.search_url, params=params, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Extraer tabla de resultados
            tabla = soup.find('table', {'id': 'tblProceso'})
            if not tabla:
                return procesos
            
            filas = tabla.find('tbody').find_all('tr')
            
            for fila in filas:
                columnas = fila.find_all('td')
                if len(columnas) >= 8:
                    proceso = self._parsear_fila(columnas)
                    if proceso and self._es_relevante_arquitectura(proceso):
                        procesos.append(proceso)
            
            time.sleep(1)  # Respetar rate limiting
            
        except Exception as e:
            print(f"Error al buscar procesos: {e}")
        
        return procesos
    
    def _parsear_fila(self, columnas) -> Optional[Dict]:
        """Parsea una fila de la tabla de resultados"""
        try:
            codigo = columnas[0].get_text(strip=True)
            entidad = columnas[1].get_text(strip=True)
            objeto = columnas[2].get_text(strip=True)
            tipo = columnas[3].get_text(strip=True)
            monto = self._parsear_monto(columnas[4].get_text(strip=True))
            fecha_pub = self._parsear_fecha(columnas[5].get_text(strip=True))
            estado = columnas[6].get_text(strip=True)
            
            # Extraer enlace al detalle
            enlace_tag = columnas[0].find('a')
            enlace = enlace_tag.get('href') if enlace_tag else None
            
            return {
                'codigo': codigo,
                'entidad': entidad,
                'objeto_contratacion': objeto,
                'tipo_proceso': tipo,
                'monto_referencial': monto,
                'fecha_publicacion': fecha_pub,
                'estado': estado,
                'enlace_detalle': enlace,
                'fecha_extraccion': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error al parsear fila: {e}")
            return None
    
    def _parsear_monto(self, texto_monto: str) -> float:
        """Convierte texto de monto a número"""
        try:
            # Remover símbolos y separadores de miles
            limpio = re.sub(r'[S/.\s]', '', texto_monto)
            limpio = limpio.replace(',', '.')
            return float(limpio) if limpio else 0.0
        except:
            return 0.0
    
    def _parsear_fecha(self, texto_fecha: str) -> Optional[datetime]:
        """Convierte texto de fecha a datetime"""
        try:
            return datetime.strptime(texto_fecha, '%d/%m/%Y')
        except:
            return None
    
    def _es_relevante_arquitectura(self, proceso: Dict) -> bool:
        """Determina si un proceso es relevante para consultoría de arquitectura"""
        texto_busqueda = (
            proceso.get('objeto_contratacion', '').lower() + ' ' +
            proceso.get('entidad', '').lower() + ' ' +
            proceso.get('tipo_proceso', '').lower()
        )
        
        # Verificar palabras clave
        puntaje = sum(1 for keyword in self.keywords_arquitectura 
                     if keyword in texto_busqueda)
        
        # Considerar relevante si tiene al menos 1 palabra clave
        return puntaje >= 1
    
    def obtener_detalle_proceso(self, codigo_proceso: str) -> Optional[Dict]:
        """Obtiene información detallada de un proceso específico"""
        url_detalle = f"{self.base_url}/seace/detalleProceso.html?codigo={codigo_proceso}"
        
        try:
            response = self.session.get(url_detalle, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            detalle = {
                'codigo': codigo_proceso,
                'bases': [],
                'cronograma': [],
                'requisitos': [],
                'contacto': {}
            }
            
            # Extraer bases integradas
            section_bases = soup.find('div', {'id': 'bases'})
            if section_bases:
                for link in section_bases.find_all('a'):
                    detalle['bases'].append({
                        'nombre': link.get_text(strip=True),
                        'url': link.get('href')
                    })
            
            # Extraer cronograma
            tabla_crono = soup.find('table', {'id': 'tblCronograma'})
            if tabla_crono:
                for row in tabla_crono.find_all('tr')[1:]:
                    cols = row.find_all('td')
                    if len(cols) >= 2:
                        detalle['cronograma'].append({
                            'evento': cols[0].get_text(strip=True),
                            'fecha': cols[1].get_text(strip=True)
                        })
            
            return detalle
            
        except Exception as e:
            print(f"Error al obtener detalle: {e}")
            return None
    
    def buscar_consultoria_arquitectura(
        self,
        dias_atras: int = 30,
        monto_minimo: float = 0,
        monto_maximo: Optional[float] = None
    ) -> List[Dict]:
        """
        Búsqueda especializada en consultoría de arquitectura
        
        Args:
            dias_atras: Cuántos días hacia atrás buscar
            monto_minimo: Monto mínimo referencial
            monto_maximo: Monto máximo referencial
            
        Returns:
            Lista de procesos filtrados
        """
        fecha_desde = datetime.now() - timedelta(days=dias_atras)
        
        procesos = []
        
        # Búsquedas combinadas
        busquedas = [
            ('arquitectura', 'Servicios'),
            ('expediente técnico', 'Servicios'),
            ('estudio arquitectónico', 'Consultoría'),
            ('diseño', 'Servicios'),
            ('supervisión', 'Servicios'),
        ]
        
        for objeto, tipo in busquedas:
            resultados = self.buscar_procesos(
                objeto_contratacion=objeto,
                tipo_proceso=tipo,
                fecha_desde=fecha_desde,
                estado='activos'
            )
            
            # Filtrar por monto
            for proc in resultados:
                monto = proc.get('monto_referencial', 0)
                if monto >= monto_minimo:
                    if monto_maximo is None or monto <= monto_maximo:
                        if proc not in procesos:
                            procesos.append(proc)
        
        # Ordenar por fecha (más reciente primero)
        procesos.sort(
            key=lambda x: x.get('fecha_publicacion') or datetime.min,
            reverse=True
        )
        
        return procesos


if __name__ == '__main__':
    # Ejemplo de uso
    scraper = SeaceScraper()
    
    print("Buscando procesos de consultoría en arquitectura...")
    procesos = scraper.buscar_consultoria_arquitectura(dias_atras=15)
    
    print(f"\nSe encontraron {len(procesos)} procesos relevantes:\n")
    
    for i, proc in enumerate(procesos[:10], 1):
        print(f"{i}. {proc['codigo']}")
        print(f"   Entidad: {proc['entidad']}")
        print(f"   Objeto: {proc['objeto_contratacion'][:80]}...")
        print(f"   Monto: S/. {proc['monto_referencial']:,.2f}")
        print(f"   Fecha: {proc['fecha_publicacion']}")
        print()
