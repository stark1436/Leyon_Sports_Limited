"""Inject site settings and active theme into every template context."""
from .models import SiteSettings, THEME_PRESETS


def brand_context(request):
    """Make brand identity, theme tokens, and settings available everywhere."""
    try:
        settings = SiteSettings.get()
        theme = settings.get_theme()
    except Exception:
        settings = None
        theme = THEME_PRESETS['leyon_original']
    return {
        'site': settings,
        'theme': theme,
        'BRAND_NAME': settings.site_name if settings else 'Leyon Sports Limited',
        'BRAND_TAGLINE': settings.tagline if settings else 'PLAY HARD. WE HANDLE THE REST.',
    }
