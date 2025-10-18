# reportes/views.py (ACTUALIZADO)

from django.shortcuts import render
from django.contrib.auth.decorators import login_required, permission_required
from .forms import ReportePedidosForm
from pedidos.models import Pedido
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from datetime import datetime

@login_required
@permission_required('pedidos.view_pedido', raise_exception=True) # Solo usuarios que pueden ver pedidos pueden generar reportes
def vista_reporte_pedidos(request):
    if request.method == 'POST':
        form = ReportePedidosForm(request.POST)
        if form.is_valid():
            fecha_inicio = form.cleaned_data['fecha_inicio']
            fecha_fin = form.cleaned_data['fecha_fin']
            
            # Filtramos los pedidos en el rango de fechas que estén Pagados o Entregados
            pedidos = Pedido.objects.filter(
                fecha_creacion__date__range=[fecha_inicio, fecha_fin],
                estado__in=['Pagado', 'Entregado']
            ).order_by('fecha_creacion')

            # --- LÓGICA PARA GENERAR EL EXCEL ---
            wb = Workbook()
            ws = wb.active
            ws.title = "Reporte de Pedidos"

            # Títulos de las columnas
            columnas = ['ID Pedido', 'Cliente', 'Mesero', 'Fecha', 'Estado', 'Subtotal', 'Impuestos', 'Total']
            ws.append(columnas)

            # Estilo para los títulos
            for cell in ws[1]:
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='center')

            # Añadimos los datos de cada pedido
            for pedido in pedidos:
                ws.append([
                    pedido.id,
                    pedido.nombre_cliente,
                    pedido.usuario.username if pedido.usuario else 'N/A',
                    pedido.fecha_creacion.strftime('%d/%m/%Y %H:%M'),
                    pedido.estado,
                    pedido.subtotal,
                    pedido.impuestos,
                    pedido.total
                ])
            
            # Preparamos la respuesta HTTP para descargar el archivo
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            )
            # Nombre del archivo que se descargará
            nombre_archivo = f"reporte_pedidos_{fecha_inicio.strftime('%Y%m%d')}_{fecha_fin.strftime('%Y%m%d')}.xlsx"
            response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'
            
            wb.save(response)
            return response

    else:
        form = ReportePedidosForm()

    return render(request, 'reportes/formulario_reporte.html', {'form': form})