from django.contrib import admin

# Registro do modelo Produto no admin do Django 
from django.contrib import admin
from .models import Produto


admin.site.register(Produto)
