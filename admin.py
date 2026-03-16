from django.contrib import admin
from .models import Event, Attendee, Ticket


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'organizer', 'date', 'capacity', 'available_seats', 'is_active']
    list_filter = ['is_active', 'date', 'created_at']
    search_fields = ['title', 'description', 'location']
    readonly_fields = ['id', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'title', 'description', 'organizer')
        }),
        ('Event Details', {
            'fields': ('location', 'date', 'capacity', 'price')
        }),
        ('Media', {
            'fields': ('image',)
        }),
        ('Status', {
            'fields': ('is_active', 'created_at', 'updated_at')
        }),
    )


@admin.register(Attendee)
class AttendeeAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'event', 'status', 'registered_at']
    list_filter = ['status', 'registered_at', 'event']
    search_fields = ['first_name', 'last_name', 'email', 'event__title']
    readonly_fields = ['id', 'registered_at']
    fieldsets = (
        ('Personal Information', {
            'fields': ('id', 'first_name', 'last_name', 'email', 'phone')
        }),
        ('Event', {
            'fields': ('event',)
        }),
        ('Status', {
            'fields': ('status', 'registered_at', 'checked_in_at')
        }),
    )


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_number', 'attendee', 'event', 'issued_at', 'is_valid']
    list_filter = ['is_valid', 'issued_at', 'event']
    search_fields = ['ticket_number', 'attendee__first_name', 'attendee__last_name']
    readonly_fields = ['id', 'ticket_number', 'issued_at']
