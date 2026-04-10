# apps/api/webhooks/urls.py
from django.urls import path
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

app_name = 'webhooks'


@csrf_exempt
@require_http_methods(["GET", "POST"])
def sms_webhook(request):
    return JsonResponse({'status': 'ok', 'message': 'Webhook received'})


@csrf_exempt
@require_http_methods(["GET", "POST"])
def ussd_webhook(request):
    return JsonResponse({'status': 'ok', 'message': 'USSD webhook received'})


urlpatterns = [
    # Africa's Talking webhooks
    path('africastalking/sms/', sms_webhook, name='africastalking-sms'),
    path('africastalking/ussd/', ussd_webhook, name='africastalking-ussd'),
]