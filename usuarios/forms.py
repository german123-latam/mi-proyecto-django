# usuarios/forms.py (NUEVO ARCHIVO)

from django import forms
from django.contrib.auth.models import User, Group

class UserForm(forms.ModelForm):
    """
    Formulario para crear y editar usuarios.
    """
    # Añadimos un campo para seleccionar el grupo (rol) del usuario.
    # Es un campo de tipo 'ChoiceField' que se llena con los grupos existentes.
    rol = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        label="Rol",
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'rol']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ej. javierp'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ej. Javier'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ej. Pérez'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ej. javier.perez@correo.com'}),
        }
        labels = {
            'username': 'Nombre de usuario',
            'first_name': 'Nombres',
            'last_name': 'Apellidos',
            'email': 'Correo electrónico',
        }

    def __init__(self, *args, **kwargs):
        # Si estamos editando un usuario existente, obtenemos su rol actual.
        user_instance = kwargs.get('instance', None)
        if user_instance and user_instance.pk:
            initial = kwargs.get('initial', {})
            user_group = user_instance.groups.first()
            if user_group:
                initial['rol'] = user_group
            kwargs['initial'] = initial
        
        super(UserForm, self).__init__(*args, **kwargs)

    def save(self, commit=True):
        # Guardamos el usuario y luego manejamos la asignación del grupo.
        user = super().save(commit=False)
        rol_seleccionado = self.cleaned_data['rol']
        
        if commit:
            user.save()
            # Limpiamos los roles anteriores y asignamos el nuevo.
            user.groups.clear()
            user.groups.add(rol_seleccionado)
            
        return user