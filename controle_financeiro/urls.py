from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Autenticação
    path('', views.dashboard, name='dashboard'),  # Página inicial (dashboard)
    path('login/', auth_views.LoginView.as_view(template_name='controle_financeiro/login.html'), name='login'),  # Login
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),  # Logout
    path('register/', views.register, name='register'),  # Registro de novos usuários
    
    # Categorias
    path('categorias/', views.lista_categorias, name='lista_categorias'),  # Listar categorias
    path('categorias/criar/', views.criar_categoria, name='criar_categoria'),  # Criar categoria
    path('categorias/editar/<int:pk>/', views.editar_categoria, name='editar_categoria'),  # Editar categoria
    path('categorias/excluir/<int:pk>/', views.excluir_categoria, name='excluir_categoria'),  # Excluir categoria
    
    # Contas
    path('contas/', views.lista_contas, name='lista_contas'),  # Listar contas
    path('contas/criar/', views.criar_conta, name='criar_conta'),  # Criar conta
    path('contas/editar/<int:pk>/', views.editar_conta, name='editar_conta'),  # Editar conta
    path('contas/excluir/<int:pk>/', views.excluir_conta, name='excluir_conta'),  # Excluir conta
    
    # Transações
    path('transacoes/', views.lista_transacoes, name='lista_transacoes'),  # Listar transações
    path('transacoes/criar/', views.criar_transacao, name='criar_transacao'),  # Criar transação
    path('transacoes/editar/<int:pk>/', views.editar_transacao, name='editar_transacao'),  # Editar transação
    path('transacoes/excluir/<int:pk>/', views.excluir_transacao, name='excluir_transacao'),  # Excluir transação
    
    # Relatórios
    path('relatorios/mensal/', views.relatorio_mensal, name='relatorio_mensal'),  # Relatório mensal
    path('relatorios/fluxo-caixa/', views.relatorio_fluxo_caixa, name='relatorio_fluxo_caixa'),  # Relatório de fluxo de caixa
    path('relatorios/previsao/', views.relatorio_previsao, name='relatorio_previsao'),  # Relatório de previsão financeira
]