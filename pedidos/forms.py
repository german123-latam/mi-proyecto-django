# pedidos/forms.py (VERSIÓN DEFINITIVA FUSIONADA)

from django import forms
from django.forms import inlineformset_factory
from .models import Pedido, DetallePedido, Pago
# 1. IMPORTAMOS EL MODELO PRODUCTO PARA FILTRAR
from inventario.models import Producto 

class PedidoForm(forms.ModelForm):
    """
    Formulario para los datos principales del Pedido.
    """
    class Meta:
        model = Pedido
        fields = ['nombre_cliente', 'mesa', 'observaciones']
        widgets = {
            'nombre_cliente': forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Nombre del cliente para el pedido'}
            ),
            'mesa': forms.Select(attrs={'class': 'form-select'}),
            'observaciones': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Anotaciones especiales para la cocina...'}
            ),
        }
        labels = {
            'nombre_cliente': 'Nombre del Cliente',
            'observaciones': 'Observaciones del Pedido'
        }

class DetallePedidoForm(forms.ModelForm):
    """
    Formulario para cada línea de detalle de un Pedido.
    """
    class Meta:
        model = DetallePedido
        fields = ['producto', 'cantidad']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        }

    # 2. AGREGAMOS ESTE MÉTODO MÁGICO PARA FILTRAR EL STOCK
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo mostramos productos activos Y con stock mayor a 0
        # Así evitas el error de "pedir lo que no hay"
        self.fields['producto'].queryset = Producto.objects.filter(esta_activo=True, cantidad__gt=0)

DetallePedidoFormSet = inlineformset_factory(
    Pedido,
    DetallePedido,
    form=DetallePedidoForm,
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True,
)

class PagoForm(forms.ModelForm):
    """
    Formulario para registrar un pago.
    """
    class Meta:
        model = Pago
        fields = ['monto', 'metodo_pago']
        widgets = {
            'monto': forms.NumberInput(attrs={'class': 'form-control'}),
            'metodo_pago': forms.Select(attrs={'class': 'form-select'}),
        }