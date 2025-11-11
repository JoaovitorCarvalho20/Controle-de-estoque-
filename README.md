## Gerenciamento de Estoque — Documentação de Implementação

### Visão geral
Este projeto implementa:
- Autenticação (login/logout), registro de usuários e níveis de acesso (admin vs vendedor).
- Cadastro de produtos e clientes.
- Fluxo de venda com baixa de estoque e registro de vendas.
- Relatório de vendas restrito a administradores.
- Busca/filtragem de produtos.
- HTTPS seletivo apenas para as rotas sensíveis (login e venda) no ambiente de desenvolvimento.


### Estrutura
- App principal: `core`
- App de negócio: `estoque`
- Templates: pasta `template/` configurada em `core/settings.py`


### Modelos (estoque/models.py)
- `Produto`: `nome`, `quantidade`, `preco_custo`, `fornecedor`, `tipo_produto`, `data_validade`
- `Venda`: `produto` (FK), `quantidade`, `preco_unitario`, `criado_em`
- `Cliente`: `razao_social`, `telefone`, `cnpj` (único)

Gerar e aplicar migrações:
```
python manage.py makemigrations
python manage.py migrate
```


### Formulários (estoque/forms.py)
- `ProdutoForm` (ModelForm)
- `VendaForm` (produto, quantidade)
- `UsuarioRegistroForm` (UserCreationForm com `first_name` e `email`)
- `ClienteForm` (ModelForm)


### Views (estoque/views.py)
- `lista_estoque` (login): lista produtos e aceita filtro `?q=termo`
- `criar_produto` (login): cria produto (UI mostra link apenas a admin)
- `registrar_venda` (login): valida estoque, baixa quantidade e registra venda (com transação)
- `relatorio_vendas` (admin): lista vendas e mostra totais
- `registrar_funcionario` (admin): cria usuário (não-staff por padrão)
- `registrar_usuario`: registro público para vendedores (não-staff)
- `criar_cliente` (login): cadastro de cliente


### URLs
- `core/urls.py`
  - `''` → redirect `/estoque/`
  - `contas/` → `django.contrib.auth.urls`
  - `contas/registrar/` → `registrar_usuario`
  - `estoque/` → `estoque.urls`

- `estoque/urls.py`
  - `''` → `lista_estoque`
  - `'novo/'` → `criar_produto`
  - `'vender/'` → `registrar_venda`
  - `'relatorio/'` → `relatorio_vendas`
  - `'funcionarios/novo/'` → `registrar_funcionario`
  - `'clientes/novo/'` → `criar_cliente`


### Templates principais
- `template/registration/login.html`: login + link “Registrar-se”
- `template/registration/register.html`: registro de usuário
- `template/estoque/lista_estoque.html`: lista, busca, links condicionais por `user.is_staff`, botão de logout (POST)
- `template/estoque/produto_form.html`: cadastro de produto
- `template/estoque/venda_form.html`: venda (com mensagens)
- `template/estoque/relatorio_vendas.html`: relatório (tabela + totais)
- `template/estoque/registrar_funcionario.html`: registro de funcionário
- `template/estoque/cliente_form.html`: cadastro de cliente


### Autenticação e acessos
- Login: `/contas/login/`
- Logout: `/contas/logout/` (POST)
- Registro público: `/contas/registrar/` (cria usuário não-staff/vendedor)
- Registro de funcionário (admin): `/estoque/funcionarios/novo/`
- Pós-login: `LOGIN_REDIRECT_URL = '/estoque/'`


### Níveis de acesso
- Admin (`is_staff`/`is_superuser`): vê “Cadastrar Produto” e “Relatório de Vendas”, acessa rotas administrativas.
- Vendedor (não-staff): lista/busca produtos, faz vendas, cadastra clientes; não acessa relatórios/registro de funcionário.


### HTTPS seletivo (somente rotas sensíveis em dev)
- Middleware: `core/middleware.py` → `SelectiveSSLRedirectMiddleware`
  - Redireciona para HTTPS apenas em `SELECTIVE_SSL_URLS` (definidas em `settings.py`).
  - Em dev, redireciona para a porta `8443`.

- Configuração em `core/settings.py`:
  - Em `MIDDLEWARE` adicionamos: `core.middleware.SelectiveSSLRedirectMiddleware`
  - Flags:
    ```python
    SELECTIVE_SSL_URLS = ['/contas/login/', '/estoque/vender/']
    SELECTIVE_SSL_PORT = 8443 if DEBUG else None
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    ```
  - Removido redireciono global (páginas não sensíveis ficam em HTTP no dev).


### Certificados locais (sem OpenSSL)
Geramos certificados com Python `cryptography`:
- Script: `generate_certs.py`
- Saída em `certs/`:
  - `ca.key`, `ca.pem` (Autoridade Certificadora local)
  - `server.key`, `server.crt` (SAN para `localhost` e `127.0.0.1`), assinados pela CA

Instalar dependência e gerar:
```
pip install cryptography
python generate_certs.py
```

Confiar na CA (Windows → Chrome/Edge):
```
certutil -addstore -user Root "C:\Users\joao.carvalho\Desktop\Gerenciamento de estoque\certs\ca.pem"
```

No Firefox, importe `ca.pem` em Configurações → Privacidade e Segurança → Certificados → Ver certificados → Autoridades.


### Servidores em desenvolvimento
- HTTPS (Uvicorn/ASGI):
  ```
  pip install uvicorn
  uvicorn core.asgi:application --host 0.0.0.0 --port 8443 --ssl-keyfile certs/server.key --ssl-certfile certs/server.crt
  ```
  - Acesse rotas sensíveis em HTTPS:
    - `https://127.0.0.1:8443/contas/login/`
    - `https://127.0.0.1:8443/estoque/vender/`

- HTTP (Django runserver):
  ```
  python manage.py runserver 8000
  ```
  - Acesse rotas não sensíveis em HTTP:
    - `http://127.0.0.1:8000/estoque/`


### Produção (recomendação)
- Proxy reverso (Nginx/Traefik/ALB) terminando TLS com certificado público (Let’s Encrypt).
- Django por trás (gunicorn/uvicorn), com:
  - `DEBUG=False`
  - `ALLOWED_HOSTS` configurado para o domínio
  - Flags de segurança globais (HTTPS obrigatório, cookies `secure`, HSTS). O proxy deve setar `X-Forwarded-Proto=https`.


### Comandos úteis
```
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 8000
uvicorn core.asgi:application --host 0.0.0.0 --port 8443 --ssl-keyfile certs/server.key --ssl-certfile certs/server.crt
```


### Ferramentas e bibliotecas
- Django 5.2.x
- Python `cryptography` (x509/RSA)
- Uvicorn (ASGI) para HTTPS local
- `certutil` (Windows) para importar a CA
- (Opcional) OpenSSL/Chocolatey, caso prefira gerar certificados com OpenSSL


### Observações finais
- Em dev mantivemos cookies não `secure` para facilitar HTTP nas demais rotas; em produção use `secure` + HTTPS global.
- Se alterar host/porta, ajuste `SELECTIVE_SSL_PORT` em `settings.py` para refletir a porta HTTPS em desenvolvimento.


