"""Health checks for load balancers and orchestrators."""
import logging

from django.db import Error, connection
from django.http import HttpResponse
from django.utils.cache import add_never_cache_headers

logger = logging.getLogger(__name__)


def database_is_up():
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
    except Error:
        logger.exception('Readiness check: the database is not available')
        return False
    return True


class HealthCheckMiddleware:
    """Answer /health/ and /health/ready/ before the rest of Django.

    Probes usually use plain HTTP and an IP address, so these paths must not reach
    the HTTPS redirect or the ALLOWED_HOSTS check. Keep this middleware first.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path_info == '/health/':
            # The process serves requests. No services, so their outages do not restart it
            healthy = True
        elif request.path_info == '/health/ready/':
            healthy = database_is_up()
        else:
            return self.get_response(request)
        response = HttpResponse(
            'ok' if healthy else 'unavailable', content_type='text/plain', status=200 if healthy else 503
        )
        add_never_cache_headers(response)
        return response
