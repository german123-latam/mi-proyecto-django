# usuarios/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.models import User
from .forms import UserForm
from auditoria.utils import registrar_accion
from django.contrib import messages
import secrets
import string

@login_required
@permission_required('auth.view_user', raise_exception=True)
def lista_usuarios(request):
    usuarios = User.objects.all().order_by('username')
    return render(request, 'usuarios/lista_usuarios.html', {'usuarios': usuarios})

@login_required
@permission_required('auth.add_user', raise_exception=True)
def crear_usuario(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            
            # --- Generar y setear la contraseña ---
            alphabet = string.ascii_letters + string.digits + string.punctuation
            password = ''.join(secrets.choice(alphabet) for i in range(12))
            user.set_password(password)
            
            # --- Guardar el usuario ---
            user.save()
            
            # --- ⭐ CORRECCIÓN: Asignar el rol manualmente ---
            # (Esto se salta cuando usamos commit=False, así que lo hacemos aquí)
            rol_seleccionado = form.cleaned_data['rol']
            user.groups.add(rol_seleccionado)
            # --- Fin de la corrección ---
            
            messages.success(request, f'Usuario "{user.username}" creado con éxito. Contraseña temporal: {password}')
            
            registrar_accion(request.user, 'CREAR', 'Usuarios', f'Se creó el usuario {user.username}')
            # ⭐ CORREGIDO: Namespace
            return redirect('usuarios:lista_usuarios')
    else:
        form = UserForm()
    
    return render(request, 'usuarios/crear_usuario.html', {'form': form})

@login_required
@permission_required('auth.change_user', raise_exception=True)
def editar_usuario(request, pk):
    usuario_a_editar = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserForm(request.POST, instance=usuario_a_editar)
        if form.is_valid():
            form.save() # <-- Esto funciona perfecto gracias a tu UserForm.save()
            messages.success(request, f'Usuario "{usuario_a_editar.username}" actualizado correctamente.')
            registrar_accion(request.user, 'EDITAR', 'Usuarios', f'Se editó el usuario {usuario_a_editar.username}')
            # ⭐ CORREGIDO: Namespace
            return redirect('usuarios:lista_usuarios')
    else:
        form = UserForm(instance=usuario_a_editar)
    
    return render(request, 'usuarios/editar_usuario.html', {'form': form, 'usuario_a_editar': usuario_a_editar})

@login_required
@permission_required('auth.change_user', raise_exception=True)
def desactivar_reactivar_usuario(request, pk):
    usuario_objetivo = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        usuario_objetivo.is_active = not usuario_objetivo.is_active
        usuario_objetivo.save()
        
        accion = "Desactivó" if not usuario_objetivo.is_active else "Reactivó"
        messages.info(request, f'Se {accion.lower()} al usuario "{usuario_objetivo.username}".')
        registrar_accion(request.user, accion.upper(), 'Usuarios', f'Se {accion.lower()} al usuario {usuario_objetivo.username}')
        # ⭐ CORREGIDO: Namespace
        return redirect('usuarios:lista_usuarios')

    return render(request, 'usuarios/confirmar_desactivacion.html', {'usuario_objetivo': usuario_objetivo})