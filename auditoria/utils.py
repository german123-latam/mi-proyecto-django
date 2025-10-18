# auditoria/utils.py (CORREGIDO Y ESTANDARIZADO)

from .models import Auditoria

def registrar_accion(usuario, accion, modulo, detalle=''):
    """
    Función central para registrar una acción en la tabla de auditoría.

    Args:
        usuario (User): El usuario que realiza la acción. Puede ser None.
        accion (str): La acción realizada (ej. 'CREAR', 'EDITAR', 'LOGIN_FALLIDO').
        modulo (str): El módulo donde ocurrió la acción (ej. 'Usuarios', 'Inventario').
        detalle (str, optional): Una descripción detallada de la acción.
    """
    Auditoria.objects.create(
        usuario=usuario,
        accion=accion,
        modulo=modulo,
        detalle=detalle
    )