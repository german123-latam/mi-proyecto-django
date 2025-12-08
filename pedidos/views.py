# pedidos/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa

# Importamos los modelos necesarios (incluyendo Mesa de la app reservas)
from .models import Pedido, DetallePedido, Pago
from reservas.models import Mesa 
from inventario.models import Producto

from .forms import PedidoForm, DetallePedidoFormSet, PagoForm
from auditoria.utils import registrar_accion

@login_required
@permission_required('pedidos.view_pedido', raise_exception=True)
def lista_pedidos(request):
    """
    Muestra una lista de todos los pedidos, filtrada por estado (activos o historial).
    """
    filtro = request.GET.get('filtro', 'activos') 

    # --- MODIFICACIÓN: Agregamos los estados del flujo de cocina a 'activos' ---
    estados_activos = ['Borrador', 'Confirmado', 'Cocinando', 'Listo']
    estados_historial = ['Pagado', 'Entregado', 'Cancelado']

    if filtro == 'historial':
        pedidos = Pedido.objects.filter(estado__in=estados_historial).order_by('-fecha_creacion')
        filtro_actual = 'historial'
    else: 
        pedidos = Pedido.objects.filter(estado__in=estados_activos).order_by('-fecha_creacion')
        filtro_actual = 'activos'

    return render(request, 'pedidos/lista_pedidos.html', {
        'pedidos': pedidos,
        'filtro_actual': filtro_actual 
    })

@login_required
@permission_required('pedidos.add_pedido', raise_exception=True)
def crear_pedido(request):
    if request.method == 'POST':
        form = PedidoForm(request.POST)
        formset = DetallePedidoFormSet(request.POST)
        
        # 1. CAPTURAMOS QUÉ BOTÓN PRESIONÓ EL USUARIO
        accion = request.POST.get('accion') 

        if form.is_valid() and formset.is_valid():
            try:
                with transaction.atomic():
                    pedido = form.save(commit=False)
                    pedido.usuario = request.user
                    pedido.save() # Guardamos primero para tener ID

                    detalles = formset.save(commit=False)
                    for detalle in detalles:
                        detalle.pedido = pedido
                        detalle.precio_unitario = detalle.producto.precio_unitario
                        detalle.save()
                    
                    pedido.recalcular_totales()

                    # 2. LÓGICA PARA EL BOTÓN "ENVIAR A COCINA"
                    if accion == 'confirmar':
                        # Validar Stock antes de confirmar
                        stock_ok = True
                        for detalle in pedido.detalles.all():
                            if detalle.cantidad > detalle.producto.cantidad:
                                messages.error(request, f'Stock insuficiente para {detalle.producto.nombre}. Disponible: {detalle.producto.cantidad}')
                                stock_ok = False
                        
                        if not stock_ok:
                            # Si no hay stock, guardamos como borrador y avisamos
                            messages.warning(request, f"El pedido #{pedido.id} se guardó como BORRADOR porque falta stock.")
                        else:
                            # Si hay stock, descontamos y confirmamos
                            for detalle in pedido.detalles.all():
                                detalle.producto.actualizar_stock(
                                    cantidad=-detalle.cantidad,
                                    movimiento='SALIDA',
                                    usuario=request.user
                                )
                            
                            pedido.estado = 'Confirmado'
                            # Ocupar la mesa
                            if pedido.mesa:
                                pedido.mesa.estado = 'OCUPADA'
                                pedido.mesa.save()
                            
                            pedido.save()
                            messages.success(request, f'Pedido #{pedido.id} ENVIADO A COCINA correctamente. 👨‍🍳')

                    else:
                        # Si es solo "Guardar Borrador"
                        registrar_accion(request.user, 'CREAR', 'Pedidos', f'Se creó el borrador #{pedido.id}')
                        messages.info(request, f'Borrador #{pedido.id} guardado.')
                    
                    return redirect('pedidos:lista_pedidos')

            except Exception as e:
                messages.error(request, f"Error crítico: {e}")
        else:
            messages.error(request, "Por favor revisa los errores en el formulario.")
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
                    
                    # Aquí se guarda la mesa si se cambió en el form
                    form.save()
                    
                    # --- LOGICA DE CONFIRMACIÓN (ENVÍO A COCINA) ---
                    if accion == 'confirmar':
                        stock_suficiente = True
                        for detalle in pedido.detalles.all():
                            if detalle.cantidad > detalle.producto.cantidad:
                                messages.error(request, f'Stock insuficiente para "{detalle.producto.nombre}". Disponible: {detalle.producto.cantidad}.')
                                stock_suficiente = False
                        
                        if not stock_suficiente:
                            raise Exception("Validación de stock fallida.")

                        # Descuento de Inventario
                        for detalle in pedido.detalles.all():
                            detalle.producto.actualizar_stock(
                                cantidad=-detalle.cantidad,
                                movimiento='SALIDA',
                                usuario=request.user
                            )
                        
                        pedido.estado = 'Confirmado' # <--- ESTO DISPARA QUE LO VEA EL CHEF
                        
                        # Actualizar estado de la Mesa a Ocupada
                        if pedido.mesa:
                            pedido.mesa.estado = 'OCUPADA'
                            pedido.mesa.save()

                        pedido.save()
                        pedido.recalcular_totales()

                        registrar_accion(request.user, 'CONFIRMAR', 'Pedidos', f'Se envió a cocina el pedido #{pedido.id}')
                        messages.success(request, f'Pedido #{pedido.id} confirmado y enviado a cocina.')

                    else: 
                        pedido.recalcular_totales()
                        registrar_accion(request.user, 'EDITAR BORRADOR', 'Pedidos', f'Se guardaron cambios en el pedido #{pedido.id}')
                        messages.info(request, f'Cambios en el borrador del Pedido #{pedido.id} guardados.')
                    
                    return redirect('pedidos:lista_pedidos')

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
        'pedido': pedido,
        'titulo': f'Editando Pedido #{pedido.id}'
    })

