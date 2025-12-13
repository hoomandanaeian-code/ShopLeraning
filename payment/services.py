import json
from abc import ABC, abstractmethod

from django.http import JsonResponse
from django.shortcuts import redirect
from ShopLeraning import settings
import requests
from payment.models import Transaction
from store.models import InVoice


def get_payment_service(identifier):
    if identifier == 'paypal':
        return PaypalGateway()

    elif identifier == 'zarinpal':
        return ZarinpalPayment()

    elif identifier == 'google':
        return GooglePayment()

    elif identifier == 'strip':
        return StripePayment()

    elif identifier == 'crypto':
        return CryptoPayment()

    else:
        raise ValueError('Unknown Payment')


class BasePaymentGateway(ABC):
    @abstractmethod
    def initiate_payment(self, amount, transaction_code, return_url):
        raise NotImplementedError

    @abstractmethod
    def verify_payment(self, authority, amount, transaction_code):
        raise NotImplementedError

    @abstractmethod
    def payment_success(self, authority, amount, transaction_code, gateway_response):
        raise NotImplementedError

    @abstractmethod
    def payment_fail(self, authority, amount, transaction_code, gateway_response):
        raise NotImplementedError


# ------------------------------------------------------------------------------
class CryptoPayment(BasePaymentGateway):

    def initiate_payment(self, amount, transaction_code, return_url):
        pass

    def verify_payment(self, authority, amount, transaction_code):
        pass

    def payment_success(self, authority, amount, transaction_code, gateway_response):
        pass

    def payment_fail(self, authority, amount, transaction_code, gateway_response):
        pass


# ------------------------------------------------------------------------------

class PaypalGateway(BasePaymentGateway):
    def initiate_payment(self, amount, transaction_code, return_url):
        pass

    def verify_payment(self, authority, amount, transaction_code):
        pass

    def payment_success(self, authority, amount, transaction_code, gateway_response):
        pass

    def payment_fail(self, authority, amount, transaction_code, gateway_response):
        pass


# ------------------------------------------------------------------------------


class GooglePayment(BasePaymentGateway):
    def initiate_payment(self, amount, transaction_code, return_url):
        pass

    def verify_payment(self, authority, amount, transaction_code):
        pass

    def payment_success(self, authority, amount, transaction_code, gateway_response):
        pass

    def payment_fail(self, authority, amount, transaction_code, gateway_response):
        pass


# ------------------------------------------------------------------------------

class StripePayment(BasePaymentGateway):

    def initiate_payment(self, amount, transaction_code, return_url):
        pass

    def verify_payment(self, authority, amount, transaction_code):
        pass

    def payment_success(self, authority, amount, transaction_code, gateway_response):
        pass

    def payment_fail(self, authority, amount, transaction_code, gateway_response):
        pass


# ------------------------------------------------------------------------------

class ZarinpalPayment(BasePaymentGateway):

    def payment_fail(self, authority, amount, transaction_code, gateway_response):
        pay_fail_general(transaction_code, authority, amount, gateway_response)

    def payment_success(self, authority, amount, transaction_code, gateway_response):
        pay_success_general(transaction_code, amount, gateway_response)

    def initiate_payment(self, amount, transaction_code, return_url):
        if settings.SANDBOX:
            sandbox = 'sandbox.'
        else:
            sandbox = 'payment.'

        ZP_API_REQUEST = f"https://{sandbox}zarinpal.com/pg/v4/payment/request.json"
        ZP_API_STARTPAY = f"https://{sandbox}zarinpal.com/pg/StartPay/"

        new_amount = amount
        description = "فاکتور شماره 5"
        phone = '09129999999'

        data = {
            "merchant_id": settings.MERCHANT,
            "amount": new_amount,
            "description": description,
            "mobile": phone,
            "callback_url": return_url,
        }
        data = json.dumps(data)
        headers = {'content-type': 'application/json', 'content-length': str(len(data))}
        try:
            response = requests.post(ZP_API_REQUEST, data=data, headers=headers, timeout=10)

            if response.status_code == 200:
                response = response.json()
                if response['data']['code'] == 100:
                    return redirect(ZP_API_STARTPAY + str(response['data']['authority']))
                else:
                    return JsonResponse({'status': False, 'code': str(response['Status'])})
            return response

        except requests.exceptions.Timeout:
            return JsonResponse({'status': False, 'code': 'timeout'})
        except requests.exceptions.ConnectionError:
            return JsonResponse({'status': False, 'code': 'connection error'})

    def verify_payment(self, authority, amount, transaction_code):
        if settings.SANDBOX:
            sandbox = 'sandbox.'
        else:
            sandbox = 'payment.'
        ZP_API_VERIFY = f"https://{sandbox}zarinpal.com/pg/v4/payment/verify.json"

        data = {
            'amount': amount,
            'merchant_id': settings.MERCHANT,
            'authority': authority,
        }

        data = json.dumps(data)

        headers = {
            'content-type': 'application/json',
            'content-length': str(len(data)),
            'accept': 'application/json',
        }

        try:
            response = requests.post(ZP_API_VERIFY, data=data, headers=headers, timeout=10)
            result = response.json()
            if result['data']['code']:
                if result['data']['code'] == 100:
                    return True, result
                else:
                    return False, result

            return False, result

        except Exception as e:
            return False, {'error': str(e)}


# ------------------------------------ Payment Update ------------------------------------------
def pay_success_general(transaction_code, amount, gateway_response):
    transaction = Transaction.objects.get(transaction_code=transaction_code, amount=amount)
    transaction.status = 'complete'
    transaction.response_date = gateway_response
    transaction.save()
    invoice = transaction.invoice
    invoice.status = 'paid'
    invoice.save()

    order = invoice.order
    order.status = 1
    order.is_paid = True
    order.save()


# ------------------------------------------------------------------------------

def pay_fail_general(transaction_code, authority, amount, gateway_response):
    transaction = Transaction.objects.get(transaction_code=transaction_code, amount=amount)
    transaction.status = 'failed'
    transaction.response_date = gateway_response
    transaction.save()
    invoice = transaction.invoice
    invoice.status = 'fail'
    invoice.save()

    order = invoice.order
    order.status = 1
    order.is_paid = False
    order.save()

# ------------------------------------ Payment Update ------------------------------------------
