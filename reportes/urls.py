# reportes/urls.py (NUEVO ARCHIVO)
from django.urls import path
from . import views
app_name = 'reportes'
urlpatterns = [
    path('', views.vista_reporte_pedidos, name='vista_reporte_pedidos'),
]