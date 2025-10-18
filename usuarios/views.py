# usuarios/views.py (COMPLETO CON MÉTODO ALTERNATIVO)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.models import User
from .forms import UserForm
from auditoria.utils import registrar_accion
from django.contrib import messages
import secrets  # <-- 1. Importamos el módulo secrets
import string   # <-- 2. Importamos el módulo string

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
            
            # --- ¡AQUÍ ESTÁ EL NUEVO MÉTODO! ---
            # 3. Creamos un alfabeto con letras, números y símbolos
            alphabet = string.ascii_letters + string.digits + string.punctuation
            # 4. Generamos una contraseña segura de 12 caracteres usando ese alfabeto
            password = ''.join(secrets.choice(alphabet) for i in range(12))
            
            user.set_password(password)
            user.save()
            form.save_m2m() 
            
            messages.success(request, f'Usuario "{user.username}" creado con éxito. Contraseña temporal: {password}')
            
            registrar_accion(request.user, 'CREAR', 'Usuarios', f'Se creó el usuario {user.username}')
            return redirect('lista_usuarios')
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
            form.save()
            messages.success(request, f'Usuario "{usuario_a_editar.username}" actualizado correctamente.')
            registrar_accion(request.user, 'EDITAR', 'Usuarios', f'Se editó el usuario {usuario_a_editar.username}')
            return redirect('lista_usuarios')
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
        return redirect('lista_usuarios')

    return render(request, 'usuarios/confirmar_desactivacion.html', {'usuario_objetivo': usuario_objetivo})