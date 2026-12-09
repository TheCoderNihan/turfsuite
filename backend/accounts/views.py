# A view receives the HTTP request, uses the serializer to validate it, and creates the user

from rest_framework import generics  # generics – Provides ready-made API views
from rest_framework.permissions import AllowAny  # AllowAny – Controls API access permissions

from .models import User
from .serializers import CustomerRegistrationSerializer

class CustomerRegistrationView( generics.CreateAPIView ):

    queryset = User.objects.all()
    serializer_class = CustomerRegistrationSerializer

    # API requests require authentication by default, But a new customer doesn't have an account or token yet
    # So makes this particular registration endpoint publicly accessible; This does not make every other API endpoint public
    permission_classes = [AllowAny]

    def perform_create( self, serializer):

        # The backend assigns the role regardless of what the client sends
        # Even if somebody sends role as admin, the registration view still creates a CUSTOMER. This is an important security measure
        serializer.save(role = User.Role.CUSTOMER)

class TurfOwnerRegistrationView( generics.CreateAPIView ):

    queryset = User.objects.all()
    serializer_class = CustomerRegistrationSerializer  # Same validation as customer
    permission_classes = [AllowAny]

    def perform_create( self, serializer): # Same logic as customer
        serializer.save(role = User.Role.TURF_OWNER) 
