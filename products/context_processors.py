from .models import Category

def header_categories(request):
    # Keep header fast and predictable: show a limited set of categories.
    return {
        "header_categories": Category.objects.all()[:12]
    }
