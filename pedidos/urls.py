# pedidos/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_pedidos, name='lista_pedidos'),
    # Ruta para la página de creación
    path('crear/', views.crear_pedido, name='crear_pedido'),
    # Ruta para la página de edición, que espera la Primary Key (pk) del pedido
    path('<int:pk>/editar/', views.editar_pedido, name='editar_pedido'),
    path('<int:pk>/cancelar/', views.cancelar_pedido, name='cancelar_pedido'),
    # AÑADIMOS LA NUEVA RUTA DE PAGO
    path('<int:pk>/pagar/', views.registrar_pago, name='registrar_pago'),
    # Podrías añadir una ruta para eliminar si es necesario más adelante
    # path('<int:pk>/eliminar/', views.eliminar_pedido, name='eliminar_pedido'),
    path('<int:pk>/comprobante/', views.generar_comprobante_pdf, name='generar_comprobante_pdf'),
]