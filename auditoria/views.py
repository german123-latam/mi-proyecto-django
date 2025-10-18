# auditoria/views.py (ACTUALIZADO)

from django.shortcuts import render
from django.contrib.auth.decorators import login_required, permission_required
from .models import Auditoria
from .forms import AuditoriaFilterForm # <-- Importamos el formulario

@login_required
@permission_required('auditoria.view_auditoria', raise_exception=True)
def lista_auditoria(request):
    # Obtenemos todos los registros por defecto
    registros = Auditoria.objects.all().order_by('-fecha_hora')
    form = AuditoriaFilterForm(request.GET)

    # Si el formulario tiene datos (se aplicó un filtro)
    if form.is_valid():
        usuario = form.cleaned_data.get('usuario')
        if usuario:
            registros = registros.filter(usuario=usuario)
        
        modulo = form.cleaned_data.get('modulo')
        if modulo:
            registros = registros.filter(modulo=modulo)
            
        fecha_inicio = form.cleaned_data.get('fecha_inicio')
        if fecha_inicio:
            registros = registros.filter(fecha_hora__date__gte=fecha_inicio)
            
        fecha_fin = form.cleaned_data.get('fecha_fin')
        if fecha_fin:
            registros = registros.filter(fecha_hora__date__lte=fecha_fin)
            
    return render(request, 'auditoria/lista_auditoria.html', {
        'form': form,
        'registros': registros
    })