@login_required
@permission_required('pedidos.change_pedido', raise_exception=True)
def cancelar_pedido(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    
    # Permitimos cancelar si está confirmado o cocinando (reviertiendo stock)
    if pedido.estado not in ['Confirmado', 'Cocinando', 'Listo']:
        messages.error(request, "No se puede cancelar en este estado.")
        return redirect('pedidos:lista_pedidos')

    if request.method == 'POST':
        motivo = request.POST.get('motivo', 'Cancelación solicitada por el administrador.')
        try:
            with transaction.atomic():
                # Devolver Stock
                for detalle in pedido.detalles.all():
                    detalle.producto.actualizar_stock(
                        cantidad=detalle.cantidad,
                        movimiento='ENTRADA',
                        usuario=request.user
                    )
                
                # Liberar Mesa
                if pedido.mesa:
                    pedido.mesa.estado = 'DISPONIBLE'
                    pedido.mesa.save()

                pedido.estado = 'Cancelado'
                pedido.motivo_cancelacion = motivo
                pedido.save()

                registrar_accion(request.user, 'CANCELAR', 'Pedidos', f'Se canceló el pedido #{pedido.id}. Stock revertido.')
                messages.warning(request, f'El pedido #{pedido.id} ha sido cancelado y el stock ha sido devuelto.')
                return redirect('pedidos:lista_pedidos')
        except Exception as e:
            messages.error(request, f"Error al cancelar el pedido: {e}")
            return redirect('pedidos:editar_pedido', pk=pedido.pk)
            
    return render(request, 'pedidos/confirmar_cancelacion.html', {'pedido': pedido})

@login_required
@permission_required('pedidos.add_pago', raise_exception=True)
def registrar_pago(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    
    # Ahora se puede pagar si está "Entregado" o "Listo" (depende de tu flujo)
    # Vamos a permitir pagar desde "Confirmado" en adelante por flexibilidad
    estados_pagables = ['Confirmado', 'Cocinando', 'Listo', 'Entregado']
    
    if pedido.estado not in estados_pagables:
        messages.error(request, "El estado actual del pedido no permite registrar pago.")
        return redirect('pedidos:lista_pedidos')

    if request.method == 'POST':
        form = PagoForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    pago = form.save(commit=False)
                    pago.pedido = pedido
                    
                    if pago.monto != pedido.total:
                        messages.error(request, f"El monto (${pago.monto}) no coincide con el total (${pedido.total}).")
                    else:
                        pago.save()
                        pedido.estado = 'Pagado'
                        
                        # Al pagar, liberamos la mesa
                        if pedido.mesa:
                            pedido.mesa.estado = 'DISPONIBLE'
                            pedido.mesa.save()

                        pedido.save()
                        
                        registrar_accion(request.user, 'COBRO', 'Pedidos', f'Se cobró el pedido #{pedido.id} por ${pago.monto}')
                        registrar_accion(request.user, 'PAGO REGISTRADO', 'Pedidos', f'Se registró pago de ${pago.monto}')
                        messages.success(request, f'Pago registrado. Mesa liberada.')
                        return redirect('pedidos:lista_pedidos')
            except Exception as e:
                messages.error(request, f"Error al registrar el pago: {e}")
    else:
        form = PagoForm(initial={'monto': pedido.total})
            
    return render(request, 'pedidos/registrar_pago.html', {'form': form, 'pedido': pedido})

@login_required
def generar_comprobante_pdf(request, pk):
    # Tu código original de PDF, sin cambios
    pedido = get_object_or_404(Pedido, pk=pk)
    if pedido.estado not in ['Pagado', 'Entregado']:
        messages.error(request, "Solo se genera comprobante para pedidos pagados.")
        return redirect('pedidos:lista_pedidos')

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

# ==========================================
#  NUEVAS VISTAS: MÓDULO DEL CHEF
# ==========================================

@login_required
# Podrías crear un permiso 'pedidos.ver_cocina' si quieres ser estricto
def panel_chef(request):
    """
    Vista exclusiva para la pantalla de cocina.
    Muestra solo pedidos Confirmados (esperando) y Cocinando (en proceso).
    """
    pedidos_cocina = Pedido.objects.filter(
        estado__in=['Confirmado', 'Cocinando']
    ).order_by('fecha_creacion')

    return render(request, 'pedidos/panel_chef.html', {
        'pedidos': pedidos_cocina
    })

@login_required
def actualizar_estado_cocina(request, pk):
    """
    Acción rápida para que el Chef cambie estados sin formularios complejos.
    """
    pedido = get_object_or_404(Pedido, pk=pk)
    
    if request.method == 'POST':
        nuevo_estado = request.POST.get('nuevo_estado')
        
        # Validamos que el cambio sea lógico
        if nuevo_estado == 'Cocinando' and pedido.estado == 'Confirmado':
            pedido.estado = 'Cocinando'
            pedido.save()
            registrar_accion(request.user, 'ACTUALIZAR ESTADO', 'Pedidos', f'Pedido #{pedido.id} en Cocinando')
            messages.success(request, f"Cocinando pedido #{pedido.id}")
            
        elif nuevo_estado == 'Listo' and pedido.estado == 'Cocinando':
            pedido.estado = 'Listo'
            pedido.save()
            registrar_accion(request.user, 'ACTUALIZAR ESTADO', 'Pedidos', f'Pedido #{pedido.id} marcado como Listo')
            # Opcional: Notificar al mesero aquí
            messages.success(request, f"Pedido #{pedido.id} marcado como LISTO.")
            
    return redirect('pedidos:panel_chef')

# ==========================================
#  NUEVAS VISTAS: MÓDULO DE CAJA (NUEVO)
# ==========================================

@login_required
def panel_caja(request):
    """
    Vista exclusiva para el Cajero.
    Muestra pedidos que ya salieron de cocina (Listo/Entregado) pero no se han pagado.
    """
    # Filtramos pedidos que NO estén pagados ni cancelados, pero ya estén avanzados
    pedidos_por_cobrar = Pedido.objects.filter(
        estado__in=['Listo', 'Entregado']
    ).order_by('fecha_creacion')

    return render(request, 'pedidos/panel_caja.html', {
        'pedidos': pedidos_por_cobrar
    })