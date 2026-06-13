from django.contrib import admin
from django.utils.html import format_html
from .models import Academy, AcademyImage


class AcademyImageInline(admin.TabularInline):
    model = AcademyImage
    extra = 1


@admin.register(Academy)
class AcademyAdmin(admin.ModelAdmin):
    list_display = ('name', 'logo_thumb', 'academy_id', 'owner_name', 'city',
                    'status', 'is_featured', 'created_at')
    list_filter = ('status', 'is_featured', 'city', 'state')
    search_fields = ('name', 'academy_id', 'owner_name', 'owner_email', 'owner_phone')
    list_editable = ('status', 'is_featured')
    readonly_fields = ('academy_id', 'slug', 'created_at', 'approved_at')
    prepopulated_fields = {}
    inlines = [AcademyImageInline]

    fieldsets = (
        ('Identification', {'fields': ('academy_id', 'slug', 'name', 'status', 'is_featured')}),
        ('Owner Info', {'fields': ('owner_name', 'owner_phone', 'owner_email', 'whatsapp_number')}),
        ('Location', {'fields': ('address', 'city', 'state', 'pincode', 'google_maps_url')}),
        ('Facilities', {'fields': ('sports_offered', 'facilities', 'capacity')}),
        ('Pricing', {'fields': ('pricing_details', 'public_pricing')}),
        ('Media & Description', {'fields': ('logo', 'banner', 'documents', 'description', 'established_year', 'website')}),
        ('Admin', {'fields': ('admin_notes', 'created_at', 'approved_at')}),
    )

    def logo_thumb(self, obj):
        if obj.logo:
            return format_html('<img src="{}" style="width:36px;height:36px;object-fit:cover;border-radius:6px;" />', obj.logo.url)
        return '—'
    logo_thumb.short_description = 'Logo'

    actions = ['approve_selected', 'reject_selected']

    def approve_selected(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='approved', approved_at=timezone.now())

    def reject_selected(self, request, queryset):
        queryset.update(status='rejected')
