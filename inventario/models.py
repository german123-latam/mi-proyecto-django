# inventario/models.py (CORREGIDO)

from django.db import models

class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    cantidad = models.PositiveIntegerField(default=0, verbose_name="Cantidad en stock")
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    
    # --- CAMPO AÑADIDO Y CORREGIDO ---
    # auto_now=True hace que este campo se actualice a la fecha y hora actual
    # cada vez que se guarda el objeto.
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nombre