"""Formularios de autenticacion para Loop."""
from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User


class LoopSignUpForm(UserCreationForm):
    """Registro: usuario (min 6) + contrasena (min 8). Sin email."""

    username = forms.CharField(
        min_length=6,
        max_length=150,
        label='Nombre de usuario',
        widget=forms.TextInput(attrs={
            'placeholder': 'Minimo 6 caracteres',
            'autofocus': 'autofocus',
            'autocomplete': 'username',
        }),
        help_text='',
        error_messages={
            'min_length': 'El nombre de usuario debe tener al menos 6 caracteres.',
            'unique': 'Ese nombre de usuario ya esta tomado, prueba con otro.',
        },
    )
    password1 = forms.CharField(
        min_length=8,
        label='Contrasena',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Minimo 8 caracteres',
            'autocomplete': 'new-password',
        }),
        help_text='',
        error_messages={
            'min_length': 'La contrasena debe tener al menos 8 caracteres.',
        },
    )
    password2 = forms.CharField(
        min_length=8,
        label='Confirmar contrasena',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Repite tu contrasena',
            'autocomplete': 'new-password',
        }),
        help_text='',
    )

    class Meta:
        model = User
        fields = ('username', 'password1', 'password2')

    def clean_password2(self):
        p1 = self.cleaned_data.get('password1')
        p2 = self.cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Las contrasenas no coinciden.')
        return p2

    def _post_clean(self):
        # Saltamos validate_password() de Django para respetar la regla unica
        # del usuario: minimo 8 caracteres y nada mas.
        super(UserCreationForm, self)._post_clean()


class LoopLoginForm(AuthenticationForm):
    """Login con usuario + contrasena, mismos placeholders/estilo."""

    username = forms.CharField(
        max_length=150,
        label='Nombre de usuario',
        widget=forms.TextInput(attrs={
            'placeholder': 'Tu nombre de usuario',
            'autofocus': 'autofocus',
            'autocomplete': 'username',
        }),
    )
    password = forms.CharField(
        label='Contrasena',
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Tu contrasena',
            'autocomplete': 'current-password',
        }),
    )

    error_messages = {
        'invalid_login': 'Usuario o contrasena incorrectos.',
        'inactive': 'Esta cuenta esta deshabilitada.',
    }
