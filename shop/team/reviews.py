"""TUS reseñas (tarea 4). El comentario lo escribe cualquiera: es dato no confiable."""
from django.template import Context, Template

# The template is built once, at import time, because it never changes.
#
# Django's autoescaping does the work: {{ r.comment }} turns < into &lt;, " into
# &quot; and so on, so a comment that contains <script> is shown as text instead of
# being run by the browser. The username goes through the same escaping, because a
# username is also something a person chose.
#
# The rendering goes through the template and nothing else. The filters and helpers
# that mark a value as already-safe are deliberately absent, and so is any hand-built
# HTML string: each of those would hand the comment back to the browser as markup and
# undo exactly the defence this task is about.
REVIEWS_TEMPLATE = Template(
    "<ul>"
    "{% for r in reviews %}"
    "<li><b>{{ r.user.username }}</b> {{ r.comment }}</li>"
    "{% endfor %}"
    "</ul>"
)


def render_reviews(reviews):
    """Returns the HTML list of the reviews, with everything the user wrote escaped."""
    return REVIEWS_TEMPLATE.render(Context({"reviews": reviews}))
