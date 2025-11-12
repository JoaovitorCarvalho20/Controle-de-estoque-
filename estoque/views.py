from django.shortcuts import render

# Criando a view simples para listar produtos

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required # Importante!
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Sum, F, DecimalField, ExpressionWrapper
from .models import Produto, Venda, Cliente
from django.contrib.auth.forms import UserCreationForm
from .forms import ProdutoForm, VendaForm, UsuarioRegistroForm, ClienteForm
from django.contrib import messages
from django.db import transaction
from django.views.generic import TemplateView

# Esta 'view' só pode ser acessada por quem estiver logado
@login_required 
def lista_estoque(request):
    q = request.GET.get('q')
    produtos = Produto.objects.all() # Busca todos os produtos
    if q:
        produtos = produtos.filter(nome__icontains=q)
    contexto = {
        'lista_de_produtos': produtos,
        'q': q or '',
    }
    # Renderiza o arquivo HTML passando os dados (contexto)
    return render(request, 'estoque/lista_estoque.html', contexto)

@login_required
def criar_produto(request):
    if request.method == 'POST':
        form = ProdutoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('lista_estoque')
    else:
        form = ProdutoForm()
    return render(request, 'estoque/produto_form.html', {'form': form})

@login_required
@transaction.atomic
def registrar_venda(request):
    if request.method == 'POST':
        form = VendaForm(request.POST)
        if form.is_valid():
            venda = form.save(commit=False)
            produto = venda.produto
            if venda.quantidade == 0:
                messages.error(request, 'Quantidade deve ser maior que zero.')
            elif venda.quantidade > produto.quantidade:
                messages.error(request, 'Quantidade solicitada maior que o estoque disponível.')
            else:
                # define o preço unitário no momento da venda (usando preco_custo como base por ora)
                venda.preco_unitario = produto.preco_custo
                produto.quantidade -= venda.quantidade
                produto.save()
                venda.save()
                messages.success(request, 'Venda registrada com sucesso.')
                return redirect('lista_estoque')
    else:
        form = VendaForm()
    return render(request, 'estoque/venda_form.html', {'form': form})

def _is_admin(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(_is_admin)
def relatorio_vendas(request):
    vendas = (
        Venda.objects.select_related('produto')
        .annotate(
            subtotal=ExpressionWrapper(
                F('quantidade') * F('preco_unitario'),
                output_field=DecimalField(max_digits=12, decimal_places=2),
            )
        )
        .order_by('-criado_em')
    )
    total_itens = vendas.aggregate(total=Sum('quantidade'))['total'] or 0
    total_valor = vendas.aggregate(total=Sum('subtotal'))['total'] or 0

    contexto = {
        'vendas': vendas,
        'total_itens': total_itens,
        'total_valor': total_valor,
    }
    return render(request, 'estoque/relatorio_vendas.html', contexto)

@login_required
@user_passes_test(_is_admin)
def registrar_funcionario(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            usuario = form.save(commit=False)
            # Funcionários (vendedores) não são staff por padrão
            usuario.is_staff = False
            usuario.save()
            messages.success(request, 'Funcionário registrado com sucesso.')
            return redirect('lista_estoque')
    else:
        form = UserCreationForm()
    return render(request, 'estoque/registrar_funcionario.html', {'form': form})

def registrar_usuario(request):
    if request.method == 'POST':
        form = UsuarioRegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.is_staff = False
            usuario.save()
            messages.success(request, 'Cadastro realizado com sucesso. Faça o login.')
            return redirect('login')
    else:
        form = UsuarioRegistroForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def criar_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente cadastrado com sucesso.')
            return redirect('lista_estoque')
    else:
        form = ClienteForm()
    return render(request, 'estoque/cliente_form.html', {'form': form})

class PoliticaSegurancaView(TemplateView):
    template_name = "estoque/politica_seguranca.html"
