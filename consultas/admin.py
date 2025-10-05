from django.contrib import admin
from .models import Consulta

@admin.register(Consulta)
class ConsultaAdmin(admin.ModelAdmin):
    list_display = ('paciente', 'medico', 'inicio', 'fim', 'status')
    list_filter = ('status', 'medico')
    search_fields = ('paciente__nome', 'paciente__sobrenome', 'medico__nome', 'medico__sobrenome')
