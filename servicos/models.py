from django.db import models
from clientes.models import Cliente
from medicos.models import Medico
import uuid
from django.db.models import Sum


# -------------------- CATEGORIA DE CONSULTA --------------------
class CategoriaConsulta(models.Model):
    TITULO_CHOICES = [
        ('consulta_geral', 'Consulta Geral'),
        ('consulta_especializada', 'Consulta Especializada'),
        ('exame', 'Exame'),
        ('outro', 'Outro'),
        ('Ortopedista', 'Ortopedista'),
        ('Clínico', 'Clínico'),
        ('Ginecologista', 'Ginecologista'),
        ('Otorrinolaringologista', 'Otorrinolaringologista'),
        ('Pediatra', 'Pediatra')
    ]
    titulo = models.CharField(max_length=100, choices=TITULO_CHOICES)
    preco = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.get_titulo_display()} - R$ {self.preco}"


# -------------------- SERVIÇO ADICIONAL --------------------
class ServicoAdicional(models.Model):
    titulo = models.CharField(max_length=100)
    descricao = models.TextField(blank=True, null=True)
    preco = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.titulo} - R$ {self.preco}"


# -------------------- SERVIÇO --------------------
class Servico(models.Model):
    STATUS_CHOICES = [
        ('pendente', 'Pendente'),
        ('realizada', 'Realizada'),
        ('cancelada', 'Cancelada')
    ]

    identificador = models.CharField(
        max_length=50,
        unique=True,
        default=uuid.uuid4,  # cada registro terá um valor único automaticamente
        editable=False
    )
    titulo = models.CharField(max_length=200)
    cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True)
    data_agendada = models.DateField()
    horario = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendente')
    medico = models.ForeignKey(Medico, on_delete=models.SET_NULL, null=True)
    local = models.CharField(max_length=200, blank=True, null=True)
    protocole = models.CharField(max_length=50, blank=True, null=True)
    preco = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # valor base da consulta

    categoria_consulta = models.ManyToManyField(CategoriaConsulta, blank=True)
    servicos_adicionais = models.ManyToManyField(ServicoAdicional, blank=True)


    def __str__(self):
        return f"{self.titulo} ({self.identificador})"

    @property
    def preco_total(self):
        """
        Calcula dinamicamente o valor total do serviço,
        somando categorias e serviços adicionais.
        """
        adicionais = self.servicos_adicionais.aggregate(total=Sum('preco'))['total'] or 0
        return self.preco + adicionais
