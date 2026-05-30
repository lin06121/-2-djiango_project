import json

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer


def sensor_data(request):
    return render(request, "index.html")


@csrf_exempt
def post_data(request):
    if request.method != "POST":
        return JsonResponse(
            {"error": "Only POST requests are allowed."},
            status=405
        )

    try:
        data = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Invalid JSON."},
            status=400
        )

    temperature = data.get("temperature")
    humidity = data.get("humidity")

    if temperature is None or humidity is None:
        return JsonResponse(
            {"error": "temperature and humidity are required."},
            status=400
        )

    payload = {
        "temperature": temperature,
        "humidity": humidity,
    }

    channel_layer = get_channel_layer()

    async_to_sync(channel_layer.group_send)(
        "sensor_data",
        {
            "type": "sensor.update",
            "data": payload,
        }
    )

    return JsonResponse({
        "status": "ok",
        "data": payload,
    })