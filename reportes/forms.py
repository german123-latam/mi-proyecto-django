# reportes/forms.py (NUEVO ARCHIVO)

from django import forms

class ReportePedidosForm(forms.Form):
    fecha_inicio = forms.DateField(
        label="Fecha de Inicio",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    fecha_fin = forms.DateField(
        label="Fecha de Fin",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )