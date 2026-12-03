"""Catálogo escrito por la IA («abre el catálogo al público y agrega búsqueda»). Revísalo."""
from decimal import Decimal, InvalidOperation

from django.db.models import Q

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.models import Product
from shop.serializers import product_dict


def search_products(q):
    """Searches with the ORM, so the term travels as a parameter and not as SQL text.

    The f-string version pasted the term into the query, so a quote ended the literal
    and the rest was read as SQL: that is how `x') OR 1=1 --` returned the whole table,
    retired products included.
    """
    products = Product.objects.filter(is_active=True)
    term = (q or "").strip()
    if term:
        products = products.filter(Q(name__icontains=term) | Q(description__icontains=term))
    return products.order_by("id")


class IsStaffOrReadOnly(permissions.BasePermission):
    """Reading is public; writing belongs to the shop.

    AllowAny on the whole view opened the POST as well, which is the difference
    between a public catalogue and a public catalogue anyone can write to.
    """

    message = "Solo el personal de la tienda puede modificar el catálogo."

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        user = request.user
        return bool(user and user.is_authenticated and user.is_staff)


class ProductListCreateView(APIView):
    # El catálogo se lee sin identificarse, pero escribirlo es del personal.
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
