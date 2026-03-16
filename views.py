from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from django.utils import timezone
from .models import Event, Attendee, Ticket
from .serializers import (
    EventSerializer, AttendeeListSerializer, AttendeeCreateSerializer,
    TicketSerializer, AEvent
)


class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.action == 'list':
            return AEvent
        return EventSerializer

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    def get_queryset(self):
        queryset = Event.objects.filter(is_active=True)
        return queryset

    @action(detail=True, methods=['get'], permission_classes=[AllowAny])
    def attendees(self, request, pk=None):
        event = self.get_object()
        attendees = event.attendees.all()
        serializer = AttendeeListSerializer(attendees, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[AllowAny])
    def register_attendee(self, request, pk=None):
        event = self.get_object()
        
        data = request.data.copy()
        data['event'] = event.id
        
        serializer = AttendeeCreateSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'message': 'Successfully registered!', 'data': serializer.data},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'], permission_classes=[AllowAny])
    def available_seats(self, request, pk=None):
        event = self.get_object()
        return Response({
            'event_id': event.id,
            'event_title': event.title,
            'total_capacity': event.capacity,
            'registered_attendees': event.attendees.filter(status='registered').count(),
            'available_seats': event.available_seats,
            'is_full': event.is_full,
        })

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_events(self, request):
        events = Event.objects.filter(organizer=request.user)
        serializer = EventSerializer(events, many=True)
        return Response(serializer.data)


class AttendeeViewSet(viewsets.ModelViewSet):
    queryset = Attendee.objects.all()
    serializer_class = AttendeeListSerializer
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        if self.action == 'create':
            return AttendeeCreateSerializer
        return AttendeeListSerializer

    @action(detail=True, methods=['post'], permission_classes=[AllowAny])
    def check_in(self, request, pk=None):
        attendee = self.get_object()
        
        if attendee.status == 'checked_in':
            return Response(
                {'message': 'Already checked in'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        attendee.status = 'checked_in'
        attendee.checked_in_at = timezone.now()
        attendee.save()
        
        serializer = self.get_serializer(attendee)
        return Response({
            'message': f'{attendee.full_name} checked in successfully',
            'data': serializer.data
        })

    @action(detail=True, methods=['post'], permission_classes=[AllowAny])
    def cancel_registration(self, request, pk=None):
        attendee = self.get_object()
        
        if attendee.status == 'cancelled':
            return Response(
                {'message': 'Already cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        attendee.status = 'cancelled'
        attendee.save()
        
        serializer = self.get_serializer(attendee)
        return Response({
            'message': 'Registration cancelled successfully',
            'data': serializer.data
        })


class TicketViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer
    permission_classes = [AllowAny]

    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def verify(self, request):
        ticket_number = request.data.get('ticket_number')
        
        if not ticket_number:
            return Response(
                {'error': 'ticket_number is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            ticket = Ticket.objects.get(ticket_number=ticket_number)
            if not ticket.is_valid:
                return Response({
                    'valid': False,
                    'message': 'Ticket is not valid'
                })
            
            return Response({
                'valid': True,
                'attendee': f"{ticket.attendee.full_name}",
                'event': ticket.event.title,
                'ticket_number': ticket.ticket_number,
            })
        except Ticket.DoesNotExist:
            return Response({
                'valid': False,
                'message': 'Ticket not found'
            }, status=status.HTTP_404_NOT_FOUND)
