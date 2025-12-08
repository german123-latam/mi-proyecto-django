# inventario/models.py
from django.db import models
from django.contrib.auth.models import User
# ⛔ IMPORTACIÓN ELIMINADA DE AQUÍ: from pedidos.models import MovimientoInventario

class Producto(models.Model):
    """
    Modelo para gestionar el inventario de productos del restaurante.
    Cada producto tiene stock que se actualiza automáticamente.
    """
    nombre = models.CharField(max_length=100, db_index=True)
    descripcion = models.TextField(blank=True, null=True)
    cantidad = models.PositiveIntegerField(default=0, verbose_name="Cantidad en stock")
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    esta_activo = models.BooleanField(default=True, verbose_name="¿Está activo?")
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

    @property
    def valor_stock(self):
        """Valor total del stock = cantidad × precio unitario"""
        return self.cantidad * self.precio_unitario

    def actualizar_stock(self, cantidad, movimiento='AJUSTE', usuario=None):
        """
        Actualiza el stock de forma segura y registra el movimiento.
        """
        # Validación de stock insuficiente
        if cantidad < 0 and self.cantidad < abs(cantidad):
            raise ValueError(f"Stock insuficiente para {self.nombre}. Disponible: {self.cantidad}")
        
        # Actualizar stock
        self.cantidad += cantidad
        self.save()
        
        # ⭐ ¡CORRECCIÓN!
        # Importamos la clase aquí DENTRO de la función.
        # Esto rompe la importación circular.
        from pedidos.models import MovimientoInventario 
        
        MovimientoInventario.objects.create(
            producto=self,
            cantidad=cantidad,
            tipo_movimiento=movimiento,
            usuario=usuario
        )

    def esta_agotado(self):
        """Retorna True si el producto tiene stock 0"""
        return self.cantidad == 0
    
    def es_stock_bajo(self, umbral=10):
        """Retorna True si el stock está bajo el umbral"""
        return self.cantidad <= umbral