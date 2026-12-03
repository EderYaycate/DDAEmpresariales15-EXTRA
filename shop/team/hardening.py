"""TUS ajustes de producción (tarea 5b): HTTPS, cookies, hosts y clave."""
from django.core.exceptions import ImproperlyConfigured

ONE_YEAR = 31536000
MIN_SECRET_LENGTH = 32
DEV_PREFIX = "dev-"


def _secret_key(env):
    """The signing key, demanded from the environment and checked before it is used.

    Short keys and keys that still carry the development prefix are refused here
    rather than in a comment: a key that leaked into the repository during development
    must never become the key that signs real sessions.
    """
    key = (env.get("DJANGO_SECRET_KEY") or "").strip()
    if not key:
        raise ImproperlyConfigured("Falta DJANGO_SECRET_KEY en el entorno de producción.")
    if len(key) < MIN_SECRET_LENGTH:
        raise ImproperlyConfigured(
            f"DJANGO_SECRET_KEY debe tener al menos {MIN_SECRET_LENGTH} caracteres."
        )
    if key.startswith(DEV_PREFIX):
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY sigue siendo una clave de desarrollo: genera una nueva para producción."
        )
    return key


def _allowed_hosts(env):
    """The host names this site answers to.

    An empty list or a "*" would let the site answer to any Host header, which is what
    makes Host-header poisoning work: a password-reset link built from the request can
    then point at an attacker's domain. Naming the hosts closes that.
    """
    raw = (env.get("DJANGO_ALLOWED_HOSTS") or "").strip()
    hosts = [host.strip() for host in raw.split(",") if host.strip()]
    if not hosts:
        raise ImproperlyConfigured("Falta DJANGO_ALLOWED_HOSTS: nombra los dominios de la tienda.")
    if "*" in hosts:
        raise ImproperlyConfigured("DJANGO_ALLOWED_HOSTS no puede ser «*» en producción.")
    return hosts


def production_settings(env):
    """Returns the production settings, built from the environment it is given."""
    return {
        "SECRET_KEY": _secret_key(env),
        "ALLOWED_HOSTS": _allowed_hosts(env),
        # DEBUG on in production shows the stack trace, the settings and part of the
        # database to whoever triggers an error.
        "DEBUG": False,
        # Answer plain HTTP with a redirect to HTTPS, so a link typed without the s
        # does not travel in clear.
        "SECURE_SSL_REDIRECT": True,
        # The session and CSRF cookies travel only over HTTPS: on an open network,
        # a session cookie read once is the session itself.
        "SESSION_COOKIE_SECURE": True,
        "CSRF_COOKIE_SECURE": True,
        # HSTS tells the browser to use HTTPS for this domain from now on, which
        # closes the first plain request, the one a redirect cannot protect.
        "SECURE_HSTS_SECONDS": ONE_YEAR,
        # Stops the browser from guessing a different content type than the one sent,
        # which is how an uploaded file can end up being run as a script.
        "SECURE_CONTENT_TYPE_NOSNIFF": True,
        # The TLS ends at the proxy, so Django learns whether the original request was
        # secure from this header instead of from its own socket.
        "SECURE_PROXY_SSL_HEADER": ("HTTP_X_FORWARDED_PROTO", "https"),
    }
