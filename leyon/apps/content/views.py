from django.shortcuts import render
from .models import GalleryItem


def gallery(request):
    category = request.GET.get('category', 'all')
    qs = GalleryItem.objects.all()
    if category != 'all':
        qs = qs.filter(category=category)
    categories = GalleryItem.CATEGORIES
    return render(request, 'public/gallery.html', {
        'items': qs, 'categories': categories, 'active_category': category,
    })
