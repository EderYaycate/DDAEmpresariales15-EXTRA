"""Clave del proveedor de pagos. Corregida: ahora viene del entorno.

La versión escrita por la IA traía la clave en el propio archivo (shop/ai/keys.py,
línea 6 del original). No se reproduce aquí su valor: una clave que estuvo en el
repositorio se considera filtrada y se rota, aunque se borre del archivo, porque sigue
en el historial de git y en cada copia que alguien haya clonado.
"""
import os

from django.core.exceptions import ImproperlyConfigured

ENV_NAME = "PAYMENT_API_KEY"
PLACEHOLDER = "CHANGE-ME"


def payment_key():
    """Returns the payment provider's key, read from the environment.

    No default on purpose: a fallback written here would be public the moment the
    repository is shared, and a deployment that forgot the variable would keep running
    with it instead of telling anyone.
    """
    value = (os.environ.get(ENV_NAME) or "").strip()
    if not value or value == PLACEHOLDER:
        raise ImproperlyConfigured(
            f"Falta {ENV_NAME}. Copia .env.example a .env y escribe en {ENV_NAME} la clave "
            "que te dio el proveedor de pagos. El archivo .env no se sube al repositorio."
        )
    return value
