import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "livequiz.settings")

from django.core.asgi import get_asgi_application

django_asgi_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter
from rooms.middleware import JWTAuthMiddleware
import rooms.routing

application = ProtocolTypeRouter(
    {
        "http": django_asgi_app,
        "websocket": JWTAuthMiddleware(
            URLRouter(rooms.routing.url_routes)
        ),
    }
)