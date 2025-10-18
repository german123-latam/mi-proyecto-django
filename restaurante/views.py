# restaurante/views.py (ACTUALIZADO)

from django.shortcuts import render
from django.contrib.auth.decorators import login_required # <-- 1. IMPORTA ESTO

@login_required # <-- 2. AÑADE EL "GUARDIÁN"
def dashboard(request):
    """
    Esta vista ahora solo será accesible para usuarios autenticados.
    Si un usuario no ha iniciado sesión e intenta entrar, Django lo
    redirigirá automáticamente a la página de login.
    """
    return render(request, 'dashboard.html')

# (Puedes eliminar la función de prueba que creamos antes si aún existe)