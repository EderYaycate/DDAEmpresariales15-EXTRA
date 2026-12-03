"""TU catálogo (tarea 1). Leer es público; crear, cambiar o borrar es del personal."""
from decimal import Decimal, InvalidOperation

from django.db.models import Q
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.models import Product
from shop.serializers import product_dict


class IsStaffOrReadOnly(permissions.BasePermission):
    """Anyone may read the catalogue; only the shop's staff may change it.

    The two halves of this rule answer different questions. SAFE_METHODS (GET, HEAD,
    OPTIONS) return True without looking at the user at all: a visitor who has not
    logged in must be able to browse the shop. Everything else demands an identity
    AND the is_staff mark, because a valid token only says who you are, not what you
    may do — every customer has one.

    request.user is never None in DRF: without a session it is an AnonymousUser, whose
    is_authenticated is False and whose is_staff is False. Checking is_authenticated
    first keeps the rule readable and does not depend on that detail.
    """

    message = "Solo el personal de la tienda puede modificar el catálogo."

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        return bool(user and user.is_authenticated and user.is_staff)


def search_products(q):
    """Products on sale whose name or description contains `q`, case insensitive.

    The filter is built with the ORM (Q objects), so `q` travels as a bound parameter
    and never becomes part of the SQL text. A quote, a comment marker or a whole
    `x') OR 1=1 --` is then just a string to look for, and the search returns nothing
    instead of returning the entire table.

    Retired products (is_active=False) are excluded here, in the query, so no caller
    can forget to filter them out.
    """
    queryset = Product.objects.filter(is_active=True)
    term = (q or "").strip()
    if term:
        queryset = queryset.filter(Q(name__icontains=term) | Q(description__icontains=term))
    return queryset.order_by("id")


class ProductListCreateView(APIView):
    permission_classes = [IsStaffOrReadOnly]

    def get(self, request):
        return Response([product_dict(p) for p in search_products(request.query_params.get("q", ""))])

    def post(self, request):
        name = str(request.data.get("name", "")).strip()
        try:
            price = Decimal(str(request.data.get("price")))
            stock = int(request.data.get("stock", 0))
        except (InvalidOperation, ValueError, TypeError):
            return Response({"detail": "price y stock deben ser números"}, status=status.HTTP_400_BAD_REQUEST)
        if not name or price <= 0 or stock < 0:
            return Response({"detail": "datos inválidos"}, status=status.HTTP_400_BAD_REQUEST)
        product = Product.objects.create(
            name=name, description=str(request.data.get("description", "")), price=price, stock=stock
        )
        return Response(product_dict(product), status=status.HTTP_201_CREATED)
