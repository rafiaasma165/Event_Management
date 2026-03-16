import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
from django.core.mail import EmailMessage
from django.conf import settings
from django.template.loader import render_to_string
from PIL import Image
import os


def generate_qr_code(ticket):
    try:
       
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(ticket.qr_code_data)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        img_io = BytesIO()
        img.save(img_io, format='PNG')
        img_io.seek(0)
        
      
        filename = f"qr_{ticket.ticket_number}.png"
        ticket.qr_code.save(filename, ContentFile(img_io.getvalue()), save=True)
        
    except Exception as e:
        print(f"Error generating QR code: {str(e)}")


def send_ticket_email(attendee, ticket):
    try:
        subject = f"Your Ticket for {attendee.event.title}"
        
        context = {
            'attendee': attendee,
            'event': attendee.event,
            'ticket': ticket,
        }
        
       
        html_message = f"""
        <html>
            <body>
                <h2>Welcome to {attendee.event.title}!</h2>
                <p>Dear {attendee.full_name},</p>
                <p>Thank you for registering for our event. Below are your ticket details:</p>
                
                <div style="background-color: #f0f0f0; padding: 20px; border-radius: 5px;">
                    <p><strong>Event:</strong> {attendee.event.title}</p>
                    <p><strong>Date & Time:</strong> {attendee.event.date.strftime('%B %d, %Y at %I:%M %p')}</p>
                    <p><strong>Location:</strong> {attendee.event.location}</p>
                    <p><strong>Ticket Number:</strong> {ticket.ticket_number}</p>
                    <p><strong>Your Name:</strong> {attendee.full_name}</p>
                </div>
                
                <p>Please present your QR code ticket at the event entrance.</p>
                <p>If you have any questions, feel free to contact us.</p>
                
                <p>Best regards,<br>Event Management Team</p>
            </body>
        </html>
        """
        
        email = EmailMessage(
            subject=subject,
            body=html_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[attendee.email],
        )
        email.content_subtype = "html"
        
        # Attach QR code image if available
        if ticket.qr_code:
            email.attach_file(ticket.qr_code.path)
        
        email.send()
        print(f"Ticket email sent to {attendee.email}")
        
    except Exception as e:
        print(f"Error sending email: {str(e)}")
