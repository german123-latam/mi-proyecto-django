from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa

# --- CORRECCIÓN CLAVE: Importamos todos los modelos necesarios ---
from .models import Pedido, DetallePedido, Pago
from .forms import PedidoForm, DetallePedidoFormSet, PagoForm
from auditoria.utils import registrar_accion

@login_required
@permission_required('pedidos.view_pedido', raise_exception=True)
def lista_pedidos(request):
    """
    Muestra una lista de todos los pedidos.
    """
    pedidos = Pedido.objects.all().order_by('-fecha_creacion')
    return render(request, 'pedidos/lista_pedidos.html', {'pedidos': pedidos})

@login_required
@permission_required('pedidos.add_pedido', raise_exception=True)
def crear_pedido(request):
    """
    Vista para crear un nuevo pedido con sus detalles, asignando precios correctamente.
    """
    if request.method == 'POST':
        form = PedidoForm(request.POST)
        formset = DetallePedidoFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    pedido = form.save(commit=False)
                    pedido.usuario = request.user
                    pedido.save()

                    detalles = formset.save(commit=False)
                    for detalle in detalles:
                        detalle.pedido = pedido
                        detalle.precio_unitario = detalle.producto.precio_unitario
                        detalle.save()
                    
                    pedido.recalcular_totales()

                    registrar_accion(request.user, 'CREAR', 'Pedidos', f'Se creó el pedido #{pedido.id}')
                    messages.success(request, f'Pedido #{pedido.id} creado con éxito.')
                    return redirect('lista_pedidos')
            except Exception as e:
                messages.error(request, f"Error al crear el pedido: {e}")
        else:
            messages.error(request, "Por favor, corrige los errores en el formulario.")
    else:
        form = PedidoForm()
        formset = DetallePedidoFormSet()
        
    return render(request, 'pedidos/gestionar_pedido.html', {
        'form': form,
        'formset': formset,
        'titulo': 'Crear Nuevo Pedido'
    })

@login_required
@permission_required('pedidos.change_pedido', raise_exception=True)
def editar_pedido(request, pk):
    """
    Vista para editar un pedido existente, validar stock y gestionar estados.
    """
    pedido = get_object_or_404(Pedido, pk=pk)
    
    if request.method == 'POST':
        form = PedidoForm(request.POST, instance=pedido)
        formset = DetallePedidoFormSet(request.POST, instance=pedido)
        accion = request.POST.get('accion')

        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    detalles = formset.save(commit=False)
                    for detalle in detalles:
                        detalle.precio_unitario = detalle.producto.precio_unitario
                        detalle.save()

                    for obj in formset.deleted_objects:
                        obj.delete()
                    
                    form.save()
                    
                    if accion == 'confirmar':
                        stock_suficiente = True
                        for detalle in pedido.detalles.all():
                            if detalle.cantidad > detalle.producto.cantidad:
                                messages.error(request, f'Stock insuficiente para "{detalle.producto.nombre}". Disponible: {detalle.producto.cantidad}.')
                                stock_suficiente = False
                        
                        if not stock_suficiente:
                            raise Exception("Validación de stock fallida.")

                        for detalle in pedido.detalles.all():
                            detalle.producto.cantidad -= detalle.cantidad
                            detalle.producto.save()
                        
                        pedido.estado = 'Confirmado'
                        pedido.save()
                        pedido.recalcular_totales()

                        registrar_accion(request.user, 'CONFIRMAR', 'Pedidos', f'Se confirmó el pedido #{pedido.id} y se descontó el stock.')
                        messages.success(request, f'Pedido #{pedido.id} confirmado con éxito.')

                    else: # La acción es "guardar_borrador"
                        pedido.recalcular_totales()
                        registrar_accion(request.user, 'EDITAR BORRADOR', 'Pedidos', f'Se guardaron cambios en el pedido #{pedido.id}')
                        messages.info(request, f'Cambios en el borrador del Pedido #{pedido.id} guardados.')
                    
                    return redirect('lista_pedidos')

            except Exception as e:
                messages.error(request, f"Ocurrió un error: {e}")
        else:
            messages.error(request, "Por favor, corrige los errores en el formulario.")
    else:
        form = PedidoForm(instance=pedido)
        formset = DetallePedidoFormSet(instance=pedido)

    return render(request, 'pedidos/gestionar_pedido.html', {
        'form': form,
        'formset': formset,
        'titulo': f'Editando Pedido #{pedido.id}'
    })

