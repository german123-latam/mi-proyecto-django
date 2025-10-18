# inventario/views.py (ACTUALIZADO CON PERMISOS Y FORMS)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from .models import Producto
from .forms import ProductoForm  # <-- 1. Importamos el nuevo formulario
from auditoria.utils import registrar_accion

@login_required
@permission_required('inventario.view_producto', raise_exception=True)
def lista_productos(request):
    productos = Producto.objects.all().order_by('nombre')
    return render(request, 'inventario/lista_productos.html', {'productos': productos})

@login_required
@permission_required('inventario.add_producto', raise_exception=True)
def crear_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            producto = form.save()
            # 2. Estandarizamos el registro de auditoría
            registrar_accion(
                usuario=request.user,
                accion='CREAR',
                modulo='Inventario',
                detalle=f"Se creó el producto '{producto.nombre}' (ID: {producto.id})"
            )
            return redirect('lista_productos') # Asumiendo que esta es tu URL de lista
    else:
        form = ProductoForm()
    
    return render(request, 'inventario/crear_producto.html', {'form': form})

@login_required
@permission_required('inventario.change_producto', raise_exception=True)
def editar_producto(request, pk): # 3. Usamos 'pk' (Primary Key) por convención
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            registrar_accion(
                usuario=request.user,
                accion='EDITAR',
                modulo='Inventario',
                detalle=f"Se editó el producto '{producto.nombre}' (ID: {producto.id})"
            )
            return redirect('lista_productos')
    else:
        form = ProductoForm(instance=producto)

    return render(request, 'inventario/editar_producto.html', {'form': form, 'producto': producto})

@login_required
@permission_required('inventario.delete_producto', raise_exception=True)
def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        nombre_producto = producto.nombre
        id_producto = producto.id
        producto.delete()
        registrar_accion(
            usuario=request.user,
            accion='ELIMINAR',
            modulo='Inventario',
            detalle=f"Se eliminó el producto '{nombre_producto}' (ID: {id_producto})"
        )
        return redirect('lista_productos')
        
    return render(request, 'inventario/eliminar_producto.html', {'producto': producto})