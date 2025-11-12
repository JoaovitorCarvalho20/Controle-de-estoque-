from django.db import models
# estoque/models.py
from django.db import models
from django.utils import timezone

class Produto(models.Model):
    nome = models.CharField(max_length=100)
    quantidade = models.PositiveIntegerField(default=0)
    preco_custo = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    fornecedor = models.CharField(max_length=100, blank=True, null=True)
    tipo_produto = models.CharField(max_length=50, blank=True, null=True)
    data_validade = models.DateField(blank=True, null=True)


    def __str__(self):
        return f"{self.nome} (Qtd: {self.quantidade})"

class Venda(models.Model):
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name='vendas')
    quantidade = models.PositiveIntegerField()
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    criado_em = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Venda de {self.quantidade} x {self.produto.nome} em {self.criado_em:%d/%m/%Y %H:%M}"

class Cliente(models.Model):
    razao_social = models.CharField(max_length=150)
    telefone = models.CharField(max_length=30)
    cnpj = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return f"{self.razao_social} - {self.cnpj}"
