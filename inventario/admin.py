# inventario/admin.py (CORREGIDO)

from django.contrib import admin
from .models import Producto

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    # Ahora solo mostramos los campos que realmente existen en el modelo
    list_display = ('nombre', 'cantidad', 'precio_unitario')
    search_fields = ('nombre',)