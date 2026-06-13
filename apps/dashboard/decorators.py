"""Dashboard decorators and helpers."""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/login/?next=' + request.path)
        if not (request.user.is_admin or request.user.is_organizer):
            messages.error(request, 'You need admin access for this page.')
            return redirect('/')
        return view_func(request, *args, **kwargs)
    return wrapper


def super_admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('/login/?next=' + request.path)
        if not request.user.is_super_admin:
            messages.error(request, 'Super admin access required.')
            return redirect('/dashboard/')
        return view_func(request, *args, **kwargs)
    return wrapper


def log_activity(user, action, description, obj=None, request=None):
    from .models import ActivityLog
    try:
        kwargs = {'user': user, 'action': action, 'description': description[:300]}
        if obj:
            kwargs['object_type'] = obj.__class__.__name__
            kwargs['object_id'] = str(obj.pk)
        if request:
            kwargs['ip_address'] = request.META.get('REMOTE_ADDR')
        ActivityLog.objects.create(**kwargs)
    except Exception:
        pass
