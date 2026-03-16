from rest_framework import serializers
from .models import Event, Attendee, Ticket
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class EventSerializer(serializers.ModelSerializer):
    organizer = UserSerializer(read_only=True)
    available_seats = serializers.SerializerMethodField()
    is_full = serializers.SerializerMethodField()
    total_attendees = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'organizer', 'location',
            'date', 'capacity', 'price', 'image', 'available_seats',
            'is_full', 'total_attendees', 'created_at', 'is_active'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_available_seats(self, obj):
        return obj.available_seats

    def get_is_full(self, obj):
        return obj.is_full

    def get_total_attendees(self, obj):
        return obj.attendees.filter(status='registered').count()


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ['id', 'attendee', 'event', 'ticket_number', 'qr_code', 'issued_at', 'is_valid']
        read_only_fields = ['id', 'qr_code', 'issued_at', 'is_valid']


class AttendeeListSerializer(serializers.ModelSerializer):
    ticket = TicketSerializer(read_only=True)
    event_title = serializers.CharField(source='event.title', read_only=True)

    class Meta:
        model = Attendee
        fields = [
            'id', 'event', 'event_title', 'first_name', 'last_name', 'email',
            'phone', 'status', 'registered_at', 'ticket'
        ]
        read_only_fields = ['id', 'registered_at']


class AttendeeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendee
        fields = ['first_name', 'last_name', 'email', 'phone', 'event']

    def validate(self, data):
        event = data['event']
        if event.is_full:
            raise serializers.ValidationError("This event is full. No more registrations available.")
        if Attendee.objects.filter(event=event, email=data['email']).exists():
            raise serializers.ValidationError("This email is already registered for this event.")
        return data


class AEvent(serializers.ModelSerializer):
    organizer = UserSerializer(read_only=True)
    
    class Meta:
        model = Event
        fields = [
            'id', 'title', 'description', 'organizer', 'location',
            'date', 'capacity', 'price', 'image', 'is_active'
        ]
