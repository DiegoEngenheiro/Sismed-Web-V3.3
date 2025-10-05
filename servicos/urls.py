from django.urls import path
from . import views

urlpatterns = [
    # Página inicial / Dashboard
    path('', views.dashboard, name='dashboard'),

    # Serviços
    path('listar_servico/', views.listar_servico, name="listar_servico"),
    path('novo_servico/', views.novo_servico, name="novo_servico"),
    path('servico/<str:identificador>/', views.servico, name="servico"),
    path('gerar_os/<str:identificador>/', views.gerar_os, name="gerar_os"),
    path('servico_adicional/', views.servico_adicional, name="servico_adicional"),
    path('excluir_servico/<str:identificador>/', views.excluir_servico, name="excluir_servico"),
    path('atualizar_status/<str:identificador>/<str:novo_status>/', views.atualizar_status, name="atualizar_status"),
    

    # Categorias
    path("categorias/nova/", views.criar_categoria_consulta, name="criar_categoria_consulta"),

    # AJAX
    path("disponibilidades/<int:medico_id>/", views.disponibilidades_medico, name="disponibilidades_medico"),
]
