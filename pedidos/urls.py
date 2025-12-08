# pedidos/urls.py
from django.urls import path
from . import views

app_name = 'pedidos'

urlpatterns = [
    # --- Rutas del Mesero / Admin ---
    path('', views.lista_pedidos, name='lista_pedidos'),
    path('crear/', views.crear_pedido, name='crear_pedido'),
    path('<int:pk>/editar/', views.editar_pedido, name='editar_pedido'),
    path('<int:pk>/cancelar/', views.cancelar_pedido, name='cancelar_pedido'),
    path('<int:pk>/pagar/', views.registrar_pago, name='registrar_pago'),
    path('<int:pk>/comprobante/', views.generar_comprobante_pdf, name='generar_comprobante_pdf'),

    # --- NUEVAS RUTAS: Módulo del Chef ---
    path('cocina/', views.panel_chef, name='panel_chef'),
    # Agrega esta línea en urlpatterns
    path('caja/', views.panel_caja, name='panel_caja'),
    path('cocina/actualizar/<int:pk>/', views.actualizar_estado_cocina, name='actualizar_estado_cocina'),
]