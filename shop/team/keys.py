"""TU manejo de secretos (tarea 5a). Un secreto no se escribe en el código."""
import os

from django.core.exceptions import ImproperlyConfigured

ENV_NAME = "PAYMENT_API_KEY"
# The marker that .env.example ships with. It is not a key and never was one: it is
# there so that a copied template that nobody filled in fails loudly instead of
# quietly "working" with a value everyone can read in the repository.
PLACEHOLDER = "CHANGE-ME"


def payment_key():
    """Returns the payment provider's key, read from the environment.

    There is no default on purpose. A fallback value written here would be in the
    repository, so it would be public the moment the repository is shared, and a
    deployment that forgot to set the variable would keep running with it instead of
    telling anyone. Failing at startup is cheaper than finding out later.
    """
    value = (os.environ.get(ENV_NAME) or "").strip()
    if not value or value == PLACEHOLDER:
        raise ImproperlyConfigured(
            f"Falta {ENV_NAME}. Copia .env.example a .env y escribe en {ENV_NAME} la clave "
            "que te dio el proveedor de pagos. El archivo .env no se sube al repositorio."
        )
    return value
