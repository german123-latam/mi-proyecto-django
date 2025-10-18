# inventario/forms.py (NUEVO ARCHIVO)

from django import forms
from .models import Producto

class ProductoForm(forms.ModelForm):
    """
    Este formulario se crea directamente desde el modelo Producto.
    Django se encargará de la validación y de mostrar los campos correctos.
    """
    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion', 'cantidad', 'precio_unitario']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control'}),
            'precio_unitario': forms.NumberInput(attrs={'class': 'form-control'}),
        }