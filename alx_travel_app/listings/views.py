from rest_framework import viewsets
from .models import Listing, Booking, Payment
from .serializers import ListingSerializer, BookingSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import requests
from .tasks import send_payment_confirmation_email
import os
from dotenv import load_dotenv
load_dotenv() # Load environment variables from .env file
CHAPA_SECRET_KEY = os.getenv("CHAPA_SECRET_KEY")

class ListingViewSet(viewsets.ModelViewSet):
    queryset = Listing.objects.all()
    serializer_class = ListingSerializer

class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer

class InitiatePaymentView(APIView):
    def post(self, request,booking_id):

        if not booking_id:
            return Response({'error': 'Booking ID and is required.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            booking = Booking.objects.get(id=booking_id)
            # print(booking)
        except Booking.DoesNotExist:
            return Response({'error': 'Booking not found.'}, status=status.HTTP_404_NOT_FOUND)

        # print(CHAPA_SECRET_KEY)

        amount = booking.total_price
        chapa_url = "https://api.chapa.co/v1/transaction/initialize"
        headers = {
            "Authorization": f"Bearer {CHAPA_SECRET_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
                "amount": str(amount),
                "currency": "ETB",
                "email": booking.guest.email,
                "first_name": booking.guest.first_name,
                "last_name": booking.guest.last_name,
                "tx_ref": f"booking_{booking.id}",
                "callback_url": f"http://localhost:8000/api/verify-payment/",  
            }

        response = requests.post(chapa_url, json=payload, headers=headers)
        chapa_data = response.json()
        print(chapa_data)
        if chapa_data.get("status") == "success":
            checkout_url = chapa_data.get("data", {}).get("checkout_url")
            # transaction_id = chapa_data.get("data", {}).get("tx_ref")
            # print(transaction_id)
            if checkout_url:
                Payment.objects.create(
                    booking=booking,
                    amount=amount,
                    status="Pending",
                    transaction_id=f"booking_{booking.id}"  # your own reference
                )
                return Response(
                    {"checkout_url": checkout_url},
                    status=status.HTTP_200_OK,
                )

        return Response({"error": "Payment initiation failed."}, status=status.HTTP_400_BAD_REQUEST)



class VerifyPaymentView(APIView):
    """
    Verify payment status with Chapa and update Payment model.
    """

    def get(self, request, transaction_id):
        print(transaction_id)
        url = f"https://api.chapa.co/v1/transaction/verify/{transaction_id}"
        headers = {
            "Authorization": f"Bearer {CHAPA_SECRET_KEY}"
        }

        response = requests.get(url, headers=headers)
        print(response.json())
        if response.status_code != 200:
            return Response({"error": "Failed to verify payment"}, status=status.HTTP_400_BAD_REQUEST)

        data = response.json()
        status_chapa = data.get("data", {}).get("status")  # "success", "failed", etc.
        amount = data.get("data", {}).get("amount")
        reference = data.get("data", {}).get("reference")
        print(status_chapa, amount, reference)

        # Find the payment in DB
        try:
            payment = Payment.objects.get(transaction_id=transaction_id).select_related('booking__guest')
        except Payment.DoesNotExist:
            return Response({"error": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)

        # Update status
        if status_chapa == "success":
            payment.status = "Completed"
            # Trigger Celery task to send email
            send_payment_confirmation_email.delay(
                user_email=payment.booking.guest.email,
                booking_id=payment.booking.id,
                amount=payment.amount
            )
        else:
            payment.status = "Failed"

        payment.amount = amount
        payment.save()

        return Response({
            "transaction_id": transaction_id,
            "status": payment.status,
            "amount": payment.amount,
            "reference": reference
        })
    
from rest_framework.renderers import JSONRenderer
class testEmailView(APIView):
    renderer_classes = [JSONRenderer]  # Force JSON

    def get(self, request):
        # Trigger Celery task
        send_payment_confirmation_email(
            user_email="mesterrachid2002@gmail.com",
            booking_id=1,
            amount=100
        )
        return Response({"message": "Email test successful"})