"""TUS pedidos (tareas 2 y 3). El servidor decide el precio; cada pedido es solo de su dueño."""
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.models import Order, OrderItem, Product
from shop.serializers import order_dict

MAX_QUANTITY = 20


def _clean_items(raw):
    """Validates the shape of what the client sent and returns [(product_id, quantity)].

    Only two values are read from each line: the product id and the quantity. Anything
    else the client puts there — "price", "total", "discount" — is never looked at, so
    it cannot reach the order by accident. Rejecting unknown shapes here keeps the rest
    of the function working with integers it can trust.
    """
    if not isinstance(raw, list) or not raw:
        raise ValidationError({"items": "envía una lista con al menos un producto"})

    cleaned = []
    for line in raw:
        if not isinstance(line, dict):
            raise ValidationError({"items": "cada ítem debe ser un objeto con product y quantity"})
        try:
            product_id = int(line["product"])
            quantity = int(line["quantity"])
        except (KeyError, TypeError, ValueError):
            raise ValidationError({"items": "product y quantity deben ser números enteros"})
        if quantity < 1 or quantity > MAX_QUANTITY:
            raise ValidationError({"items": f"la cantidad debe estar entre 1 y {MAX_QUANTITY}"})
        cleaned.append((product_id, quantity))
    return cleaned


class OrderListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        orders = Order.objects.filter(owner=request.user).prefetch_related("items").order_by("id")
        return Response([order_dict(o) for o in orders])

    @transaction.atomic
    def post(self, request):
        """Creates the order with the price the SERVER knows.

        The whole method runs inside one transaction: if the fifth line has no stock,
        the ValidationError propagates, the transaction rolls back and the four lines
        already written disappear with it. A half-saved order — stock discounted for
        some products, no order to show for it — would be worse than no order at all.
        """
        lines = _clean_items(request.data.get("items"))

        order = Order.objects.create(owner=request.user, total=Decimal("0.00"))
        total = Decimal("0.00")

        for product_id, quantity in lines:
            # select_for_update locks the row until the transaction ends, so two orders
            # for the last unit cannot both read the same stock and both pass.
            product = (
                Product.objects.select_for_update()
                .filter(pk=product_id, is_active=True)
                .first()
            )
            if product is None:
                raise ValidationError({"items": f"el producto {product_id} no está a la venta"})
            if product.stock < quantity:
                raise ValidationError(
                    {"items": f"stock insuficiente de «{product.name}»: quedan {product.stock}"}
                )

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                unit_price=product.price,  # read from the database, never from the request
            )
            product.stock -= quantity
            product.save(update_fields=["stock"])
            total += product.price * quantity

        order.total = total
        order.save(update_fields=["total"])
        return Response(order_dict(order), status=201)


class OrderDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        """Returns the order only to its owner.

        The owner is part of the lookup, not a check made afterwards. That ordering is
        what makes someone else's order answer exactly like one that does not exist:
        there is no branch that could say "this is not yours".
        """
        order = get_object_or_404(
            Order.objects.prefetch_related("items"), pk=pk, owner=request.user
        )
        return Response(order_dict(order))
