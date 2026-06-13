from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Academy
from apps.accounts.models import SPORTS_CHOICES


def academy_list(request):
    academies = Academy.objects.filter(status='approved').order_by('-is_featured', 'name')
    return render(request, 'academies/list.html', {'academies': academies})


def academy_detail(request, slug):
    academy = get_object_or_404(Academy, slug=slug, status='approved')
    return render(request, 'academies/detail.html', {'academy': academy})


def academy_register(request):
    if request.method == 'POST':
        try:
            ac = Academy.objects.create(
                name=request.POST.get('name', ''),
                owner_name=request.POST.get('owner_name', ''),
                owner_phone=request.POST.get('owner_phone', ''),
                owner_email=request.POST.get('owner_email', ''),
                whatsapp_number=request.POST.get('whatsapp_number', ''),
                address=request.POST.get('address', ''),
                city=request.POST.get('city', 'Chennai'),
                state=request.POST.get('state', 'Tamil Nadu'),
                pincode=request.POST.get('pincode', ''),
                sports_offered=request.POST.getlist('sports_offered'),
                facilities=request.POST.get('facilities', ''),
                capacity=int(request.POST.get('capacity') or 0),
                description=request.POST.get('description', ''),
                pricing_details=request.POST.get('pricing_details', ''),
                established_year=request.POST.get('established_year') or None,
                website=request.POST.get('website', ''),
            )
            if 'logo' in request.FILES:
                ac.logo = request.FILES['logo']
            if 'banner' in request.FILES:
                ac.banner = request.FILES['banner']
            if 'documents' in request.FILES:
                ac.documents = request.FILES['documents']
            ac.save()
            messages.success(request,
                f'Academy "{ac.name}" registered (ID: {ac.academy_id}). '
                f'Our team will review and contact you within 24-48 hours.')
            return redirect('academy_list')
        except Exception as e:
            messages.error(request, f'Registration failed: {e}')
    return render(request, 'academies/register.html', {'sports': SPORTS_CHOICES})