@login_required
@permission_required('pedidos.change_pedido', raise_exception=True)
def cancelar_pedido(request, pk):
    """
    Vista para cancelar un pedido confirmado y revertir el stock.
    """
    pedido = get_object_or_404(Pedido, pk=pk)
    
    if pedido.estado != 'Confirmado':
        messages.error(request, "Este pedido no se puede cancelar desde su estado actual.")
        return redirect('lista_pedidos')

    if request.method == 'POST':
        motivo = request.POST.get('motivo', 'Cancelación solicitada por el administrador.')
        try:
            with transaction.atomic():
                for detalle in pedido.detalles.all():
                    detalle.producto.cantidad += detalle.cantidad
                    detalle.producto.save()
                
                pedido.estado = 'Cancelado'
                pedido.motivo_cancelacion = motivo
                pedido.save()

                registrar_accion(request.user, 'CANCELAR', 'Pedidos', f'Se canceló el pedido #{pedido.id}. Stock revertido.')
                messages.warning(request, f'El pedido #{pedido.id} ha sido cancelado y el stock ha sido devuelto al inventario.')
                return redirect('lista_pedidos')
        except Exception as e:
            messages.error(request, f"Error al cancelar el pedido: {e}")
            return redirect('editar_pedido', pk=pedido.pk)
            
    return render(request, 'pedidos/confirmar_cancelacion.html', {'pedido': pedido})

@login_required
@permission_required('pedidos.add_pago', raise_exception=True)
def registrar_pago(request, pk):
    """
    Vista para registrar un pago para un pedido confirmado.
    """
    pedido = get_object_or_404(Pedido, pk=pk)
    
    if pedido.estado != 'Confirmado':
        messages.error(request, "Solo se pueden registrar pagos para pedidos confirmados.")
        return redirect('lista_pedidos')

    if request.method == 'POST':
        form = PagoForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    pago = form.save(commit=False)
                    pago.pedido = pedido
                    
                    if pago.monto != pedido.total:
                        messages.error(request, f"El monto del pago (${pago.monto}) no coincide con el total del pedido (${pedido.total}).")
                    else:
                        pago.save()
                        pedido.estado = 'Pagado'
                        pedido.save()
                        
                        registrar_accion(request.user, 'PAGO REGISTRADO', 'Pedidos', f'Se registró un pago de ${pago.monto} para el pedido #{pedido.id}')
                        messages.success(request, f'Pago para el pedido #{pedido.id} registrado con éxito.')
                        return redirect('lista_pedidos')
            except Exception as e:
                messages.error(request, f"Error al registrar el pago: {e}")
    else:
        form = PagoForm(initial={'monto': pedido.total})
            
    return render(request, 'pedidos/registrar_pago.html', {'form': form, 'pedido': pedido})

@login_required
@permission_required('pedidos.view_pedido', raise_exception=True)
def generar_comprobante_pdf(request, pk):
    """
    Genera un comprobante en PDF para un pedido pagado.
    """
    pedido = get_object_or_404(Pedido, pk=pk)

    if pedido.estado not in ['Pagado', 'Entregado']:
        messages.error(request, "Solo se puede generar un comprobante para pedidos pagados.")
        return redirect('lista_pedidos')

    template_path = 'pedidos/comprobante_pdf.html'
    template = get_template(template_path)
    context = {'pedido': pedido}
    html = template.render(context)
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="comprobante_pedido_{pedido.id}.pdf"'
    
    pisa_status = pisa.CreatePDF(html, dest=response)
    
    if pisa_status.err:
       return HttpResponse('Ocurrió un error al generar el PDF.')
    
    return response