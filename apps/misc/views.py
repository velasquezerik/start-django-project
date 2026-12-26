from django.shortcuts import render
from django.views.decorators.http import require_POST


@require_POST
def greeting(request):
    """The htmx example: htmx gets only the fragment to swap in, a plain form post gets the page."""
    name = request.POST.get('name', '').strip()[:50]
    template = 'partials/htmx_example.html#greeting' if request.htmx else 'index.html'
    return render(request, template, {'name': name})
