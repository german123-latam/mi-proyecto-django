from django.db import models
from django.contrib.auth.models import User
from inventario.models import Producto
from decimal import Decimal
# ⭐ Importamos el modelo de Mesa de la nueva app
from reservas.models import Mesa 

class Pedido(models.Model):
    # ⭐ Estados actualizados para el flujo del Restaurante
    ESTADO_CHOICES = [
        ('Borrador', 'Borrador (Creando)'),
        ('Confirmado', 'Confirmado (Enviado a Cocina)'), # Aquí lo ve el Chef
        ('Cocinando', 'Cocinando (Chef preparando)'),
        ('Listo', 'Listo para Servir'),
        ('Entregado', 'Entregado al Cliente'),
        ('Pagado', 'Pagado y Cerrado'),
        ('Cancelado', 'Cancelado'),
    ]

    nombre_cliente = models.CharField(max_length=150, blank=True, null=True)
    # ⭐ Relación con la Mesa: Un pedido pertenece a una mesa
    mesa = models.ForeignKey(Mesa, on_delete=models.SET_NULL, null=True, blank=True, related_name="pedidos")
    
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='Borrador')
    observaciones = models.TextField(blank=True, null=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    impuestos = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    motivo_cancelacion = models.TextField(blank=True, null=True)

    def __str__(self):
        mesa_info = f"Mesa {self.mesa.numero}" if self.mesa else "Para Llevar/Barra"
        return f'Pedido #{self.id} ({mesa_info}) - {self.estado}'

    def recalcular_totales(self):
        detalles = self.detalles.all()
        subtotal_calculado = sum(item.precio_total for item in detalles)
        impuestos_calculado = subtotal_calculado * Decimal('0.12') # IVA 12%
        self.subtotal = subtotal_calculado
        self.impuestos = impuestos_calculado
        self.total = self.subtotal + self.impuestos
        self.save()

    # ⭐ MÉTODO CLAVE: Esto conecta Pedidos con Inventario
    def confirmar_pedido(self):
        """
        Cambia el estado a Confirmado y descuenta el stock.
        Se debe llamar cuando el mesero envía la comanda a cocina.
        """
        if self.estado != 'Borrador':
            return # Solo procesamos si estaba en borrador
            
        # 1. Descontar del inventario
        for detalle in self.detalles.all():
            # Usamos el método 'actualizar_stock' que YA TIENES en inventario/models.py
            # Le pasamos cantidad negativa para restar
            try:
                detalle.producto.actualizar_stock(
                    cantidad= -detalle.cantidad, # Negativo para restar
                    movimiento='SALIDA',
                    usuario=self.usuario
                )
            except ValueError as e:
                # Si no hay stock, podrías lanzar un error o manejarlo
                raise e 

        # 2. Cambiar estado y liberar/ocupar mesa
        self.estado = 'Confirmado'
        if self.mesa:
            self.mesa.estado = 'OCUPADA'
            self.mesa.save()
            
        self.save()

# (El resto de tus modelos DetallePedido y Pago se quedan igual, están bien)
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

# --- AGREGAR AL FINAL DE pedidos/models.py ---

class MovimientoInventario(models.Model):
    """
    Registra cada entrada, salida o ajuste de stock.
    """
    TIPO_MOVIMIENTO_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SALIDA', 'Salida'),
        ('AJUSTE', 'Ajuste'),
    ]

    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='movimientos')
    cantidad = models.IntegerField() 
    tipo_movimiento = models.CharField(max_length=20, choices=TIPO_MOVIMIENTO_CHOICES)
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        verbose_name = "Movimiento de Inventario"
        ordering = ['-fecha']

    def __str__(self):
        return f'{self.tipo_movimiento} - {self.producto.nombre}'