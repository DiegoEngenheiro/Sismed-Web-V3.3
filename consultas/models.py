from django.db import models
from django.utils import timezone
from medicos.models import Medico
from clientes.models import Cliente

STATUS_CHOICES = [
    ('pendente', 'Pendente'),
    ('confirmado', 'Confirmado'),
    ('cancelado', 'Cancelado'),
    ('realizada', 'Realizada'),
]

class Consulta(models.Model):
    paciente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    medico = models.ForeignKey(Medico, on_delete=models.CASCADE)
    inicio = models.DateTimeField()
    fim = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendente')
    observacoes = models.TextField(blank=True, null=True)
    valor = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)  # Valor da consulta
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['inicio']

    def __str__(self):
        return f"{self.paciente} — {self.medico} — {self.inicio}"
