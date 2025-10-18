# autenticacion/views.py (SIMPLIFICADO)

from django.shortcuts import render

# Ya no necesitamos LoginView ni reverse_lazy

# Mantenemos solo las vistas que realmente son personalizadas
def registro(request):
    return render(request, 'autenticacion/registro.html')