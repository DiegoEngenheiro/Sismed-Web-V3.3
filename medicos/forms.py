from django import forms
from .models import Medico

class MedicoForm(forms.ModelForm):
    class Meta:
        model = Medico
        fields = ['nome', 'sobrenome', 'especialidade', 'email', 'celular']
        widgets = {
            'celular': forms.TextInput(attrs={'placeholder': '11-9XXXX-XXXX'}),
            'email': forms.EmailInput(attrs={'placeholder': 'email@exemplo.com'}),
        }
