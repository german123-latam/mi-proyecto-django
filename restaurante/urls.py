# restaurante/urls.py

from django.contrib import admin
from django.urls import path, include
from django.contrib.auth.views import LoginView
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', LoginView.as_view(
            template_name='autenticacion/inicio_sesion.html',
            redirect_authenticated_user=True
        ), name='login'),

    path('dashboard/', views.dashboard, name='dashboard'),
    
    # --- RUTAS DE LAS APPS ---
    path('autenticacion/', include('autenticacion.urls')),
    path('usuarios/', include('usuarios.urls')),
    path('pedidos/', include('pedidos.urls')),
    path('inventario/', include('inventario.urls')),
    path('auditoria/', include('auditoria.urls')),
    path('reportes/', include('reportes.urls')),
    
    # ⬇️ ESTA ES LA LÍNEA QUE TE FALTABA ⬇️
    path('reservas/', include('reservas.urls')), 

    path('accounts/', include('django.contrib.auth.urls')),
]