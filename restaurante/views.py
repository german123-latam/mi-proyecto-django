from django.shortcuts import render
from django.contrib.auth.decorators import login_required  # <-- ESTO FALTABA

@login_required
def dashboard(request):
    usuario = request.user
    
    # Verificamos los grupos (roles)
    es_admin = usuario.is_superuser or usuario.groups.filter(name='Administrador').exists()
    es_mesero = usuario.groups.filter(name='Mesero').exists()
    es_cocinero = usuario.groups.filter(name='Cocinero').exists()
    es_cajero = usuario.groups.filter(name='Cajero').exists()
    
    context = {
        'es_admin': es_admin,
        'es_mesero': es_mesero,
        'es_cocinero': es_cocinero,
        'es_cajero': es_cajero,
    }
    return render(request, 'dashboard.html', context)