/**
 * JavaScript principal para SEACE Consultoría
 */

document.addEventListener('DOMContentLoaded', function() {
    // Botón de actualizar desde SEACE
    const btnActualizar = document.getElementById('btnActualizar');
    if (btnActualizar) {
        btnActualizar.addEventListener('click', actualizarProcesos);
    }

    // Checkbox select all
    const selectAll = document.getElementById('selectAll');
    if (selectAll) {
        selectAll.addEventListener('change', function() {
            const checkboxes = document.querySelectorAll('.proceso-checkbox');
            checkboxes.forEach(cb => cb.checked = this.checked);
            actualizarContador();
        });
    }

    // Checkboxes individuales
    const checkboxes = document.querySelectorAll('.proceso-checkbox');
    checkboxes.forEach(cb => {
        cb.addEventListener('change', actualizarContador);
    });

    // Botón generar reporte
    const btnGenerarReporte = document.getElementById('btnGenerarReporte');
    if (btnGenerarReporte) {
        btnGenerarReporte.addEventListener('click', generarReporteMultiple);
    }

    // Botones postular
    const btnPostular = document.querySelectorAll('.btn-postular');
    btnPostular.forEach(btn => {
        btn.addEventListener('click', function() {
            const codigo = this.dataset.codigo;
            marcarPostulado(codigo);
        });
    });

    // Botón postular en detalle
    const btnPostularDetalle = document.getElementById('btnPostular');
    if (btnPostularDetalle) {
        btnPostularDetalle.addEventListener('click', function() {
            const codigo = this.dataset.codigo;
            const notasSection = document.getElementById('notasSection');
            
            if (notasSection.classList.contains('hidden')) {
                notasSection.classList.remove('hidden');
            } else {
                const notas = document.getElementById('notas').value;
                marcarPostulado(codigo, notas);
            }
        });
    }

    // Guardar notas
    const btnGuardarNotas = document.getElementById('btnGuardarNotas');
    if (btnGuardarNotas) {
        btnGuardarNotas.addEventListener('click', function() {
            const codigo = document.getElementById('btnPostular').dataset.codigo;
            const notas = document.getElementById('notas').value;
            marcarPostulado(codigo, notas);
        });
    }

    // Cargar procesos recientes en dashboard
    cargarProcesosRecientes();
});

/**
 * Actualiza procesos desde SEACE
 */
async function actualizarProcesos() {
    const btn = document.getElementById('btnActualizar');
    const loading = document.getElementById('loading');
    
    if (btn) {
        btn.disabled = true;
        btn.textContent = '⏳ Actualizando...';
    }
    
    if (loading) {
        loading.classList.remove('hidden');
    }

    try {
        const response = await fetch('/api/actualizar', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ dias: 30 })
        });

        const data = await response.json();

        if (data.success) {
            alert(`✅ ${data.message}`);
            location.reload();
        } else {
            alert(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        alert(`❌ Error de conexión: ${error.message}`);
    } finally {
        if (btn) {
            btn.disabled = false;
            btn.textContent = '🔄 Actualizar desde SEACE';
        }
        
        if (loading) {
            loading.classList.add('hidden');
        }
    }
}

/**
 * Carga procesos recientes en el dashboard
 */
async function cargarProcesosRecientes() {
    const tbody = document.getElementById('tablaProcesos');
    if (!tbody) return;

    try {
        const response = await fetch('/api/procesos?limit=10');
        const data = await response.json();

        if (data.success && data.data.length > 0) {
            tbody.innerHTML = '';
            
            data.data.forEach(proceso => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td>${proceso.codigo}</td>
                    <td>${proceso.entidad.substring(0, 40)}...</td>
                    <td>${proceso.objeto_contratacion.substring(0, 50)}...</td>
                    <td>S/. ${proceso.monto_referencial.toLocaleString('es-PE', {minimumFractionDigits: 2})}</td>
                    <td>${formatFecha(proceso.fecha_publicacion)}</td>
                    <td>
                        <a href="/proceso/${proceso.codigo}" class="btn btn-sm btn-info">Ver</a>
                        <a href="/proceso/${proceso.codigo}/pdf" class="btn btn-sm btn-secondary">PDF</a>
                    </td>
                `;
                tbody.appendChild(row);
            });
        }
    } catch (error) {
        console.error('Error al cargar procesos:', error);
    }
}

/**
 * Actualiza el contador de procesos seleccionados
 */
function actualizarContador() {
    const contador = document.getElementById('seleccionadosCount');
    if (!contador) return;

    const checked = document.querySelectorAll('.proceso-checkbox:checked').length;
    contador.textContent = `${checked} seleccionado${checked !== 1 ? 's' : ''}`;
}

/**
 * Genera reporte PDF múltiple
 */
async function generarReporteMultiple() {
    const checkboxes = document.querySelectorAll('.proceso-checkbox:checked');
    
    if (checkboxes.length === 0) {
        alert('⚠️ Seleccione al menos un proceso');
        return;
    }

    const codigos = Array.from(checkboxes).map(cb => cb.value);

    try {
        const response = await fetch('/reporte/multiple', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ codigos })
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'reporte_consolidado.pdf';
            a.click();
            window.URL.revokeObjectURL(url);
        } else {
            const data = await response.json();
            alert(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        alert(`❌ Error: ${error.message}`);
    }
}

/**
 * Marca un proceso como postulado
 */
async function marcarPostulado(codigo, notas = '') {
    try {
        const response = await fetch(`/proceso/${codigo}/postular`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ notas })
        });

        const data = await response.json();

        if (data.success) {
            alert('✅ Proceso marcado como postulado');
            
            // Actualizar botón si existe
            const btn = document.querySelector(`.btn-postular[data-codigo="${codigo}"]`);
            if (btn) {
                btn.textContent = '✓';
            }
            
            // Ocultar sección de notas si está visible
            const notasSection = document.getElementById('notasSection');
            if (notasSection) {
                notasSection.classList.add('hidden');
            }
        } else {
            alert(`❌ Error: ${data.error}`);
        }
    } catch (error) {
        alert(`❌ Error: ${error.message}`);
    }
}

/**
 * Formatea fecha
 */
function formatFecha(fechaStr) {
    if (!fechaStr) return 'N/A';
    
    const fecha = new Date(fechaStr);
    return fecha.toLocaleDateString('es-PE');
}

/**
 * Muestra notificación toast
 */
function showToast(mensaje, tipo = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${tipo}`;
    toast.textContent = mensaje;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}
