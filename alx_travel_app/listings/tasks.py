from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings

@shared_task
def send_payment_confirmation_email(user_email, booking_id, amount):
    subject = f"Payment Confirmation for Booking #{booking_id}"
    message = f"Hello,\n\nYour payment of {amount} ETB for booking #{booking_id} has been successfully completed.\n\nThank you for your business!"
    from_email = settings.DEFAULT_FROM_EMAIL
    recipient_list = [user_email]
    send_mail(subject, message, from_email, recipient_list)
    # return f"Payment confirmation email sent to {user_email} for booking #{booking_id}"