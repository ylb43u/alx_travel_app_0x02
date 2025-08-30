from django.contrib import admin
from .models import Listing, Booking

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ("title", "location", "price_per_night", "host", "created_at")
    list_filter = ("location", "host", "created_at")
    search_fields = ("title", "description", "location", "host__username")

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("listing", "guest", "check_in", "check_out", "total_price", "created_at")
    list_filter = ("check_in", "check_out", "guest", "listing")
    search_fields = ("listing__title", "guest__username")
