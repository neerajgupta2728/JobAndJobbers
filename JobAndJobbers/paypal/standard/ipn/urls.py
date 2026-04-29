from django.http import HttpResponse
from django.urls import path


def paypal_ipn_stub(request):
    return HttpResponse("OK")


urlpatterns = [
    path("", paypal_ipn_stub, name="paypal-ipn"),
]
