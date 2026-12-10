# A view receives the HTTP request, uses the serializer to validate it, and creates the user

from rest_framework import generics  # generics – Provides ready-made API views
from rest_framework.permissions import AllowAny  # AllowAny – Controls API access permissions

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated  # For logout api and user profile

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError  # For logout api

from .models import User
from .serializers import (
    CustomerRegistrationSerializer,
    UserProfileSerializer,
)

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


class UserProfileView( generics.RetrieveUpdateAPIView ):  # retrieve and update the currently logged-in user's profile

    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class LogoutView( APIView ):

    permission_classes = [IsAuthenticated]  # Requires a valid access token

    def post(self, request):
        refresh_token = request.data.get('refresh')  # Reads the refresh token from the request body

        if not refresh_token:
            return Response(
                {'detail': 'Refresh token is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            token = RefreshToken(refresh_token)  # Validates and creates a Simple JWT refresh-token object

            if str(token['user_id']) != str(request.user.id):  # Ensures the token belongs to the logged-in user
                return Response(
                    {'detail': 'This token does not belong to this user.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            token.blacklist()  # Adds the refresh token to the blacklist

            return Response(
                {'detail': 'Logout successful.'},
                status=status.HTTP_200_OK
            )

        except TokenError:  # Handles invalid or expired tokens
            return Response(
                {'detail': 'Invalid or expired refresh token.'},
                status=status.HTTP_400_BAD_REQUEST
            )