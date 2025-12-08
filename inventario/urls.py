# inventario/urls.py

from django.urls import path
from . import views

# ⭐ RECOMENDADO: Descomenta esto si en tu archivo principal usas include()
app_name = 'inventario'  # Ahora en templates: {% url 'inventario:lista_productos' %}

urlpatterns = [
    path('', views.lista_productos, name='lista_productos'),
    path('crear/', views.crear_producto, name='crear_producto'),
    path('<int:pk>/editar/', views.editar_producto, name='editar_producto'),
    path('<int:pk>/eliminar/', views.eliminar_producto, name='eliminar_producto'),
]