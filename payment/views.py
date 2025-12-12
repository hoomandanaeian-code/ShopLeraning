from django.http import HttpResponse

from django.shortcuts import get_object_or_404
from payment.services import get_payment_service
from store.models import InVoice


def payment_callback(request, invoice_number):
    invoice = get_object_or_404(InVoice, invoice_number=invoice_number)
    gateway = get_payment_service(invoice.order.payment_method.identifier)
    authority = request.GET.get('Authority')
    result, data = gateway.verify_payment(authority, invoice.amount, invoice_number)

    if result:
        gateway.payment_success(invoice_number=invoice_number, authority=authority, amount=invoice.amount,
                                gateway_response=data)
    else:
        gateway.payment_fail(invoice_number=invoice_number, authority=authority, amount=invoice.amount,
                                gateway_response=data)

    return HttpResponse('Hello,Welcome to Payment Page')
