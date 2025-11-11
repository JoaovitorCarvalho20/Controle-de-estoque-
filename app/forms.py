from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Produto, Venda, Cliente

class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = ['nome', 'quantidade', 'preco_custo', 'fornecedor', 'tipo_produto', 'data_validade']
        widgets = {
            'data_validade': forms.DateInput(attrs={'type': 'date'}),
        }

class VendaForm(forms.ModelForm):
    class Meta:
        model = Venda
        fields = ['produto', 'quantidade']
        widgets = {
            'quantidade': forms.NumberInput(attrs={'min': 1}),
        }

class UsuarioRegistroForm(UserCreationForm):
    first_name = forms.CharField(label='Nome', max_length=150)
    email = forms.EmailField(label='E-mail')

    class Meta:
        model = User
        fields = ('username', 'first_name', 'email', 'password1', 'password2')

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['razao_social', 'telefone', 'cnpj']

