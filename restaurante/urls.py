# restaurante/urls.py (ACTUALIZADO)

from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView
from . import views

urlpatterns = [
    # ...
    path('auditoria/', include('auditoria.urls')),
    # AÑADIMOS LA NUEVA RUTA
    path('reportes/', include('reportes.urls')),

    path('accounts/', include('django.contrib.auth.urls')),


    path('admin/', admin.site.urls),

    # 1. LA RAÍZ AHORA ES LA PÁGINA DE LOGIN
    #    redirect_authenticated_user=True envía a los usuarios ya logueados al dashboard.
    path('', LoginView.as_view(
            template_name='autenticacion/inicio_sesion.html',
            redirect_authenticated_user=True
        ), name='login'),

    # 2. EL DASHBOARD AHORA VIVE EN SU PROPIA URL
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Rutas de nuestras aplicaciones
    path('autenticacion/', include('autenticacion.urls')),
    path('usuarios/', include('usuarios.urls')),
    path('pedidos/', include('pedidos.urls')),
    path('inventario/', include('inventario.urls')),
    path('auditoria/', include('auditoria.urls')),

    # Incluimos el resto de las URLs de auth (logout, reseteo de contraseña, etc.)
    path('accounts/', include('django.contrib.auth.urls')),
]