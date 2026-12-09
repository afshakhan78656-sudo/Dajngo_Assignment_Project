from django.contrib import admin
from .models import (
    Booking,
    ContactMessage,
    Locality,
    NewsletterSubscriber,
    PG,
    VisitRequest,
)


@admin.register(Locality)
class LocalityAdmin(admin.ModelAdmin):
    list_display = ('name', 'city')
    search_fields = ('name', 'city')
    ordering = ('name',)


@admin.register(PG)
class PGAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'locality',
        'monthly_rent',
        'rent_band',
        'gender_type',
        'available_beds',
        'owner',
    )
    search_fields = ('name', 'locality__name', 'owner__username', 'address')
    list_filter = ('locality', 'gender_type')
    ordering = ('monthly_rent',)

    def rent_band(self, obj):
        if obj.monthly_rent < 6000:
            return 'Budget'
        elif obj.monthly_rent <= 12000:
            return 'Standard'
        else:
            return 'Premium'

    rent_band.short_description = 'Rent Band'


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'tenant', 'pg', 'token_amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('tenant__username', 'pg__name', 'stripe_session_id')
    ordering = ('-created_at',)


@admin.register(VisitRequest)
class VisitRequestAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'pg', 'visit_date', 'created_at')
    list_filter = ('visit_date',)
    search_fields = ('full_name', 'phone', 'pg__name')


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    search_fields = ('name', 'email', 'subject')


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ('email', 'subscribed_at')
    search_fields = ('email',)
