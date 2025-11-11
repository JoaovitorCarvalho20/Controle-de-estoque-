# estoque/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Quando acessarem '.../estoque/', chama a view 'lista_estoque'
    path('', views.lista_estoque, name='lista_estoque'),
    path('novo/', views.criar_produto, name='criar_produto'),
    path('vender/', views.registrar_venda, name='registrar_venda'),
    path('relatorio/', views.relatorio_vendas, name='relatorio_vendas'),
    path('funcionarios/novo/', views.registrar_funcionario, name='registrar_funcionario'),
    path('clientes/novo/', views.criar_cliente, name='criar_cliente'),
    path('politica-de-seguranca/', views.PoliticaSegurancaView.as_view(), name='politica_seguranca'),
]