# autenticacion/signals.py

from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver
from auditoria.utils import registrar_accion # Importamos nuestra función de auditoría
from django.contrib.auth.models import User

@receiver(user_logged_in)
def registrar_inicio_sesion(sender, request, user, **kwargs):
    """
    Esta función se ejecuta cuando la señal 'user_logged_in' es enviada por Django.
    Registra un inicio de sesión exitoso.
    """
    registrar_accion(
        usuario=user,
        accion='LOGIN_EXITOSO',
        modulo='Autenticacion',
        detalle=f'El usuario {user.username} ha iniciado sesión.'
    )

@receiver(user_logged_out)
def registrar_cierre_sesion(sender, request, user, **kwargs):
    """
    Esta función se ejecuta con la señal 'user_logged_out'.
    Registra el cierre de sesión.
    """
    if user:
        registrar_accion(
            usuario=user,
            accion='LOGOUT',
            modulo='Autenticacion',
            detalle=f'El usuario {user.username} ha cerrado sesión.'
        )

@receiver(user_login_failed)
def registrar_fallo_login(sender, credentials, request, **kwargs):
    """
    Esta función se ejecuta con la señal 'user_login_failed'.
    Registra un intento de login fallido.
    """
    # El nombre de usuario viene en el diccionario 'credentials'
    username = credentials.get('username', 'desconocido')
    
    # Buscamos si el usuario existe para asociar el fallo a una cuenta
    user = User.objects.filter(username=username).first()

    registrar_accion(
        usuario=user,  # Será None si el usuario no existe
        accion='LOGIN_FALLIDO',
        modulo='Autenticacion',
        detalle=f'Intento de inicio de sesión fallido para el usuario: {username}.'
    )