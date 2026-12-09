"""Turn known setup problems into the API's normal JSON error shape."""
import logging

from .auth_helpers import api_error
from .routines import RoutinesNotInstalled

logger = logging.getLogger(__name__)


class RoutinesNotInstalledMiddleware:
    """A database created before routines.sql existed would otherwise answer with a bare 500,
    which the frontend can only show as "Something went wrong." """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        if isinstance(exception, RoutinesNotInstalled):
            logger.error("%s (%s)", exception, request.path)
            return api_error(503, str(exception))
        return None
