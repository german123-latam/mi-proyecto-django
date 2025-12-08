# reservas/forms.py
from django import forms
from .models import Reserva

class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = ['mesa', 'nombre_cliente', 'fecha_reserva', 'cantidad_personas', 'telefono', 'estado']
        widgets = {
            'fecha_reserva': forms.DateTimeInput(attrs={
                'class': 'form-control', 
                'type': 'datetime-local'  # <-- Esto activa el selector de fecha y hora del navegador
            }),
            'mesa': forms.Select(attrs={'class': 'form-select'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'nombre_cliente': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'cantidad_personas': forms.NumberInput(attrs={'class': 'form-control'}),
        }