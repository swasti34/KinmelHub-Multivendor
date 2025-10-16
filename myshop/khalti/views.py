import json
import uuid
import requests

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db import transaction

from main.models import Order, OrderItem, Product  # Adjust as per your app
from .models import Transaction


# Initiate Khalti Payment
def initkhalti(request, id):
    order = get_object_or_404(Order, id=id)

    first_item = order.order_items.first()
    if not first_item:
        return JsonResponse({'error': 'No order items found'}, status=404)

    product_name = first_item.product.name
    transaction_id = str(uuid.uuid4())

    payload = json.dumps({
        "return_url": "http://127.0.0.1:8000/khalti/verify/",
        "website_url": "http://127.0.0.1:8000/khalti/verify/",
        "amount": int(float(order.total) * 100),  # Convert to paisa
        "transaction_id": transaction_id,
        "purchase_order_id": order.id,
        "purchase_order_name": product_name,
        "customer_info": {
            "name": order.user.username,
            "email": order.user.email,
            "phone": order.phone
        }
    })

    headers = {
        'Authorization': 'key f1d36f417664490da27c5f2e8e118faf',
        'Content-Type': 'application/json',
    }

    try:
        response = requests.post("https://dev.khalti.com/api/v2/epayment/initiate/", headers=headers, data=payload)
        res_data = response.json()

        if 'payment_url' in res_data:
            return redirect(res_data['payment_url'])
        else:
            return JsonResponse({'error': 'Failed to retrieve payment URL'}, status=500)

    except Exception as e:
        return JsonResponse({'error': 'Failed to initiate Khalti payment'}, status=500)


# Verify Khalti Payment
def verifyKhalti(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Invalid request method'}, status=405)

    pidx = request.GET.get('pidx')
    purchase_order_id = request.GET.get('purchase_order_id')

    if not pidx or not purchase_order_id:
        return JsonResponse({'error': 'Missing required parameters'}, status=400)

    headers = {
        'Authorization': 'key f1d36f417664490da27c5f2e8e118faf',
        'Content-Type': 'application/json',
    }

    data = json.dumps({'pidx': pidx})

    try:
        response = requests.post("https://a.khalti.com/api/v2/epayment/lookup/", headers=headers, data=data)
        result = response.json()
    except Exception:
        return JsonResponse({'error': 'Failed to connect to Khalti'}, status=500)

    if result.get('status') != 'Completed':
        return JsonResponse({'error': f"Payment not completed. Status: {result.get('status')}"}, status=400)

    order = get_object_or_404(Order, id=purchase_order_id)

    if result.get('total_amount') != int(float(order.total) * 100):
        return JsonResponse({'error': 'Payment amount mismatch'}, status=400)

    with transaction.atomic():
        order.ispay = True
        order.save()

        for item in order.order_items.all():
            product = item.product
            if product:
                product.purchase_count = (product.purchase_count or 0) + item.quantity
                product.sold_count = (product.sold_count or 0) + item.quantity
                product.availability = max(product.availability - item.quantity, 0)
                product.save()

        user = request.user if request.user.is_authenticated else order.user

        Transaction.objects.create(
            order=order,
            transaction_id=result.get('transaction_id'),
            user=user,
            amount=result.get('total_amount', 0)
        )

    return redirect('myorder')

