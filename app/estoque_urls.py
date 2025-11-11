# estoque/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Quando acessarem a raiz do app de estoque, chama a view 'lista_estoque'
    path('', views.lista_estoque, name='lista_estoque'),
]