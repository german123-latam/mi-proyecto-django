from django.db import models
from django.contrib.auth.models import User # <-- ¡IMPORTACIÓN CLAVE!

class Auditoria(models.Model):
    # RELACIÓN CON EL USUARIO (permite que sea nulo si el usuario no existe o es eliminado)
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    # QUÉ ACCIÓN SE REALIZÓ (ej. 'CREAR', 'LOGIN_FALLIDO')
    accion = models.CharField(max_length=50) 
    
    # EN QUÉ MÓDULO OCURRIÓ (ej. 'Inventario', 'Autenticacion')
    modulo = models.CharField(max_length=100)
    
    # DETALLE ESPECÍFICO DE LA ACCIÓN
    detalle = models.TextField(blank=True, null=True) # <-- CAMPO NUEVO Y ÚTIL
    
    # CUÁNDO OCURRIÓ
    fecha_hora = models.DateTimeField(auto_now_add=True) # Renombrado para más claridad

    def __str__(self):
        # Maneja el caso en que el usuario sea None
        nombre_usuario = self.usuario.username if self.usuario else "Sistema"
        return f"[{self.fecha_hora.strftime('%Y-%m-%d %H:%M')}] {nombre_usuario} - {self.accion} en {self.modulo}"