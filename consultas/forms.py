from django import forms
from .models import Consulta
from medicos.models import Medico
from clientes.models import Cliente

class ConsultaForm(forms.ModelForm):
    data = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    hora_inicio = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}))
    hora_fim = forms.TimeField(widget=forms.TimeInput(attrs={'type': 'time'}))

    class Meta:
        model = Consulta
        fields = ['paciente', 'medico', 'data', 'hora_inicio', 'hora_fim', 'observacoes', 'status']
