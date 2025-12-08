# reservas/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Reserva
from .forms import ReservaForm
from datetime import datetime

@login_required
def lista_reservas(request):
    # Separamos las reservas futuras de las pasadas
    hoy = datetime.now()
    reservas_futuras = Reserva.objects.filter(fecha_reserva__gte=hoy).order_by('fecha_reserva')
    reservas_pasadas = Reserva.objects.filter(fecha_reserva__lt=hoy).order_by('-fecha_reserva')[:10] # Solo las ultimas 10

    return render(request, 'reservas/lista_reservas.html', {
        'reservas_futuras': reservas_futuras,
        'reservas_pasadas': reservas_pasadas
    })

@login_required
def crear_reserva(request):
    if request.method == 'POST':
        form = ReservaForm(request.POST)
        if form.is_valid():
            reserva = form.save()
            messages.success(request, f"Reserva creada para {reserva.nombre_cliente} el {reserva.fecha_reserva}")
            return redirect('reservas:lista_reservas')
    else:
        form = ReservaForm()
    
    return render(request, 'reservas/crear_reserva.html', {'form': form, 'titulo': 'Nueva Reserva'})

@login_required
def eliminar_reserva(request, pk):
    reserva = get_object_or_404(Reserva, pk=pk)
    reserva.delete()
    messages.warning(request, "Reserva eliminada.")
    return redirect('reservas:lista_reservas')