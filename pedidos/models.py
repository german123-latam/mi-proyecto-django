# pedidos/models.py (CORREGIDO Y COMPLETO)

from django.db import models
from django.contrib.auth.models import User
from inventario.models import Producto
from decimal import Decimal # <-- 1. IMPORTAMOS LA CLASE Decimal

class Pedido(models.Model):
    ESTADO_CHOICES = [
        ('Borrador', 'Borrador'),
        ('Confirmado', 'Confirmado'),
        ('Pagado', 'Pagado'),
        ('Entregado', 'Entregado'),
        ('Cancelado', 'Cancelado'),
    ]

    # --- CAMPOS DEL PEDIDO ---
    nombre_cliente = models.CharField(max_length=150, blank=True, null=True, verbose_name="Nombre del Cliente")
    motivo_cancelacion = models.TextField(blank=True, null=True, verbose_name="Motivo de Cancelación")
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='Borrador')
    observaciones = models.TextField(blank=True, null=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    impuestos = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Pedido #{self.id} para {self.nombre_cliente or "Cliente"} - {self.estado}'

    def recalcular_totales(self):
        detalles = self.detalles.all()
        subtotal_calculado = sum(item.precio_total for item in detalles)
        
        # --- 2. ¡CORRECCIÓN CLAVE! ---
        # Usamos Decimal('0.12') en lugar del float 0.12
        impuestos_calculado = subtotal_calculado * Decimal('0.12')
        
        self.subtotal = subtotal_calculado
        self.impuestos = impuestos_calculado
        self.total = self.subtotal + self.impuestos
        self.save()

class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, related_name='detalles', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    precio_total = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    def save(self, *args, **kwargs):
        self.precio_total = self.precio_unitario * self.cantidad
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.cantidad} x {self.producto.nombre}'
class Pago(models.Model):
    """
    Representa un pago realizado para un pedido específico.
    """
    METODO_PAGO_CHOICES = [
        ('Efectivo', 'Efectivo'),
        ('Tarjeta de Crédito', 'Tarjeta de Crédito'),
        ('Tarjeta de Débito', 'Tarjeta de Débito'),
        ('Transferencia', 'Transferencia'),
    ]

    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='pagos')
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=50, choices=METODO_PAGO_CHOICES)
    fecha_pago = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Pago de ${self.monto} para el Pedido #{self.pedido.id}'