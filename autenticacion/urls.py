# autenticacion/urls.py (SIMPLIFICADO)

from django.urls import path
from .views import registro

# Ya no necesitamos LoginView ni LogoutView aquí

urlpatterns = [
    # Mantenemos solo las URLs específicas de nuestra app, como el registro
    path('registro/', registro, name='registro'),
]