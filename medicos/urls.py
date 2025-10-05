from django.urls import path
from . import views

urlpatterns = [
    path('cadastrar/', views.cadastrar_medico, name='cadastrar_medico'),           # Cadastro médico
    path('listar/', views.listar_medicos, name='listar_medicos'),                  # Lista médicos
    path('disponibilidade/', views.cadastrar_disponibilidade, name='cadastrar_disponibilidade'),  # Agenda
]
