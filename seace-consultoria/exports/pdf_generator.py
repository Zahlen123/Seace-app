"""
Generador de reportes ejecutivos en PDF para procesos de licitación
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, 
    PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime
from typing import List, Dict
import os


class ReporteEjecutivoPDF:
    """Genera reportes ejecutivos en PDF con información de procesos"""
    
    def __init__(self, output_path: str = 'reporte_ejecutivo.pdf'):
        self.output_path = output_path
        self.styles = getSampleStyleSheet()
        self._configurar_estilos()
    
    def _configurar_estilos(self):
        """Configura estilos personalizados para el reporte"""
        
        # Título principal
        self.styles.add(ParagraphStyle(
            name='TituloPrincipal',
            parent=self.styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1a5276'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtítulo
        self.styles.add(ParagraphStyle(
            name='Subtitulo',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2874a6'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Texto normal
        self.styles.add(ParagraphStyle(
            name='TextoNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            alignment=TA_JUSTIFY,
            spaceAfter=6
        ))
    
    def generar_reporte_proceso(self, proceso: Dict, incluir_cronograma: bool = True) -> str:
        """
        Genera un reporte ejecutivo para un proceso específico
        
        Args:
            proceso: Diccionario con información del proceso
            incluir_cronograma: Si se debe incluir el cronograma
            
        Returns:
            Ruta del archivo PDF generado
        """
        doc = SimpleDocTemplate(
            self.output_path,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        elementos = []
        
        # Encabezado
        elementos.append(self._crear_encabezado())
        elementos.append(Spacer(1, 0.5*cm))
        
        # Información general del proceso
        elementos.extend(self._crear_seccion_informacion(proceso))
        elementos.append(Spacer(1, 0.5*cm))
        
        # Tabla resumen
        elementos.extend(self._crear_tabla_resumen(proceso))
        elementos.append(Spacer(1, 0.5*cm))
        
        # Objeto de contratación
        elementos.extend(self._crear_seccion_objeto(proceso))
        elementos.append(Spacer(1, 0.5*cm))
        
        # Cronograma
        if incluir_cronograma and proceso.get('cronograma'):
            elementos.extend(self._crear_seccion_cronograma(proceso['cronograma']))
            elementos.append(Spacer(1, 0.5*cm))
        
        # Requisitos y observaciones
        elementos.extend(self._crear_seccion_requisitos(proceso))
        
        # Pie de página
        elementos.append(Spacer(1, 1*cm))
        elementos.append(self._crear_pie_pagina())
        
        # Construir PDF
        doc.build(elementos)
        
        return self.output_path
    
    def generar_reporte_multiple(self, procesos: List[Dict], titulo: str = 'Reporte de Procesos') -> str:
        """
        Genera un reporte consolidado de múltiples procesos
        
        Args:
            procesos: Lista de diccionarios con información de procesos
            titulo: Título del reporte
            
        Returns:
            Ruta del archivo PDF generado
        """
        doc = SimpleDocTemplate(
            self.output_path,
            pagesize=A4,
            rightMargin=1.5*cm,
            leftMargin=1.5*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        elementos = []
        
        # Portada
        elementos.append(self._crear_portada(titulo, len(procesos)))
        elementos.append(PageBreak())
        
        # Tabla resumen general
        elementos.append(Paragraph("Resumen Ejecutivo", self.styles['Subtitulo']))
        elementos.extend(self._crear_tabla_consolidada(procesos))
        elementos.append(PageBreak())
        
        # Detalle de cada proceso
        for i, proceso in enumerate(procesos, 1):
            elementos.append(Paragraph(f"{i}. {proceso.get('codigo', 'N/A')}", 
                                      self.styles['Subtitulo']))
            elementos.extend(self._crear_tabla_resumen(proceso, compacto=True))
            elementos.append(Spacer(1, 0.3*cm))
            
            if i < len(procesos):
                elementos.append(Spacer(1, 0.5*cm))
        
        # Construir PDF
        doc.build(elementos)
        
        return self.output_path
    
    def _crear_encabezado(self) -> Paragraph:
        """Crea el encabezado del reporte"""
        texto = """
        <b>REPORTE EJECUTIVO - PROCESO DE LICITACIÓN SEACE</b><br/>
        Sistema de Búsqueda de Consultorías en Arquitectura
        """
        return Paragraph(texto, self.styles['TituloPrincipal'])
    
    def _crear_portada(self, titulo: str, cantidad_procesos: int) -> list:
        """Crea la portada del reporte"""
        elementos = []
        
        elementos.append(Spacer(1, 3*cm))
        
        # Título
        portada_titulo = Paragraph(
            f"<b>{titulo.upper()}</b>",
            ParagraphStyle(
                'PortadaTitulo',
                parent=self.styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1a5276'),
                alignment=TA_CENTER
            )
        )
        elementos.append(portada_titulo)
        elementos.append(Spacer(1, 1*cm))
        
        # Subtítulo
        portada_subtitulo = Paragraph(
            "Consultoría en Arquitectura y Expedientes Técnicos",
            ParagraphStyle(
                'PortadaSubtitulo',
                parent=self.styles['Normal'],
                fontSize=14,
                alignment=TA_CENTER
            )
        )
        elementos.append(portada_subtitulo)
        elementos.append(Spacer(1, 2*cm))
        
        # Información
        info = f"""
        <b>Fecha de generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}<br/>
        <b>Total de procesos:</b> {cantidad_procesos}<br/>
        <b>Fuente:</b> SEACE - Sistema Electrónico de Contrataciones del Estado
        """
        elementos.append(Paragraph(info, self.styles['TextoNormal']))
        
        return elementos
    
    def _crear_seccion_informacion(self, proceso: Dict) -> list:
        """Crea la sección de información general"""
        elementos = []
        
        elementos.append(Paragraph("Información General", self.styles['Subtitulo']))
        
        datos = [
            ['Código:', proceso.get('codigo', 'N/A')],
            ['Entidad:', proceso.get('entidad', 'N/A')],
            ['Tipo de Proceso:', proceso.get('tipo_proceso', 'N/A')],
            ['Estado:', proceso.get('estado', 'N/A')],
            ['Fecha Publicación:', 
             proceso.get('fecha_publicacion').strftime('%d/%m/%Y') 
             if isinstance(proceso.get('fecha_publicacion'), datetime) else 'N/A'],
        ]
        
        tabla = Table(datos, colWidths=[4*cm, 10*cm])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#d6eaf8')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        elementos.append(tabla)
        
        return elementos
    
    def _crear_tabla_resumen(self, proceso: Dict, compacto: bool = False) -> list:
        """Crea una tabla con información resumida del proceso"""
        elementos = []
        
        if not compacto:
            elementos.append(Paragraph("Resumen del Proceso", self.styles['Subtitulo']))
        
        monto = proceso.get('monto_referencial', 0)
        monto_str = f"S/. {monto:,.2f}" if monto else "No especificado"
        
        datos = [
            ['Concepto', 'Detalle'],
            ['Monto Referencial', monto_str],
            ['Entidad Convocante', proceso.get('entidad', 'N/A')],
            ['Objeto', proceso.get('objeto_contratacion', 'N/A')[:200]],
        ]
        
        ancho_col = [5*cm, 11*cm] if not compacto else [4*cm, 9*cm]
        tabla = Table(datos, colWidths=ancho_col)
        
        estilo_base = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5276')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9 if compacto else 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]
        
        # Filas alternas
        for i in range(1, len(datos)):
            color = colors.HexColor('#ebf5fb') if i % 2 == 0 else colors.white
            estilo_base.append(('BACKGROUND', (0, i), (-1, i), color))
        
        tabla.setStyle(TableStyle(estilo_base))
        elementos.append(tabla)
        
        return elementos
    
    def _crear_seccion_objeto(self, proceso: Dict) -> list:
        """Crea la sección de objeto de contratación"""
        elementos = []
        
        elementos.append(Paragraph("Objeto de Contratación", self.styles['Subtitulo']))
        
        objeto = proceso.get('objeto_contratacion', 'No especificado')
        elementos.append(Paragraph(objeto, self.styles['TextoNormal']))
        
        return elementos
    
    def _crear_seccion_cronograma(self, cronograma: List[Dict]) -> list:
        """Crea la sección de cronograma"""
        elementos = []
        
        elementos.append(Paragraph("Cronograma del Proceso", self.styles['Subtitulo']))
        
        datos = [['Etapa', 'Fecha']]
        for evento in cronograma:
            datos.append([
                evento.get('evento', 'N/A'),
                evento.get('fecha', 'N/A')
            ])
        
        tabla = Table(datos, colWidths=[8*cm, 6*cm])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2874a6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        elementos.append(tabla)
        
        return elementos
    
    def _crear_seccion_requisitos(self, proceso: Dict) -> list:
        """Crea la sección de requisitos y observaciones"""
        elementos = []
        
        elementos.append(Paragraph("Requisitos y Observaciones", self.styles['Subtitulo']))
        
        requisitos = [
            "✓ Registro vigente en RNP (Registro Nacional de Proveedores)",
            "✓ No estar inhabilitado para contratar con el Estado",
            "✓ Contar con experiencia en consultorías similares",
            "✓ Equipo técnico especializado en arquitectura",
            "✓ Presentar propuesta técnica y económica",
        ]
        
        for req in requisitos:
            elementos.append(Paragraph(req, self.styles['TextoNormal']))
        
        if proceso.get('notas'):
            elementos.append(Spacer(1, 0.3*cm))
            elementos.append(Paragraph(
                f"<b>Notas adicionales:</b> {proceso.get('notas')}",
                self.styles['TextoNormal']
            ))
        
        return elementos
    
    def _crear_tabla_consolidada(self, procesos: List[Dict]) -> list:
        """Crea una tabla consolidada de múltiples procesos"""
        elementos = []
        
        datos = [['Código', 'Entidad', 'Monto', 'Fecha', 'Estado']]
        
        for proc in procesos[:50]:  # Máximo 50 procesos
            monto = proc.get('monto_referencial', 0)
            datos.append([
                proc.get('codigo', 'N/A')[:15],
                proc.get('entidad', 'N/A')[:25],
                f"S/. {monto:,.0f}" if monto else "N/A",
                proc.get('fecha_publicacion').strftime('%d/%m/%Y') 
                if isinstance(proc.get('fecha_publicacion'), datetime) else 'N/A',
                proc.get('estado', 'N/A')[:15]
            ])
        
        tabla = Table(datos, colWidths=[3*cm, 6*cm, 2.5*cm, 2.5*cm, 2.5*cm])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5276')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elementos.append(tabla)
        
        return elementos
    
    def _crear_pie_pagina(self) -> Paragraph:
        """Crea el pie de página"""
        texto = f"""
        <br/>
        <i>Generado automáticamente por SEACE Consultoría - {datetime.now().strftime('%d/%m/%Y')}</i><br/>
        <font size=8>Este reporte es informativo y no reemplaza la revisión de las bases integrales del proceso.</font>
        """
        return Paragraph(texto, 
                        ParagraphStyle('PiePagina', 
                                     parent=self.styles['Normal'],
                                     alignment=TA_CENTER,
                                     fontSize=8))


if __name__ == '__main__':
    # Ejemplo de uso
    generador = ReporteEjecutivoPDF()
    
    proceso_ejemplo = {
        'codigo': '0123-2024-MPQ',
        'entidad': 'Municipalidad Provincial de Quispicanchi',
        'objeto_contratacion': 'Contratación de servicio de consultoría para elaboración de expediente técnico de arquitectura para el proyecto de construcción del Centro Cultural',
        'tipo_proceso': 'Adjudicación Simplificada',
        'monto_referencial': 150000.00,
        'fecha_publicacion': datetime.now(),
        'estado': 'Activos',
        'cronograma': [
            {'evento': 'Publicación de bases', 'fecha': '01/02/2024'},
            {'evento': 'Consulta de bases', 'fecha': '05/02/2024'},
            {'evento': 'Absolución de consultas', 'fecha': '08/02/2024'},
            {'evento': 'Presentación de propuestas', 'fecha': '15/02/2024'},
        ]
    }
    
    ruta = generador.generar_reporte_proceso(proceso_ejemplo)
    print(f"Reporte generado: {ruta}")
