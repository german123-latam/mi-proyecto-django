# usuarios/urls.py (CORREGIDO)

from django.urls import path
from . import views
app_name = 'usuarios'
urlpatterns = [
    path('', views.lista_usuarios, name='lista_usuarios'),
    path('nuevo/', views.crear_usuario, name='crear_usuario'),
    path('<int:pk>/editar/', views.editar_usuario, name='editar_usuario'),
    
    # path('<int:id>/eliminar/', views.eliminar_usuario, name='eliminar_usuario'), # <-- ESTA LÍNEA ES INCORRECTA
    
    # AÑADIMOS LA RUTA CORRECTA PARA DESACTIVAR/REACTIVAR
    path('<int:pk>/cambiar-estado/', views.desactivar_reactivar_usuario, name='desactivar_reactivar_usuario'),
]