from django.test import TestCase
from django.contrib.auth.models import User
from .models import Event, Attendee, Ticket
from django.utils import timezone
from datetime import timedelta


class EventModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='12345')
        self.event = Event.objects.create(
            title='Test Event',
            description='A test event',
            organizer=self.user,
            location='Test Location',
            date=timezone.now() + timedelta(days=7),
            capacity=50
        )

    def test_event_creation(self):
        self.assertEqual(self.event.title, 'Test Event')
        self.assertEqual(self.event.capacity, 50)
        self.assertTrue(self.event.is_active)

    def test_available_seats(self):
        self.assertEqual(self.event.available_seats, 50)
        Attendee.objects.create(
            event=self.event,
            first_name='John',
            last_name='Doe',
            email='john@example.com'
        )
        self.assertEqual(self.event.available_seats, 49)

    def test_is_full(self):
        self.assertFalse(self.event.is_full)
        for i in range(50):
            Attendee.objects.create(
                event=self.event,
                first_name=f'User{i}',
                last_name='Test',
                email=f'user{i}@example.com'
            )
        self.assertTrue(self.event.is_full)


class AttendeeModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='12345')
        self.event = Event.objects.create(
            title='Test Event',
            description='A test event',
            organizer=self.user,
            location='Test Location',
            date=timezone.now() + timedelta(days=7),
            capacity=50
        )
        self.attendee = Attendee.objects.create(
            event=self.event,
            first_name='John',
            last_name='Doe',
            email='john@example.com'
        )

    def test_attendee_creation(self):
        self.assertEqual(self.attendee.full_name, 'John Doe')
        self.assertEqual(self.attendee.status, 'registered')

    def test_unique_email_per_event(self):
        with self.assertRaises(Exception):
            Attendee.objects.create(
                event=self.event,
                first_name='Jane',
                last_name='Doe',
                email='john@example.com'
            )
