from django.db import models


class Medico(models.Model):
    nome = models.CharField(max_length=100)
    sobrenome = models.CharField(max_length=100)
    especialidade = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    celular = models.CharField(max_length=20, blank=True, null=True)  # Formato: 11-9XXXX-XXXX
    crm = models.CharField(max_length=20, blank=True, null=True)  # Ex: CRM/SP 123456

    def __str__(self):
        return f"{self.nome} {self.sobrenome} - {self.especialidade} ({self.crm})"



#--------------------------------------------------------------------


class DisponibilidadeMedico(models.Model):
    TURNO_CHOICES = [
        ('manha', 'Manhã'),
        ('tarde', 'Tarde'),
        ('noite', 'Noite'),
    ]

    medico = models.ForeignKey(Medico, on_delete=models.CASCADE)
    data = models.DateField()
    turno = models.CharField(max_length=10, choices=TURNO_CHOICES)

    def __str__(self):
        return f"{self.medico.nome} {self.medico.sobrenome} - {self.data} - {self.get_turno_display()}"

