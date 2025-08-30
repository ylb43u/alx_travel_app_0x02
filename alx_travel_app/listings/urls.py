from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ListingViewSet, BookingViewSet, InitiatePaymentView, VerifyPaymentView, testEmailView

router = DefaultRouter()
router.register(r'listings', ListingViewSet)
router.register(r'bookings', BookingViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
    path('api/initiate-payment/<int:booking_id>/', InitiatePaymentView.as_view(), name='initiate-payment'),
    path('api/verify-payment/<str:transaction_id>/', VerifyPaymentView.as_view(), name='verify-payment'),
    path('api/test-email', testEmailView.as_view(), name='test-email'),
]
