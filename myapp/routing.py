from channels.routing import ProtocolTypeRouter, URLRouter
from django.urls import path, re_path
from myapp.consumers import TemperatureAndHumidity

websocket_urlpatterns = [
    path('ws/sensors/', TemperatureAndHumidity.as_asgi()),
]

application = ProtocolTypeRouter({
    'websocket': URLRouter(websocket_urlpatterns),
})
