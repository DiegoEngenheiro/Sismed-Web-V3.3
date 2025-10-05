from django.urls import path
from . import views

urlpatterns = [
    path('', views.painel_consultas, name='painel_consultas'),
    path('api/events/', views.eventos_json, name='consultas_events'),
    path('novo/', views.novo_agendamento, name='novo_agendamento'),
    path('', views.dashboard_consultas, name='dashboard_consultas'),
    path('painel/', views.painel_relatorios, name='painel'),
    path('painel/', views.painel_relatorios, name='painel_relatorios'),
    path('painel/dados/', views.get_dados_painel, name='get_dados_painel'),
    path('get_dados_painel/', views.get_dados_painel, name='get_dados_painel'),
    path('', views.dashboard_consultas, name='dashboard_consultas'),
    path('listar/', views.listar_consultas, name='listar_consultas'),
    path('novo/', views.novo_agendamento, name='novo_agendamento'),
    path('api/events/', views.eventos_json, name='consultas_events'),
    path('get_dados_painel/', views.get_dados_painel, name='dados_painel'),


]
