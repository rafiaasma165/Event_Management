from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Attendee, Ticket
from .utils import generate_qr_code, send_ticket_email
import uuid


@receiver(post_save, sender=Attendee)
def create_ticket_and_send_email(sender, instance, created, **kwargs):
    if created:
        try:
            ticket_number = f"TKT-{instance.event.id.hex[:8].upper()}-{uuid.uuid4().hex[:8].upper()}"
            
            qr_data = f"Event: {instance.event.title}\nAttendee: {instance.full_name}\nEmail: {instance.email}\nTicket: {ticket_number}"
            
            ticket = Ticket.objects.create(
                attendee=instance,
                event=instance.event,
                ticket_number=ticket_number,
                qr_code_data=qr_data
            )
            
           
            generate_qr_code(ticket)
          
            send_ticket_email(instance, ticket)
            
        except Exception as e:
            print(f"Error creating ticket: {str(e)}")
