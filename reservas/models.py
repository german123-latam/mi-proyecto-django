from django.db import models

class Mesa(models.Model):
    numero = models.PositiveIntegerField(unique=True, verbose_name="Número de Mesa")
    capacidad = models.PositiveIntegerField(default=2, verbose_name="Capacidad de Personas")
    
    # Estado simple para saber si se puede reservar ahora mismo
    DISPONIBLE = 'DISPONIBLE'
    OCUPADA = 'OCUPADA'
    ESTADO_CHOICES = [
        (DISPONIBLE, 'Disponible'),
        (OCUPADA, 'Ocupada'),
    ]
    estado = models.CharField(max_length=15, choices=ESTADO_CHOICES, default=DISPONIBLE)

    def __str__(self):
        return f"Mesa {self.numero} ({self.capacidad} pers.)"

class Reserva(models.Model):
    mesa = models.ForeignKey(Mesa, on_delete=models.CASCADE, related_name='reservas')
    nombre_cliente = models.CharField(max_length=100)
    fecha_reserva = models.DateTimeField()
    cantidad_personas = models.PositiveIntegerField()
    telefono = models.CharField(max_length=20, blank=True, null=True)
    
    # Para saber si la reserva sigue activa
    ESTADO_CHOICES = [
        ('PENDIENTE', 'Pendiente'),
        ('CONFIRMADA', 'Confirmada'),
        ('CANCELADA', 'Cancelada'),
        ('COMPLETADA', 'Completada'), # Cuando ya llegaron y están comiendo
    ]
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PENDIENTE')

    def __str__(self):
        return f"Reserva: {self.nombre_cliente} - Mesa {self.mesa.numero} - {self.fecha_reserva}"