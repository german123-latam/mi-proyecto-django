# inventario/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.db import transaction
from .models import Producto
from .forms import ProductoForm
from auditoria.utils import registrar_accion
from django.core.paginator import Paginator
from django.db.models import Sum, F

@login_required
@permission_required('inventario.view_producto', raise_exception=True)
def lista_productos(request):
    query = request.GET.get('q')
    if query:
        # ⭐ CORREGIDO: Solo mostrar activos
        productos_list = Producto.objects.filter(
            nombre__icontains=query, 
            esta_activo=True
        ).order_by('nombre')
    else:
        # ⭐ CORREGIDO: Solo mostrar activos
        productos_list = Producto.objects.filter(esta_activo=True).order_by('nombre')
    
    total_agregado = productos_list.aggregate(
        total=Sum(F('cantidad') * F('precio_unitario'))
    )
    total_valor_stock = total_agregado['total'] or 0
    
    paginator = Paginator(productos_list, 10) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'inventario/lista_productos.html', {
        'page_obj': page_obj,
        'is_paginated': page_obj.has_other_pages(),
        'total_productos': paginator.count,
        'query': query,
        'total_valor_stock': total_valor_stock
    })

@login_required
@permission_required('inventario.add_producto', raise_exception=True)
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    producto = form.save()
                    registrar_accion(
                        usuario=request.user,
                        accion='CREAR',
                        modulo='Inventario',
                        detalle=f"Producto '{producto.nombre}' (ID: {producto.id})"
                    )
                messages.success(request, f"✅ Producto '{producto.nombre}' creado correctamente.")
                return redirect('inventario:lista_productos')
            except Exception as e:
                messages.error(request, f"❌ Error al crear: {str(e)}")
        else:
            messages.warning(request, "⚠️ Por favor corrige los errores del formulario.")
    else:
        form = ProductoForm()
    
    return render(request, 'inventario/crear_producto.html', {
        'form': form,
        'titulo': 'Crear Producto'
    })

@login_required
@permission_required('inventario.change_producto', raise_exception=True)
def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                    registrar_accion(
                        usuario=request.user,
                        accion='EDITAR',
                        modulo='Inventario',
                        detalle=f"Producto '{producto.nombre}' (ID: {producto.id})"
                    )
                messages.success(request, f"✅ Producto '{producto.nombre}' actualizado correctamente.")
                return redirect('inventario:lista_productos')
            except Exception as e:
                messages.error(request, f"❌ Error al actualizar: {str(e)}")
        else:
            messages.warning(request, "⚠️ Por favor corrige los errores del formulario.")
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'inventario/editar_producto.html', {
        'form': form,
        'producto': producto
    })

@login_required
@permission_required('inventario.delete_producto', raise_exception=True)
def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    nombre_producto = producto.nombre
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                # ⭐ CORREGIDO: Cambiamos la acción de 'ELIMINAR' a 'DESACTIVAR'
                registrar_accion(
                    usuario=request.user,
                    accion='DESACTIVAR',
                    modulo='Inventario',
                    detalle=f"Producto '{nombre_producto}' (ID: {pk})"
                )
                
                # ⭐ ESTA ES LA LÓGICA DE "SOFT DELETE"
                producto.esta_activo = False
                producto.save()
                
            # ⭐ Mensaje actualizado
            messages.success(request, f"🗑️ Producto '{nombre_producto}' desactivado correctamente.")
        except Exception as e:
            messages.error(request, f"❌ Error al desactivar: {str(e)}")
        return redirect('inventario:lista_productos')
    
    return render(request, 'inventario/eliminar_producto.html', {
        'producto': producto
    })