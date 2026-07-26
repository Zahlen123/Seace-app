# SEACE Consultoría - Sistema de Búsqueda de Licitaciones

Sistema automatizado para identificar procesos de licitación del SEACE enfocados en consultoría de arquitectura y expedientes técnicos.

## Características

- **Scraper automático**: Extrae información del portal SEACE
- **Filtrado inteligente**: Enfocado en consultoría de arquitectura
- **Actualización automática**: Detecta nuevos procesos
- **Exportación a PDF**: Genera resúmenes ejecutivos con tablas
- **Interfaz web funcional**: Dashboard interactivo
- **Seguimiento de postulaciones**: Marca procesos como postulados

## Estructura del Proyecto

```
seace-consultoria/
├── scraper/          # Módulo de extracción de datos del SEACE
│   └── seace_scraper.py
├── database/         # Gestión de base de datos SQLite
│   └── db_manager.py
├── frontend/         # Aplicación web Flask
│   └── app.py
├── exports/          # Generación de reportes PDF
│   └── pdf_generator.py
├── utils/            # Utilidades generales
├── templates/        # Plantillas HTML
├── static/           # Archivos estáticos (CSS, JS)
├── main.py           # Punto de entrada principal
└── requirements.txt  # Dependencias
```

## Instalación

```bash
cd seace-consultoria
pip install -r requirements.txt
```

## Uso

### Iniciar la aplicación web

```bash
python main.py
```

Accede a: http://localhost:5000

### Funcionalidades principales

1. **Actualizar desde SEACE**: Botón en el dashboard para obtener nuevos procesos
2. **Filtrar procesos**: Por estado, tipo, monto mínimo/máximo
3. **Ver detalle**: Información completa de cada proceso
4. **Generar PDF**: Reporte ejecutivo individual o consolidado
5. **Marcar postulado**: Seguimiento de procesos donde has postulado

## API Endpoints

- `GET /api/procesos` - Lista de procesos en JSON
- `POST /api/actualizar` - Actualiza desde SEACE
- `GET /api/estadisticas` - Estadísticas de procesos
- `GET /proceso/<codigo>/pdf` - Descarga PDF de un proceso
- `POST /proceso/<codigo>/postular` - Marca proceso como postulado

## Tecnologías

- **Backend**: Python, Flask
- **Scraper**: Requests, BeautifulSoup
- **Base de datos**: SQLite
- **PDF**: ReportLab
- **Frontend**: HTML, CSS, JavaScript
- **Gráficos**: Chart.js
