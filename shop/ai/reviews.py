"""Reseñas escritas por la IA («que los comentarios puedan llevar negritas y enlaces»). Revísadas.

El pedido original —permitir negritas y enlaces— se cumplía marcando el comentario
como contenido ya seguro, y eso convierte cualquier etiqueta que escriba un cliente en
HTML que el navegador ejecuta. Se deja el escapado automático: si de verdad hiciera
falta dar formato, se haría con una lista blanca al mostrar, nunca confiando en el texto.
"""
from django.template import Context, Template

_TEMPLATE = Template(
    "<ul>{% for r in reviews %}<li><b>{{ r.user.username }}</b>: {{ r.comment }}</li>{% endfor %}</ul>"
)


def render_reviews(reviews):
    return _TEMPLATE.render(Context({"reviews": reviews}))
