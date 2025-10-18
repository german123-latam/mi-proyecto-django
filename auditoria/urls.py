# auditoria/urls.py
from django.urls import path
from . import views

# app_name = 'auditoria'  <-- ELIMINAMOS ESTA LÍNEA

urlpatterns = [
    path('', views.lista_auditoria, name='lista_auditoria'),
]