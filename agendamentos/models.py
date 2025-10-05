from django.db import models
from clientes.models import Cliente
from medicos.models import Medico, DisponibilidadeMedico

class Agendamento(models.Model):
    paciente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    medico = models.ForeignKey(Medico, on_delete=models.CASCADE)
    data_hora = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=[('pendente', 'Pendente'), ('confirmado', 'Confirmado'), ('cancelado', 'Cancelado')],
        default='pendente'
    )

    def __str__(self):
        return f"{self.paciente} com {self.medico} em {self.data_hora}"

    def save(self, *args, **kwargs):
        disponibilidade = DisponibilidadeMedico.objects.filter(
            medico=self.medico,
            data=self.data_hora.date(),
            hora_inicio__lte=self.data_hora.time(),
            hora_fim__gte=self.data_hora.time()
        ).exists()

        if not disponibilidade:
            raise ValueError("Médico não disponível nesse horário.")

        super().save(*args, **kwargs)
