from django.conf import settings
from django.http import HttpRequest, HttpResponsePermanentRedirect
from django.utils.deprecation import MiddlewareMixin
from urllib.parse import urlsplit, urlunsplit


class SelectiveSSLRedirectMiddleware(MiddlewareMixin):
    def process_request(self, request: HttpRequest):
        # Apenas força HTTPS nas URLs configuradas
        target_paths = getattr(settings, 'SELECTIVE_SSL_URLS', [])
        if not target_paths:
            return None

        # Se já está seguro, não faz nada
        if request.is_secure():
            return None

        # Verifica se o caminho atual é um dos que exigem HTTPS
        path = request.path
        if not any(path.startswith(p) for p in target_paths):
            return None

        # Monta URL HTTPS preservando host e caminho; em dev, troca a porta se configurada
        scheme = 'https'
        netloc = request.get_host()

        # Ajuste de porta em desenvolvimento (ex.: redirecionar http:8000 -> https:8443)
        port = getattr(settings, 'SELECTIVE_SSL_PORT', None)
        if port:
            host_part = netloc.split(':', 1)[0]
            netloc = f'{host_part}:{port}'

        parts = urlsplit(request.build_absolute_uri())
        secure_url = urlunsplit((scheme, netloc, parts.path, parts.query, parts.fragment))
        return HttpResponsePermanentRedirect(secure_url)

