# auditoria/forms.py (NUEVO ARCHIVO)

from django import forms
from django.contrib.auth.models import User

class AuditoriaFilterForm(forms.Form):
    # Campo para filtrar por usuario
    usuario = forms.ModelChoiceField(
        queryset=User.objects.all(),
        required=False,
        label="Usuario",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    # Campo para filtrar por módulo
    modulo = forms.ChoiceField(
        choices=[('', 'Todos')] + [
            ('Pedidos', 'Pedidos'),
            ('Inventario', 'Inventario'),
            ('Usuarios', 'Usuarios'),
            ('Autenticacion', 'Autenticacion'),
            ('Cocina', 'Cocina'),
            ('Caja', 'Caja'),
            ('Reservas', 'Reservas'),
        ],
        required=False,
        label="Módulo",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    # Campos para filtrar por rango de fechas
    fecha_inicio = forms.DateField(
        required=False,
        label="Desde",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    fecha_fin = forms.DateField(
        required=False,
        label="Hasta",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )