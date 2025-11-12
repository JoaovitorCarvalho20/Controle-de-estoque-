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

### Guia rápido (rodar localmente)
1. Pré-requisitos:
   - Python 3.11 (`python --version`)
   - OpenSSL disponível (`openssl version`; se faltar, instale via `winget install -e --id ShiningLight.OpenSSL.Light`)
   - (Opcional) Git para clonar o repositório.
2. Clonar o projeto e entrar na pasta:
   ```
   git clone https://github.com/<seu-usuario>/Controle-de-estoque-.git
   cd Controle-de-estoque-
   ```
3. (Opcional, mas recomendado) Criar ambiente virtual e ativar:
   ```
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
4. Instalar dependências principais:
   ```
   python -m pip install "django>=5,<6" uvicorn
   ```
5. Aplicar migrações e criar superusuário (opcional):
   ```
   python manage.py migrate
   python manage.py createsuperuser
   ```
6. Gerar certificados de desenvolvimento (ver seção "Certificados locais (OpenSSL)" abaixo).
7. Confiar na CA local (Windows/Chrome/Edge com `certutil`, Firefox via configurações).
8. Subir servidores:
   - HTTP (rotas gerais): `python manage.py runserver 8000`
   - HTTPS (rotas sensíveis): `python -m uvicorn core.asgi:application --host 0.0.0.0 --port 8443 --ssl-keyfile certs/server.key --ssl-certfile certs/server.crt`
9. Acessar:
   - `http://127.0.0.1:8000/estoque/` (HTTP)
   - `https://127.0.0.1:8443/contas/login/` e `https://127.0.0.1:8443/estoque/vender/` (HTTPS)
10. Encerrar os servidores fechando os terminais ou executando `Get-Process python | Stop-Process`.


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


### Certificados locais (OpenSSL)
Utilize o OpenSSL para criar uma CA de desenvolvimento e assinar o certificado do servidor:

1. Crie (ou garanta que exista) a pasta `certs/` na raiz do projeto e dentro dela um arquivo `openssl.cnf` com SAN para `localhost`:
   ```
   [ req ]
   default_bits        = 2048
   distinguished_name  = req_distinguished_name
   req_extensions      = v3_req
   prompt              = no

   [ req_distinguished_name ]
   C  = BR
   ST = SP
   L  = SaoPaulo
   O  = ControleEstoque
   OU = Dev
   CN = localhost

   [ v3_req ]
   keyUsage         = critical, digitalSignature, keyEncipherment
   extendedKeyUsage = serverAuth
   subjectAltName   = @alt_names

   [ alt_names ]
   DNS.1 = localhost
   IP.1  = 127.0.0.1
   ```

2. Gere a CA local:
   ```
   openssl genrsa -out certs/ca.key 4096
   openssl req -x509 -new -nodes -key certs/ca.key -sha256 -days 3650 ^
     -out certs/ca.pem -subj "/C=BR/ST=SP/L=SaoPaulo/O=ControleEstoque/OU=CA/CN=ControleEstoqueCA"
   ```

3. Gere a chave do servidor e o CSR:
   ```
   openssl genrsa -out certs/server.key 2048
   openssl req -new -key certs/server.key -out certs/server.csr -config certs/openssl.cnf
   ```

4. Assine o certificado:
   ```
   openssl x509 -req -in certs/server.csr -CA certs/ca.pem -CAkey certs/ca.key -CAcreateserial ^
     -out certs/server.crt -days 825 -sha256 -extfile certs/openssl.cnf -extensions v3_req
   ```

Os arquivos finais utilizados pelo servidor são `certs/server.key` e `certs/server.crt`. Você pode apagar `server.csr`, `ca.srl` e `certs/openssl.cnf` após a emissão se preferir.

Para confiar na CA local no Windows (Chrome/Edge):
```
certutil -addstore -user Root "C:\Users\joaov\OneDrive\Documentos\GitHub\Controle-de-estoque-\certs\ca.pem"
```

No Firefox: Configurações → Privacidade e Segurança → Certificados → Ver certificados → Autoridades → Importar `ca.pem`.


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
- Uvicorn (ASGI) para HTTPS local
- OpenSSL (CLI) para emitir certificados de desenvolvimento
- `certutil` (Windows) para importar a CA
- (Opcional) WSL/Git Bash, caso prefira executar os comandos OpenSSL fora do PowerShell


### Observações finais
- Em dev mantivemos cookies não `secure` para facilitar HTTP nas demais rotas; em produção use `secure` + HTTPS global.
- Se alterar host/porta, ajuste `SELECTIVE_SSL_PORT` em `settings.py` para refletir a porta HTTPS em desenvolvimento.


