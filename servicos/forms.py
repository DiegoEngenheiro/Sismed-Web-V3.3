from django import forms
from .models import Servico, CategoriaConsulta, ServicoAdicional
from clientes.models import Cliente
from medicos.models import Medico

class FormServico(forms.ModelForm):
    cliente = forms.ModelChoiceField(
        queryset=Cliente.objects.all(),
        required=True,
        label="Cliente",
        widget=forms.Select(attrs={"class": "form-control"})
    )
    
    medico = forms.ModelChoiceField(
        queryset=Medico.objects.all(),
        required=True,
        label="Médico",
        widget=forms.Select(attrs={"class": "form-control", "id": "medico-select"})
    )
    
    categoria_consulta = forms.ModelMultipleChoiceField(
        queryset=CategoriaConsulta.objects.all(),
        required=True,
        label="Categoria(s)",
        widget=forms.SelectMultiple(attrs={'class': 'form-control'})
    )

    servicos_adicionais = forms.ModelMultipleChoiceField(
        queryset=ServicoAdicional.objects.all(),
        required=False,
        label="Serviços Adicionais",
        widget=forms.SelectMultiple(attrs={'class': 'form-control'})
    )

    titulo = forms.CharField(
        required=True,
        label="Título da Consulta",
        initial="Consulta",
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    preco = forms.DecimalField(
        required=True,
        max_digits=10,
        decimal_places=2,
        label="Valor da Consulta",
        widget=forms.NumberInput(attrs={"class": "form-control", "placeholder": "Ex: 150.00"})
    )

    class Meta:
        model = Servico
        fields = [
            "cliente",
            "medico",
            "categoria_consulta",
            "data_agendada",
            "horario",
            "local",
            "servicos_adicionais",
            "titulo",
            "preco",
        ]
        widgets = {
            "data_agendada": forms.DateInput(attrs={"type": "date", "class": "form-control", "id": "data-agendada"}),
            "horario": forms.TimeInput(attrs={"type": "time", "class": "form-control"}),
            "local": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Corrige a exibição das categorias para mostrar o texto completo
        self.fields['categoria_consulta'].label_from_instance = lambda obj: obj.get_titulo_display()

        # Corrige a exibição do cliente para mostrar nome completo + CPF
        self.fields['cliente'].label_from_instance = lambda obj: f"{obj.nome} {obj.sobrenome} - CPF: {obj.cpf}"
